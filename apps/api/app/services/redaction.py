"""
Redaction Utilities

Detects and redacts secrets from content before storage or display.
Used for source sync operations to prevent secret persistence.
"""
import re
from typing import Optional


# Secret patterns to detect
SECRET_PATTERNS = [
    # API Keys (generic)
    (r'api[_-]?key\s*[=:]\s*["\']?([a-zA-Z0-9_-]{20,})["\']?', 'API_KEY'),
    # AWS
    (r'AKIA[0-9A-Z]{16}', 'AWS_ACCESS_KEY'),
    (r'aws[_-]?secret[_-]?access[_-]?key\s*[=:]\s*["\']?([a-zA-Z0-9/+=]{40})["\']?', 'AWS_SECRET'),
    # GitHub
    (r'ghp_[a-zA-Z0-9]{36}', 'GITHUB_TOKEN'),
    (r'gho_[a-zA-Z0-9]{36}', 'GITHUB_OAUTH'),
    (r'ghu_[a-zA-Z0-9]{36}', 'GITHUB_USER'),
    (r'ghs_[a-zA-Z0-9]{36}', 'GITHUB_SERVER'),
    (r'ghr_[a-zA-Z0-9]{36}', 'GITHUB_REFRESH'),
    # OpenAI
    (r'sk-[a-zA-Z0-9]{48}', 'OPENAI_API_KEY'),
    (r'sk-proj-[a-zA-Z0-9_-]{48}', 'OPENAI_PROJECT_KEY'),
    # Anthropic
    (r'sk-ant-[a-zA-Z0-9_-]{40}', 'ANTHROPIC_API_KEY'),
    # Google
    (r'AIza[0-9A-Za-z_-]{35}', 'GOOGLE_API_KEY'),
    # Vercel
    (r'vercel_token\s*[=:]\s*["\']?([a-zA-Z0-9_-]{20,})["\']?', 'VERCEL_TOKEN'),
    # Cloudflare
    (r'cloudflare[_-]?api[_-]?token\s*[=:]\s*["\']?([a-zA-Z0-9_-]{20,})["\']?', 'CLOUDFLARE_TOKEN'),
    # Private keys
    (r'-----BEGIN (RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----', 'PRIVATE_KEY'),
    # Password patterns
    (r'password\s*[=:]\s*["\']?([^\s"\']{8,})["\']?', 'PASSWORD'),
    (r'passwd\s*[=:]\s*["\']?([^\s"\']{8,})["\']?', 'PASSWORD'),
    # Connection strings
    (r'mongodb(\+srv)?://[^\s]+', 'MONGODB_URI'),
    (r'postgres(ql)?://[^\s]+', 'POSTGRES_URI'),
    (r'redis://[^\s]+', 'REDIS_URI'),
    # JWT tokens
    (r'eyJ[a-zA-Z0-9_-]*\.eyJ[a-zA-Z0-9_-]*\.[a-zA-Z0-9_-]*', 'JWT_TOKEN'),
]


class RedactionResult:
    """Result of redaction operation"""
    
    def __init__(
        self,
        content: str,
        secrets_found: list[dict],
        redacted_count: int,
        warnings: list[str]
    ):
        self.content = content
        self.secrets_found = secrets_found
        self.redacted_count = redacted_count
        self.warnings = warnings
    
    def to_dict(self) -> dict:
        return {
            'content': self.content,
            'secrets_found': self.secrets_found,
            'redacted_count': self.redacted_count,
            'warnings': self.warnings,
        }


def detect_secrets(content: str) -> list[dict]:
    """
    Detect potential secrets in content.
    
    Returns a list of detected secrets with type, pattern, and location.
    """
    detected = []
    
    for pattern_name, pattern_type in SECRET_PATTERNS:
        for match in re.finditer(pattern_name, content, re.IGNORECASE):
            # Calculate line number
            line_number = content[:match.start()].count('\n') + 1
            
            detected.append({
                'type': pattern_type,
                'pattern': pattern_name,
                'start': match.start(),
                'end': match.end(),
                'line': line_number,
                'preview': f"...{content[max(0, match.start()-10):match.end()+10]}...",
            })
    
    return detected


def redact_secrets(content: str, placeholder: str = '[REDACTED]') -> RedactionResult:
    """
    Redact secrets from content.
    
    Args:
        content: Content to redact
        placeholder: String to replace secrets with
    
    Returns:
        RedactionResult with redacted content and metadata
    """
    secrets = detect_secrets(content)
    warnings = []
    redacted_count = 0
    
    # Sort by position descending to replace from end
    sorted_secrets = sorted(secrets, key=lambda s: s['start'], reverse=True)
    
    result_content = content
    for secret in sorted_secrets:
        # Replace the secret
        start = secret['start']
        end = secret['end']
        result_content = result_content[:start] + placeholder + result_content[end:]
        redacted_count += 1
        warnings.append(f"Redacted {secret['type']} at line {secret['line']}")
    
    return RedactionResult(
        content=result_content,
        secrets_found=secrets,
        redacted_count=redacted_count,
        warnings=warnings,
    )


def has_secrets(content: str) -> bool:
    """Quick check if content contains potential secrets."""
    for pattern, _ in SECRET_PATTERNS:
        if re.search(pattern, content, re.IGNORECASE):
            return True
    return False


def redact_for_display(content: str) -> str:
    """
    Redact secrets for safe display.
    Returns content with secrets replaced.
    """
    result = redact_secrets(content)
    return result.content


def validate_no_secrets(content: str, raise_exception: bool = False) -> tuple[bool, list[str]]:
    """
    Validate that content has no secrets.
    
    Returns (is_clean, warnings).
    If raise_exception is True and secrets found, raises ValueError.
    """
    secrets = detect_secrets(content)
    
    if secrets:
        warnings = [f"Found {s['type']} at line {s['line']}" for s in secrets]
        if raise_exception:
            raise ValueError(f"Secrets detected: {', '.join(warnings)}")
        return False, warnings
    
    return True, []
