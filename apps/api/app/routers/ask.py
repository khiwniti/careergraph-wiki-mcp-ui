"""
Ask router - handles ask-anything queries with remote agent orchestration

Endpoints:
- POST / - Ask a question and get cited answer
- GET /saved - Get saved queries
- POST /save - Save a query
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List
from datetime import datetime

from app.models.ask import AskRequest, AskResponse, Citation, SavedQuery
from app.agents.remote_orchestrator import ask_with_orchestration
from app.agents.ask_graph import ask_question as ask_with_graph

router = APIRouter()

# In-memory store for saved queries (will use DB in production)
_saved_queries: list[SavedQuery] = []


@router.post("/")
async def ask_question_endpoint(
    question: str,
    section_id: str = "ask",
    use_orchestrator: bool = True
) -> AskResponse:
    """
    Ask a question and get an answer with citations.

    If use_orchestrator is True, routes through the remote agent orchestrator
    which supports multiple backends (Remote MCP, NVIDIA API, Fallback).

    The answer must cite evidence from the wiki or disclose missing evidence.
    """
    try:
        if use_orchestrator:
            # Use new remote agent orchestration
            result = await ask_with_orchestration(section_id, question)

            return AskResponse(
                answer=result.get("text", ""),
                citations=[
                    Citation(
                        path=c.get("path", ""),
                        title=c.get("title", ""),
                        excerpt=c.get("excerpt", ""),
                        confidence=c.get("confidence", 0.0)
                    )
                    for c in result.get("citations", [])
                ],
                confidence=result.get("confidence", 0.0),
                missing_evidence=result.get("missingEvidence"),
                conflicting_evidence=result.get("conflictingEvidence")
            )
        else:
            # Use legacy LangGraph workflow
            result = ask_with_graph(question)

            return AskResponse(
                answer=result['answer'],
                citations=[
                    Citation(
                        path=c['path'],
                        title=c['title'],
                        excerpt=c['excerpt'],
                        confidence=c['confidence']
                    )
                    for c in result.get('citations', [])
                ],
                confidence=result['confidence'],
                missing_evidence=result.get('missingEvidence'),
                conflicting_evidence=result.get('conflictingEvidence')
            )

    except Exception as e:
        # Return structured error response
        return AskResponse(
            answer=f"Error processing question: {str(e)}",
            citations=[],
            confidence=0.0,
            missing_evidence=[f"System error: {str(e)}"]
        )


@router.get("/saved")
async def get_saved_queries(limit: int = 10) -> List[SavedQuery]:
    """Get saved queries."""
    return _saved_queries[-limit:]


@router.post("/save")
async def save_query(question: str, answer: str, citations: List[Citation]) -> SavedQuery:
    """Save a query and answer."""
    saved = SavedQuery(
        id=f"q_{datetime.utcnow().timestamp()}",
        question=question,
        answer=answer,
        citations=citations,
        created_at=datetime.utcnow().isoformat() + 'Z'
    )
    _saved_queries.append(saved)
    return saved


@router.delete("/saved/{query_id}")
async def delete_saved_query(query_id: str) -> dict:
    """Delete a saved query."""
    global _saved_queries
    initial_count = len(_saved_queries)
    _saved_queries = [q for q in _saved_queries if q.id != query_id]

    if len(_saved_queries) == initial_count:
        raise HTTPException(status_code=404, detail="Query not found")

    return {'success': True}
