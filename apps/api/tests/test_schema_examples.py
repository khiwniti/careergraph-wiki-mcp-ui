"""
Schema contract tests - verify Python models match TypeScript schemas

These tests ensure that the Python Pydantic models and TypeScript Zod schemas
produce compatible JSON structures for API communication.
"""
import json
from app.models.wiki import WikiPage, Frontmatter, CreateWikiPageRequest
from app.models.graph import GraphData, GraphNode, GraphEdge
from app.models.sync import SyncRun, SyncStatus
from app.models.ask import AskResponse, Citation
from app.models.career import SkillAnalysis, CareerSummary


def test_wiki_page_complete():
    """Should validate a complete wiki page"""
    data = {
        "slug": "projects/my-project",
        "title": "My Project",
        "content": "# My Project\n\nDescription here.",
        "frontmatter": {
            "title": "My Project",
            "created": "2024-01-01T00:00:00Z",
            "updated": "2024-01-02T00:00:00Z",
            "tags": ["project", "typescript"],
            "type": "project",
        },
        "path": "/wiki/projects/my-project.md",
    }
    
    page = WikiPage(**data)
    assert page.slug == "my-project"
    assert page.frontmatter.title == "My Project"


def test_wiki_page_minimal():
    """Should validate with minimal fields"""
    data = {
        "slug": "test",
        "title": "Test",
        "content": "Content",
        "frontmatter": {
            "title": "Test",
        },
        "path": "/wiki/test.md",
    }
    
    page = WikiPage(**data)
    assert page.slug == "test"


def test_graph_data():
    """Should validate graph with nodes and edges"""
    data = {
        "nodes": [
            {
                "id": "react",
                "label": "React",
                "type": "skill",
                "slug": "skills/react",
                "tags": ["frontend", "javascript"],
            },
            {
                "id": "typescript",
                "label": "TypeScript",
                "type": "skill",
                "slug": "skills/typescript",
            },
        ],
        "edges": [
            {
                "source": "react",
                "target": "typescript",
                "type": "uses",
            },
        ],
    }
    
    graph = GraphData(**data)
    assert len(graph.nodes) == 2
    assert len(graph.edges) == 1


def test_graph_empty():
    """Should validate empty graph"""
    data = {"nodes": [], "edges": []}
    graph = GraphData(**data)
    assert len(graph.nodes) == 0
    assert len(graph.edges) == 0


def test_sync_run():
    """Should validate sync run"""
    data = {
        "id": "sync-123",
        "provider": "github",
        "status": "completed",
        "started_at": "2024-01-01T00:00:00Z",
        "completed_at": "2024-01-01T00:01:00Z",
        "changes_detected": 5,
        "changes_applied": 3,
    }
    
    sync = SyncRun(**data)
    assert sync.status == "completed"
    assert sync.changes_detected == 5


def test_ask_response_with_citations():
    """Should validate answer with citations"""
    data = {
        "answer": "Based on the wiki...",
        "citations": [
            {
                "path": "/wiki/projects/api.md",
                "title": "API Project",
                "excerpt": "The API was built with FastAPI...",
                "confidence": 0.95,
            },
        ],
        "confidence": 0.9,
    }
    
    response = AskResponse(**data)
    assert len(response.citations) == 1
    assert response.confidence == 0.9


def test_ask_response_missing_evidence():
    """Should validate with missing evidence"""
    data = {
        "answer": "I cannot find evidence for...",
        "citations": [],
        "confidence": 0.3,
        "missing_evidence": ["Specific claim about X"],
    }
    
    response = AskResponse(**data)
    assert len(response.citations) == 0
    assert response.missing_evidence == ["Specific claim about X"]


def test_career_summary():
    """Should validate career summary"""
    data = {
        "skills": [
            {
                "skill": "TypeScript",
                "strength": 0.9,
                "evidence": ["/wiki/projects/api.md"],
                "gaps": ["Advanced types"],
            },
        ],
        "experience": [
            {
                "title": "Senior Engineer",
                "evidence": ["/wiki/career/experience.md"],
            },
        ],
        "recommendations": ["Consider learning Rust"],
    }
    
    summary = CareerSummary(**data)
    assert len(summary.skills) == 1
    assert summary.skills[0].strength == 0.9


def test_json_serialization():
    """Should serialize to JSON compatible with TypeScript"""
    page = WikiPage(
        slug="test",
        title="Test",
        content="Content",
        frontmatter=Frontmatter(title="Test"),
        path="/wiki/test.md",
    )
    
    json_str = page.model_dump_json()
    parsed = json.loads(json_str)
    
    assert parsed["slug"] == "test"
    assert parsed["frontmatter"]["title"] == "Test"
