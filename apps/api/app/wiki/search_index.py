"""
Search Index Abstraction

Provides search functionality with support for different backends.
"""
import os
import json
from pathlib import Path
from typing import Optional


def get_index_path(wiki_root: str) -> str:
    """Get path to search index file."""
    return f"{wiki_root}/.index/search.json"


class SearchIndex:
    """
    Abstract search index interface.
    
    Implementations can use:
    - Simple JSON index (default)
    - Qdrant for vector search
    - LanceDB for hybrid search
    """
    
    def __init__(self, wiki_root: str):
        self.wiki_root = wiki_root
        self.index_path = get_index_path(wiki_root)
    
    def index_page(self, slug: str, title: str, content: str, metadata: Optional[dict] = None) -> None:
        """Index a page."""
        raise NotImplementedError
    
    def remove_page(self, slug: str) -> None:
        """Remove a page from the index."""
        raise NotImplementedError
    
    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Search for pages."""
        raise NotImplementedError
    
    def rebuild(self, pages: list[dict]) -> None:
        """Rebuild the entire index."""
        raise NotImplementedError


class NoOpSearchIndex(SearchIndex):
    """
    No-op implementation for when no search backend is configured.
    """
    
    def index_page(self, slug: str, title: str, content: str, metadata: Optional[dict] = None) -> None:
        pass
    
    def remove_page(self, slug: str) -> None:
        pass
    
    def search(self, query: str, limit: int = 10) -> list[dict]:
        return []
    
    def rebuild(self, pages: list[dict]) -> None:
        pass


class JsonSearchIndex(SearchIndex):
    """
    Simple JSON-based search index.
    
    Stores page metadata in a JSON file for basic keyword search.
    """
    
    def _load_index(self) -> dict:
        """Load index from disk."""
        if os.path.exists(self.index_path):
            try:
                with open(self.index_path, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {'pages': {}}
    
    def _save_index(self, index: dict) -> None:
        """Save index to disk."""
        os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
        with open(self.index_path, 'w') as f:
            json.dump(index, f, indent=2)
    
    def index_page(self, slug: str, title: str, content: str, metadata: Optional[dict] = None) -> None:
        """Index a page."""
        index = self._load_index()
        
        index['pages'][slug] = {
            'title': title,
            'content_preview': content[:500],  # First 500 chars
            'metadata': metadata or {},
        }
        
        self._save_index(index)
    
    def remove_page(self, slug: str) -> None:
        """Remove a page from the index."""
        index = self._load_index()
        
        if slug in index['pages']:
            del index['pages'][slug]
            self._save_index(index)
    
    def search(self, query: str, limit: int = 10) -> list[dict]:
        """Simple keyword search."""
        index = self._load_index()
        query_lower = query.lower()
        
        results = []
        for slug, data in index['pages'].items():
            score = 0
            
            # Title match
            if query_lower in data['title'].lower():
                score += 10
            
            # Content match
            if query_lower in data['content_preview'].lower():
                score += 5
            
            # Metadata match
            metadata = data.get('metadata', {})
            tags = metadata.get('tags', [])
            if any(query_lower in tag.lower() for tag in tags):
                score += 3
            
            if score > 0:
                results.append({
                    'slug': slug,
                    'title': data['title'],
                    'score': score,
                    'metadata': metadata,
                })
        
        # Sort by score descending
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results[:limit]
    
    def rebuild(self, pages: list[dict]) -> None:
        """Rebuild the entire index from pages."""
        index = {'pages': {}}
        
        for page in pages:
            slug = page.get('slug', '')
            if slug:
                index['pages'][slug] = {
                    'title': page.get('title', ''),
                    'content_preview': page.get('content', '')[:500],
                    'metadata': {
                        'type': page.get('type'),
                        'tags': page.get('tags', []),
                    },
                }
        
        self._save_index(index)


def create_search_index(wiki_root: str, backend: str = 'json') -> SearchIndex:
    """
    Factory function to create appropriate search index.
    
    Args:
        wiki_root: Path to wiki root directory
        backend: 'noop', 'json', 'qdrant', 'lancedb'
    
    Returns:
        SearchIndex implementation
    """
    if backend == 'noop':
        return NoOpSearchIndex(wiki_root)
    elif backend == 'json':
        return JsonSearchIndex(wiki_root)
    # TODO: Add Qdrant and LanceDB implementations
    else:
        return JsonSearchIndex(wiki_root)
