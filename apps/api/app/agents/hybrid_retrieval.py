"""
Vector/Keyword Hybrid Retrieval

Combines keyword search with vector similarity for better retrieval.
"""
from typing import Optional
from app.wiki.search_index import SearchIndex, JsonSearchIndex


class HybridRetrieval:
    """
    Hybrid retrieval combining keyword and vector search.
    
    For now, uses keyword-based search with plans for vector integration.
    """
    
    def __init__(self, wiki_root: str, index_backend: str = 'json'):
        self.wiki_root = wiki_root
        self.search_index: SearchIndex = JsonSearchIndex(wiki_root)
    
    def index_document(self, slug: str, title: str, content: str, metadata: Optional[dict] = None):
        """Index a document for retrieval."""
        self.search_index.index_page(slug, title, content, metadata)
    
    def remove_document(self, slug: str):
        """Remove document from index."""
        self.search_index.remove_page(slug)
    
    def retrieve(self, query: str, limit: int = 5) -> list[dict]:
        """
        Retrieve relevant documents for query.
        
        Combines:
        1. Keyword matching (BM25-style)
        2. Vector similarity (when available)
        3. Recency boost
        
        Returns ranked list of chunks.
        """
        # Keyword search
        keyword_results = self.search_index.search(query, limit * 2)
        
        # Score and rank
        scored_results = []
        for result in keyword_results:
            score = self._score_result(result, query)
            scored_results.append({
                **result,
                'score': score
            })
        
        # Sort by score
        scored_results.sort(key=lambda x: x['score'], reverse=True)
        
        return scored_results[:limit]
    
    def _score_result(self, result: dict, query: str) -> float:
        """Calculate relevance score for a result."""
        score = result.get('score', 0)
        
        # Boost title matches
        if query.lower() in result.get('title', '').lower():
            score += 0.3
        
        # Boost tag matches
        metadata = result.get('metadata', {})
        tags = metadata.get('tags', [])
        if any(query.lower() in tag.lower() for tag in tags):
            score += 0.2
        
        return min(1.0, score)
    
    def rebuild_index(self, pages: list[dict]):
        """Rebuild entire index from pages."""
        self.search_index.rebuild(pages)


# Convenience function
def retrieve_relevant_chunks(
    wiki_root: str,
    query: str,
    limit: int = 5
) -> list[dict]:
    """
    Retrieve relevant chunks from wiki for a query.
    
    Args:
        wiki_root: Path to wiki directory
        query: User query
        limit: Max results
    
    Returns:
        List of relevant chunks with scores
    """
    retriever = HybridRetrieval(wiki_root)
    return retriever.retrieve(query, limit)
