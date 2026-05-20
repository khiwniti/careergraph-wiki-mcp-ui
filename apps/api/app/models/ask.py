"""
Ask domain models - Pydantic schemas for ask-anything queries
"""
from typing import Optional
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """Request to ask a question"""
    question: str
    context: Optional[list[str]] = None


class Citation(BaseModel):
    """Citation for an answer"""
    path: str
    title: str
    excerpt: str
    confidence: float


class AskResponse(BaseModel):
    """Response with answer and citations"""
    answer: str
    citations: list[Citation]
    confidence: float
    missing_evidence: Optional[list[str]] = None
    conflicting_evidence: Optional[list[str]] = None


class SavedQuery(BaseModel):
    """Saved query with answer"""
    id: str
    question: str
    answer: str
    citations: list[Citation]
    created_at: str
