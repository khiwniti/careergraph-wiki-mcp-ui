"""
Ask router - handles ask-anything queries

Endpoints:
- POST / - Ask a question and get cited answer
- GET /saved - Get saved queries
- POST /save - Save a query
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
from datetime import datetime

from app.models.ask import AskRequest, AskResponse, Citation, SavedQuery
from app.agents.ask_graph import ask_question
from app.agents.citations import calculate_confidence

router = APIRouter()

# In-memory store for saved queries (will use DB in production)
_saved_queries: list[SavedQuery] = []


@router.post("/")
async def ask_question_endpoint(request: AskRequest) -> AskResponse:
    """
    Ask a question and get an answer with citations.
    
    The answer must cite evidence from the wiki or disclose missing evidence.
    """
    try:
        # Call the LangGraph workflow
        result = ask_question(request.question)
        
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
async def get_saved_queries(limit: int = 10) -> list[SavedQuery]:
    """Get saved queries."""
    return _saved_queries[-limit:]


@router.post("/save")
async def save_query(request: AskRequest, response: AskResponse) -> SavedQuery:
    """Save a query and answer."""
    saved = SavedQuery(
        id=f"q_{datetime.utcnow().timestamp()}",
        question=request.question,
        answer=response.answer,
        citations=response.citations,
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
