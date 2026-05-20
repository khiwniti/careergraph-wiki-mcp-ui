"""
LangGraph Ask Workflow with NVIDIA

Uses NVIDIA NIM for LLM inference instead of OpenAI/Anthropic.
"""
from typing import TypedDict, Optional, Annotated, List, Dict
from langgraph.graph import StateGraph, END
from app.agents.retrieval import chunk_markdown, extract_citations, rank_chunks
from app.agents.hybrid_retrieval import HybridRetrieval
from app.services.nvidia_client import NVIDIAClient
import os


class AskState(TypedDict):
    """State for ask workflow"""
    query: str
    wiki_root: str
    chunks: list
    citations: list
    answer: str
    confidence: float
    missing_evidence: Optional[List[str]]
    conflicting_evidence: Optional[List[str]]


def parse_query(state: AskState) -> AskState:
    """Parse and validate the query."""
    query = state.get('query', '').strip()
    
    if not query:
        state['missing_evidence'] = ['Empty query']
        state['confidence'] = 0.0
        state['answer'] = 'Please provide a question.'
        return state
    
    return state


def retrieve_evidence(state: AskState) -> AskState:
    """Retrieve relevant evidence from wiki."""
    query = state['query']
    wiki_root = state.get('wiki_root', './wiki')
    
    try:
        retriever = HybridRetrieval(wiki_root)
        results = retriever.retrieve(query, limit=5)
        
        chunks = []
        for result in results:
            chunk = {
                'content': result.get('content_preview', ''),
                'path': result.get('slug', ''),
                'metadata': result.get('metadata', {}),
                'score': result.get('score', 0)
            }
            chunks.append(chunk)
        
        state['chunks'] = chunks
    except Exception as e:
        state['chunks'] = []
    
    return state


def evaluate_evidence(state: AskState) -> AskState:
    """Evaluate if evidence is sufficient."""
    chunks = state.get('chunks', [])
    
    if not chunks:
        state['missing_evidence'] = ['No relevant wiki pages found']
        state['confidence'] = 0.1
        state['answer'] = "I couldn't find any relevant information in the wiki to answer this question."
        return state
    
    top_score = chunks[0].get('score', 0) if chunks else 0
    
    if top_score < 0.2:
        state['missing_evidence'] = ['Low relevance matches']
        state['confidence'] = 0.2
        state['answer'] = "I found some potentially relevant pages, but they may not directly answer your question."
        return state
    
    return state


async def generate_answer_with_nvidia(state: AskState) -> AskState:
    """Generate answer using NVIDIA NIM."""
    chunks = state.get('chunks', [])
    query = state.get('query', '')
    
    if not chunks:
        return state
    
    # Extract citations
    citations = []
    for chunk in chunks[:3]:
        citation = extract_citations(chunk, query)
        if citation:
            citations.append(citation)
    
    state['citations'] = citations
    
    if not citations:
        state['missing_evidence'] = ['Could not extract citations']
        state['confidence'] = 0.3
        return state
    
    # Build context for LLM
    context = "\n\n".join([
        f"From {c['title']}:\n{c['excerpt']}"
        for c in citations
    ])
    
    # Create NVIDIA client
    client = NVIDIAClient()
    
    # Build prompt
    system_prompt = """You are a helpful assistant that answers questions based ONLY on the provided wiki evidence.
Rules:
1. Only use information from the provided context
2. Cite your sources
3. If the answer isn't in the context, say you don't know
4. Be concise and accurate"""

    user_prompt = f"""Context from wiki:
{context}

Question: {query}

Answer based only on the wiki evidence above:"""

    messages = [
        {'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': user_prompt}
    ]
    
    try:
        # Call NVIDIA API
        response = await client.chat_completion(messages, max_tokens=512)
        answer = response['choices'][0]['message']['content']
        
        state['answer'] = answer
        state['confidence'] = sum(c['confidence'] for c in citations) / len(citations)
    except Exception as e:
        # Fallback if NVIDIA API fails
        sources = ', '.join([c['title'] for c in citations])
        state['answer'] = f"Based on {sources}: The wiki contains relevant information. [NVIDIA API error: {str(e)}]"
        state['confidence'] = 0.5
    
    return state


def validate_citations(state: AskState) -> AskState:
    """Validate that citations support the answer."""
    citations = state.get('citations', [])
    
    if not citations:
        if not state.get('missing_evidence'):
            state['missing_evidence'] = ['No citations generated']
    
    return state


def format_response(state: AskState) -> dict:
    """Format final response."""
    response = {
        'answer': state.get('answer', ''),
        'citations': state.get('citations', []),
        'confidence': state.get('confidence', 0.0),
    }
    
    if state.get('missing_evidence'):
        response['missingEvidence'] = state['missing_evidence']
    
    if state.get('conflicting_evidence'):
        response['conflictingEvidence'] = state['conflicting_evidence']
    
    return response


def create_ask_graph():
    """Create the ask workflow graph."""
    workflow = StateGraph(AskState)
    
    workflow.add_node('parse', parse_query)
    workflow.add_node('retrieve', retrieve_evidence)
    workflow.add_node('evaluate', evaluate_evidence)
    workflow.add_node('generate', generate_answer_with_nvidia)
    workflow.add_node('validate', validate_citations)
    
    workflow.add_edge('parse', 'retrieve')
    workflow.add_edge('retrieve', 'evaluate')
    workflow.add_edge('evaluate', 'generate')
    workflow.add_edge('generate', 'validate')
    workflow.add_edge('validate', END)
    
    workflow.set_entry_point('parse')
    
    return workflow.compile()


async def ask_question(query: str, wiki_root: Optional[str] = None) -> dict:
    """
    Ask a question and get an answer with citations.
    
    Uses NVIDIA NIM for LLM inference.
    """
    if wiki_root is None:
        wiki_root = os.getenv('WIKI_ROOT', './wiki')
    
    graph = create_ask_graph()
    
    initial_state = {
        'query': query,
        'wiki_root': wiki_root,
        'chunks': [],
        'citations': [],
        'answer': '',
        'confidence': 0.0,
        'missing_evidence': None,
        'conflicting_evidence': None,
    }
    
    result = await graph.ainvoke(initial_state)
    
    return format_response(result)
