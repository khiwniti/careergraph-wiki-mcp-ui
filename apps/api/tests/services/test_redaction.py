"""
Tests for redaction utilities
"""
import pytest
from app.services.redaction import (
    detect_secrets,
    redact_secrets,
    has_secrets,
    redact_for_display,
    validate_no_secrets,
)


class TestSecretDetection:
    """Tests for secret detection"""
    
    def test_detect_github_token(self):
        content = "token = 'ghp_abcdefghijklmnopqrstuvwxyz0123456789'"
        secrets = detect_secrets(content)
        
        assert len(secrets) >= 1
        assert any(s['type'] == 'GITHUB_TOKEN' for s in secrets)
    
    def test_detect_aws_key(self):
        content = "AKIAIOSFODNN7EXAMPLE"
        secrets = detect_secrets(content)
        
        assert len(secrets) >= 1
        assert any(s['type'] == 'AWS_ACCESS_KEY' for s in secrets)
    
    def test_detect_openai_key(self):
        content = "sk-abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWX"
        secrets = detect_secrets(content)
        
        assert len(secrets) >= 1
        assert any(s['type'] == 'OPENAI_API_KEY' for s in secrets)
    
    def test_detect_private_key(self):
        content = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA..."
        secrets = detect_secrets(content)
        
        assert len(secrets) >= 1
        assert any(s['type'] == 'PRIVATE_KEY' for s in secrets)
    
    def test_detect_mongodb_uri(self):
        content = "mongodb://user:password@host:27017/db"
        secrets = detect_secrets(content)
        
        assert len(secrets) >= 1
        assert any(s['type'] == 'MONGODB_URI' for s in secrets)
    
    def test_no_false_positives_on_safe_content(self):
        content = """
        # My Project
        
        This is a safe document with no secrets.
        Just regular text and code examples.
        
        ```python
        def hello():
            print("Hello, World!")
        ```
        """
        secrets = detect_secrets(content)
        
        assert len(secrets) == 0


class TestRedaction:
    """Tests for secret redaction"""
    
    def test_redact_github_token(self):
        content = "token = 'ghp_abcdefghijklmnopqrstuvwxyz0123456789'"
        result = redact_secrets(content)
        
        assert 'ghp_' not in result.content
        assert '[REDACTED]' in result.content
        assert result.redacted_count >= 1
    
    def test_redact_multiple_secrets(self):
        content = """
        GITHUB_TOKEN=ghp_abcdefghijklmnopqrstuvwxyz0123456789
        OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWX
        """
        result = redact_secrets(content)
        
        assert 'ghp_' not in result.content
        assert 'sk-abcdef' not in result.content
        assert result.redacted_count >= 2
    
    def test_redact_for_display(self):
        content = "API_KEY=secret12345678901234567890"
        display = redact_for_display(content)
        
        assert 'secret' not in display
        assert '[REDACTED]' in display


class TestHasSecrets:
    """Tests for has_secrets utility"""
    
    def test_detects_secret(self):
        assert has_secrets("token=ghp_abcdefghijklmnopqrstuvwxyz0123456789") is True
    
    def test_clean_content(self):
        assert has_secrets("This is clean content") is False


class TestValidateNoSecrets:
    """Tests for validate_no_secrets"""
    
    def test_clean_content(self):
        is_clean, warnings = validate_no_secrets("Clean content")
        
        assert is_clean is True
        assert len(warnings) == 0
    
    def test_dirty_content(self):
        is_clean, warnings = validate_no_secrets("token=ghp_abcdefghijklmnopqrstuvwxyz0123456789")
        
        assert is_clean is False
        assert len(warnings) > 0
    
    def test_raise_exception(self):
        with pytest.raises(ValueError):
            validate_no_secrets("token=ghp_abcdefghijklmnopqrstuvwxyz0123456789", raise_exception=True)


class TestSecretPatterns:
    """Tests for specific secret patterns"""
    
    def test_jwt_token(self):
        # Sample JWT (not a real secret)
        jwt = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9Pl8UP0c1fNRY"
        content = f"token={jwt}"
        
        secrets = detect_secrets(content)
        
        assert any(s['type'] == 'JWT_TOKEN' for s in secrets)
    
    def test_postgres_uri(self):
        content = "DATABASE_URL=postgres://user:pass@localhost:5432/db"
        secrets = detect_secrets(content)
        
        assert any(s['type'] == 'POSTGRES_URI' for s in secrets)
