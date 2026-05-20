"""
Base Connector Interface

Abstract base class for source connectors.
"""
from abc import ABC, abstractmethod
from typing import Optional


class BaseConnector(ABC):
    """
    Abstract base class for source connectors.
    
    Implementations:
    - GitHubConnector
    - VercelConnector
    - CloudflareConnector
    """
    
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token
        self.session = None
    
    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to source."""
        pass
    
    @abstractmethod
    async def fetch_metadata(self) -> dict:
        """Fetch metadata from source."""
        pass
    
    @abstractmethod
    async def sync(self) -> dict:
        """
        Perform full sync.
        
        Returns:
            Sync result with changes detected
        """
        pass
    
    @abstractmethod
    def validate_config(self) -> tuple[bool, str]:
        """
        Validate connector configuration.
        
        Returns:
            (is_valid, error_message)
        """
        pass
