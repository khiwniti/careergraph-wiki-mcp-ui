"""
Graph domain models - Pydantic schemas for knowledge graph
"""
from typing import Optional
from pydantic import BaseModel, Field


class GraphNode(BaseModel):
    """Node in the knowledge graph"""
    id: str
    label: str
    type: str
    slug: str
    tags: Optional[list[str]] = None
    confidence: Optional[float] = None
    provider: Optional[str] = None
    career_value: Optional[float] = Field(None, alias="careerValue")


class GraphEdge(BaseModel):
    """Edge representing a relationship between nodes"""
    source: str
    target: str
    type: str
    label: Optional[str] = None


class GraphData(BaseModel):
    """Complete graph data structure"""
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class GraphFilter(BaseModel):
    """Filter options for graph queries"""
    types: Optional[list[str]] = None
    tags: Optional[list[str]] = None
    providers: Optional[list[str]] = None
    min_confidence: Optional[float] = Field(None, alias="minConfidence")
    min_career_value: Optional[float] = Field(None, alias="minCareerValue")
