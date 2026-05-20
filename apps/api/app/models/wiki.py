"""
Wiki domain models - Pydantic schemas matching TypeScript types
"""
from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field


class Frontmatter(BaseModel):
    """Wiki page frontmatter metadata"""
    title: str
    created: Optional[str] = None
    updated: Optional[str] = None
    tags: Optional[list[str]] = None
    type: Optional[str] = None
    provider: Optional[str] = None


class WikiPage(BaseModel):
    """Wiki page with content and metadata"""
    slug: str = Field(..., description="URL-safe identifier for the page")
    title: str = Field(..., description="Human-readable title")
    content: str = Field(..., description="Markdown content body")
    frontmatter: Frontmatter
    path: str = Field(..., description="File system path")


class WikiIndexEntry(BaseModel):
    """Lightweight wiki page reference for indexing"""
    slug: str
    title: str
    path: str
    type: Optional[str] = None
    tags: Optional[list[str]] = None


# Use Literal instead of Enum for Pydantic v2 compatibility
LintIssueType = Literal["error", "warning", "info"]


class LintIssue(BaseModel):
    """Lint issue from wiki validation"""
    type: LintIssueType
    code: str
    message: str
    path: str
    line: Optional[int] = None
    suggestion: Optional[str] = None


class CreateWikiPageRequest(BaseModel):
    """Request to create a wiki page"""
    slug: str
    title: str
    content: str
    type: Optional[str] = None
    tags: Optional[list[str]] = None


class UpdateWikiPageRequest(BaseModel):
    """Request to update a wiki page"""
    title: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[list[str]] = None
    type: Optional[str] = None


class LintResult(BaseModel):
    """Result of wiki linting operation"""
    issues: list[LintIssue]
    pages_checked: int
    errors: list[str] = []
