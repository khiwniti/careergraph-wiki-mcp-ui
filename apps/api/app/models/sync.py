"""
Sync domain models - Pydantic schemas for source synchronization
"""
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field


SyncStatus = Literal["pending", "running", "completed", "failed"]


class SyncRun(BaseModel):
    """Sync run status and metadata"""
    id: str
    provider: str
    status: SyncStatus
    started_at: str
    completed_at: Optional[str] = None
    error: Optional[str] = None
    changes_detected: int
    changes_applied: Optional[int] = None


ChangeType = Literal["create", "update", "delete"]


class ProposedChange(BaseModel):
    """Proposed change from a sync operation"""
    id: str
    type: ChangeType
    path: str
    content: Optional[str] = None
    previous_content: Optional[str] = None
    redaction_warnings: Optional[list[str]] = None


class SourceProvider(BaseModel):
    """Source provider configuration"""
    name: str
    enabled: bool
    last_sync_at: Optional[str] = None
    status: Optional[Literal["ok", "error", "pending"]] = None
