"""
Rebuildable Graph Cache

Stores and rebuilds graph data from wiki content.
"""
import json
import os
from pathlib import Path
from typing import Optional


def get_cache_path(wiki_root: str) -> str:
    """Get path to graph cache file."""
    return f"{wiki_root}/.cache/graph.json"


def load_graph_cache(wiki_root: str) -> Optional[dict]:
    """
    Load graph data from cache.
    
    Returns None if cache doesn't exist or is invalid.
    """
    cache_path = get_cache_path(wiki_root)
    
    if not os.path.exists(cache_path):
        return None
    
    try:
        with open(cache_path, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def save_graph_cache(wiki_root: str, graph_data: dict) -> str:
    """
    Save graph data to cache.
    
    Returns path to cache file.
    """
    cache_path = get_cache_path(wiki_root)
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    
    with open(cache_path, 'w') as f:
        json.dump(graph_data, f, indent=2)
    
    return cache_path


def invalidate_graph_cache(wiki_root: str) -> bool:
    """
    Remove cached graph data.
    
    Returns True if cache existed and was removed.
    """
    cache_path = get_cache_path(wiki_root)
    
    if os.path.exists(cache_path):
        os.remove(cache_path)
        return True
    
    return False


def get_cache_stats(wiki_root: str) -> dict:
    """Get statistics about the graph cache."""
    cache_path = get_cache_path(wiki_root)
    
    if not os.path.exists(cache_path):
        return {
            'exists': False,
            'size_bytes': 0,
            'nodes': 0,
            'edges': 0,
        }
    
    try:
        with open(cache_path, 'r') as f:
            data = json.load(f)
        
        return {
            'exists': True,
            'size_bytes': os.path.getsize(cache_path),
            'nodes': len(data.get('nodes', [])),
            'edges': len(data.get('edges', [])),
        }
    except (json.JSONDecodeError, IOError):
        return {
            'exists': False,
            'size_bytes': 0,
            'nodes': 0,
            'edges': 0,
        }


class GraphCache:
    """
    Class-based interface for graph cache operations.
    """
    
    def __init__(self, wiki_root: str):
        self.wiki_root = wiki_root
        self.cache_path = get_cache_path(wiki_root)
    
    def load(self) -> Optional[dict]:
        """Load graph from cache."""
        return load_graph_cache(self.wiki_root)
    
    def save(self, graph_data: dict) -> str:
        """Save graph to cache."""
        return save_graph_cache(self.wiki_root, graph_data)
    
    def invalidate(self) -> bool:
        """Invalidate cache."""
        return invalidate_graph_cache(self.wiki_root)
    
    def stats(self) -> dict:
        """Get cache statistics."""
        return get_cache_stats(self.wiki_root)
    
    def is_valid(self) -> bool:
        """Check if cache exists and is valid."""
        return self.load() is not None
