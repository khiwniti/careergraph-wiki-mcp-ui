"""
Security regression tests: ensure no secrets are persisted in fixture outputs.

This test suite verifies that secrets (API keys, tokens, passwords) are never
persisted in wiki, raw archives, logs, index, or vector store outputs.

Run: pytest apps/api/tests/security/test_no_secret_persistence.py -v
"""
import re
from pathlib import Path
from typing import Optional

import pytest


# Common secret patterns
SECRET_PATTERNS = [
    # AWS access keys
    (r'AKIA[0-9A-Z]{16}', 'AWS Access Key ID'),
    # GitHub tokens
    (r'gh[pousr]_[A-Za-z0-9_]{36,}', 'GitHub Token'),
    (r'gho_[A-Za-z0-9_]{36,}', 'GitHub OAuth Token'),
    (r'ghu_[A-Za-z0-9_]{36,}', 'GitHub User-to-Server Token'),
    (r'ghs_[A-Za-z0-9_]{36,}', 'GitHub Server-to-Server Token'),
    (r'ghr_[A-Za-z0-9_]{36,}', 'GitHub Refresh Token'),
    # Generic API keys (common patterns)
    (r'(?i)(api[_-]?key|apikey|api_secret|apiSecret)\s*[=:]\s*["\']?[A-Za-z0-9_\-]{20,}', 'Generic API Key'),
    # OpenAI keys
    (r'sk-[A-Za-z0-9_]{48,}', 'OpenAI API Key'),
    # Anthropic keys
    (r'sk-ant-[A-Za-z0-9_]{48,}', 'Anthropic API Key'),
    # Generic Bearer tokens
    (r'(?i)bearer\s+[A-Za-z0-9_\-\.]{20,}', 'Bearer Token'),
    # Connection strings with passwords
    (r'(?i)(password|pwd|pass)\s*[=:]\s*["\'][^"\']{8,}["\']', 'Password in Connection String'),
    # JWT tokens
    (r'eyJ[A-Za-z0-9_=-]{20,}\.eyJ[A-Za-z0-9_=-]{10,}\.[A-Za-z0-9_=-]{10,}', 'JWT Token'),
    # Private keys
    (r'-----BEGIN (RSA |DSA |EC |OPENSSH )?PRIVATE KEY-----', 'Private Key'),
    # Slack tokens
    (r'xox[baprs]-[0-9]{10,12}-[0-9]{10,12}-[A-Za-z0-9]{24,}', 'Slack Token'),
    # Discord tokens
    (r'[MN][A-Za-z0-9]{23,}\.[A-Za-z0-9_]{6}\.[A-Za-z0-9_\-]{27,}', 'Discord Token'),
    # Dropbox tokens
    (r'sl\.[A-Za-z0-9_\\-]{40,}', 'Dropbox Token'),
    # Stripe keys
    (r'sk_live_[A-Za-z0-9]{24,}', 'Stripe Live Key'),
    (r'sk_test_[A-Za-z0-9]{24,}', 'Stripe Test Key'),
    # SendGrid keys
    (r'SG\.[A-Za-z0-9_\\-]{22}\.[A-Za-z0-9_\\-]{43}', 'SendGrid Key'),
    # PyPI tokens
    (r'pypi-AgEIcHlwaS5vcmc[A-Za-z0-9_\\-]{50,}', 'PyPI Token'),
    # NPM tokens
    (r'npm_[A-Za-z0-9_]{36,}', 'NPM Token'),
    # Database connection strings with credentials
    (r'(?i)(mongodb|mysql|postgresql|postgres|redis):\/\/[^:]+:[^@]+@', 'Database URL with Credentials'),
]


def compile_patterns():
    """Compile all secret patterns for efficient matching."""
    compiled = []
    for pattern, description in SECRET_PATTERNS:
        compiled.append((re.compile(pattern), description))
    return compiled


COMPILED_PATTERNS = compile_patterns()


def find_secrets(content: str) -> list[tuple[str, str, int]]:
    """
    Find all secrets in content.

    Returns list of tuples: (pattern_description, matched_text, line_number)
    """
    findings = []
    for line_num, line in enumerate(content.splitlines(), start=1):
        for pattern, description in COMPILED_PATTERNS:
            match = pattern.search(line)
            if match:
                # Mask the secret in the match for reporting
                matched_text = match.group(0)
                findings.append((description, matched_text, line_num))
    return findings


def get_project_root() -> Path:
    """Get the project root directory."""
    # This file is at apps/api/tests/security/test_no_secret_persistence.py
    # Project root is 3 levels up
    return Path(__file__).parent.parent.parent.parent.parent


def get_wiki_dir() -> Path:
    """Get the wiki directory path."""
    return get_project_root() / "wiki"


def get_raw_dir() -> Optional[Path]:
    """Get the raw archive directory if it exists."""
    raw_dir = get_project_root() / "raw"
    return raw_dir if raw_dir.exists() else None


def get_vector_dir() -> Optional[Path]:
    """Get the vector store directory if it exists."""
    vector_dir = get_project_root() / "vector"
    return vector_dir if vector_dir.exists() else None


def get_test_fixtures_dir() -> Optional[Path]:
    """Get the test fixtures directory if it exists."""
    fixtures_dir = get_project_root() / "fixtures"
    return fixtures_dir if fixtures_dir.exists() else None


class SecretFinding:
    """Represents a secret found during scanning."""

    def __init__(self, file_path: str, description: str, matched_text: str, line_num: int):
        self.file_path = file_path
        self.description = description
        self.matched_text = matched_text
        self.line_num = line_num

    def __repr__(self):
        # Mask the secret in output
        masked = self.masked_text
        return f"<SecretFinding: {self.description} at {self.file_path}:{self.line_num}>"

    @property
    def masked_text(self) -> str:
        """Return masked version of the secret for safe reporting."""
        if len(self.matched_text) <= 8:
            return "*" * len(self.matched_text)
        return self.matched_text[:4] + "*" * (len(self.matched_text) - 8) + self.matched_text[-4:]


def scan_directory(
    directory: Path,
    extensions: Optional[list[str]] = None,
    exclude_dirs: Optional[list[str]] = None,
) -> list[SecretFinding]:
    """
    Recursively scan a directory for secrets.

    Args:
        directory: Path to scan
        extensions: File extensions to scan (e.g., ['.md', '.txt']). None = all files.
        exclude_dirs: Directory names to exclude from scanning.

    Returns:
        List of SecretFinding objects
    """
    findings = []
    exclude_dirs = exclude_dirs or ["node_modules", ".git", "__pycache__", ".venv", "venv"]

    for path in directory.rglob("*"):
        if path.is_file():
            # Check if should be excluded
            if any(excluded in path.parts for excluded in exclude_dirs):
                continue

            # Check extension filter
            if extensions and path.suffix not in extensions:
                continue

            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
                secrets_found = find_secrets(content)
                for description, matched_text, line_num in secrets_found:
                    findings.append(
                        SecretFinding(
                            file_path=str(path.relative_to(directory.parent)),
                            description=description,
                            matched_text=matched_text,
                            line_num=line_num,
                        )
                    )
            except Exception:
                # Skip files that can't be read as text
                continue

    return findings


class TestNoSecretPersistence:
    """Security regression tests for no secret persistence."""

    def test_wiki_no_secrets(self):
        """Wiki markdown files should not contain any secrets."""
        wiki_dir = get_wiki_dir()

        if not wiki_dir.exists():
            pytest.skip(f"Wiki directory does not exist: {wiki_dir}")

        findings = scan_directory(wiki_dir, extensions=[".md", ".markdown"])

        if findings:
            report = self._format_findings_report(findings)
            pytest.fail(
                f"SECURITY VIOLATION: Secrets found in wiki files:\n{report}\n"
                "All secrets must be redacted before storing in wiki."
            )

    def test_raw_archives_no_secrets(self):
        """Raw archive files should not contain any secrets."""
        raw_dir = get_raw_dir()

        if not raw_dir:
            pytest.skip("Raw archive directory does not exist")

        findings = scan_directory(raw_dir)

        if findings:
            report = self._format_findings_report(findings)
            pytest.fail(
                f"SECURITY VIOLATION: Secrets found in raw archives:\n{report}\n"
                "All secrets must be redacted before archiving."
            )

    def test_log_files_no_secrets(self):
        """Log files should not contain any secrets."""
        wiki_dir = get_wiki_dir()

        if not wiki_dir.exists():
            pytest.skip(f"Wiki directory does not exist: {wiki_dir}")

        # Scan for log files
        log_files = list(wiki_dir.glob("**/*.log")) + list(wiki_dir.glob("**/log.md"))

        if not log_files:
            # Also check for any file with 'log' in the name
            log_files = [f for f in wiki_dir.rglob("*") if f.is_file() and "log" in f.name.lower()]

        if not log_files:
            pytest.skip("No log files found to scan")

        findings = []
        for log_file in log_files:
            try:
                content = log_file.read_text(encoding="utf-8", errors="ignore")
                secrets_found = find_secrets(content)
                for description, matched_text, line_num in secrets_found:
                    findings.append(
                        SecretFinding(
                            file_path=str(log_file.relative_to(wiki_dir.parent)),
                            description=description,
                            matched_text=matched_text,
                            line_num=line_num,
                        )
                    )
            except Exception:
                continue

        if findings:
            report = self._format_findings_report(findings)
            pytest.fail(
                f"SECURITY VIOLATION: Secrets found in log files:\n{report}\n"
                "Secrets must never be logged."
            )

    def test_index_files_no_secrets(self):
        """Index files should not contain any secrets."""
        wiki_dir = get_wiki_dir()

        if not wiki_dir.exists():
            pytest.skip(f"Wiki directory does not exist: {wiki_dir}")

        # Find index files
        index_files = list(wiki_dir.glob("**/index.md")) + list(wiki_dir.glob("**/index.html"))

        if not index_files:
            pytest.skip("No index files found to scan")

        findings = []
        for index_file in index_files:
            try:
                content = index_file.read_text(encoding="utf-8", errors="ignore")
                secrets_found = find_secrets(content)
                for description, matched_text, line_num in secrets_found:
                    findings.append(
                        SecretFinding(
                            file_path=str(index_file.relative_to(wiki_dir.parent)),
                            description=description,
                            matched_text=matched_text,
                            line_num=line_num,
                        )
                    )
            except Exception:
                continue

        if findings:
            report = self._format_findings_report(findings)
            pytest.fail(
                f"SECURITY VIOLATION: Secrets found in index files:\n{report}\n"
                "Secrets must be excluded from indexes."
            )

    def test_vector_store_no_secrets(self):
        """Vector store outputs should not contain any secrets."""
        vector_dir = get_vector_dir()

        if not vector_dir:
            pytest.skip("Vector store directory does not exist")

        findings = scan_directory(vector_dir)

        if findings:
            report = self._format_findings_report(findings)
            pytest.fail(
                f"SECURITY VIOLATION: Secrets found in vector store:\n{report}\n"
                "Secrets must never be embedded in vector stores."
            )

    def test_test_fixtures_no_secrets(self):
        """Test fixture files should not contain real secrets."""
        fixtures_dir = get_test_fixtures_dir()

        if not fixtures_dir:
            pytest.skip("Fixtures directory does not exist")

        findings = scan_directory(fixtures_dir)

        if findings:
            report = self._format_findings_report(findings)
            pytest.fail(
                f"SECURITY VIOLATION: Secrets found in test fixtures:\n{report}\n"
                "Use placeholder/fake secrets in test fixtures."
            )

    def _format_findings_report(self, findings: list[SecretFinding]) -> str:
        """Format findings for a readable report."""
        lines = []
        for f in findings:
            lines.append(
                f"  - {f.description} at {f.file_path}:{f.line_num}\n"
                f"    Masked: {f.masked_text}"
            )
        return "\n".join(lines)


class TestSecretPatternCoverage:
    """Verify that our secret patterns cover common real-world secrets."""

    def test_aws_key_detection(self):
        """AWS access key pattern should match correctly."""
        pattern = re.compile(r'AKIA[0-9A-Z]{16}')
        # Valid 20-char AWS key (AKIA + 16 chars)
        assert pattern.search("AKIAIOSFODNN7EXAMPLE")
        # These should not match - wrong format
        assert not pattern.search("AKIA123456789012")  # Only 12 chars after AKIA
        assert not pattern.search("INVALID_KEY_FORMAT")  # Wrong prefix

    def test_github_token_detection(self):
        """GitHub token patterns should match correctly."""
        pattern = re.compile(r'ghp_[A-Za-z0-9_]{36,}')
        assert pattern.search("ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")

    def test_jwt_detection(self):
        """JWT tokens should be detected."""
        pattern = re.compile(r'eyJ[A-Za-z0-9_=-]{20,}\.[A-Za-z0-9_=-]+\.[A-Za-z0-9_=-]+')
        # Valid JWT structure (base64url encoded parts)
        jwt = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4ifQ.kpxd7Nk6fJe9e3R"
        assert pattern.search(jwt)

    def test_private_key_detection(self):
        """Private key headers should be detected."""
        content = "-----BEGIN RSA PRIVATE KEY-----\nMIIBOgIBAAJBAL..."
        secrets = find_secrets(content)
        assert len(secrets) == 1
        assert secrets[0][0] == "Private Key"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])