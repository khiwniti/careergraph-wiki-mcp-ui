"""
Career domain models - Pydantic schemas for career intelligence
"""
from typing import Optional
from pydantic import BaseModel, Field


class SkillAnalysis(BaseModel):
    """Analysis of a specific skill"""
    skill: str
    strength: float
    evidence: list[str]
    gaps: list[str]


class OpportunityRequirement(BaseModel):
    """Match for a single requirement"""
    requirement: str
    evidence: list[str]
    confidence: float


class OpportunityGap(BaseModel):
    """Gap in opportunity requirements"""
    requirement: str
    suggestion: str


class OpportunityMatch(BaseModel):
    """Match result for an opportunity"""
    opportunity: dict
    matches: list[OpportunityRequirement]
    gaps: list[OpportunityGap]
    overall_score: float = Field(alias="overallScore")


class ResumeBullet(BaseModel):
    """Resume bullet point with evidence"""
    bullet: str
    evidence: list[str]
    skills: list[str]


class Experience(BaseModel):
    """Experience entry"""
    title: str
    evidence: list[str]


class CareerSummary(BaseModel):
    """Overall career summary"""
    skills: list[SkillAnalysis]
    experience: list[Experience]
    recommendations: list[str]
