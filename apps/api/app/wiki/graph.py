"""
Graph Service

Builds knowledge graph from wiki content:
- Extracts nodes from pages
- Extracts edges from wikilinks
- Supports filtering and caching
"""
import re
from typing import Optional
from app.wiki.parser import parse_markdown
from app.wiki.path_safety import is_wiki_file
import os


def create_node(page: dict) -> dict:
    """
    Create a graph node from a wiki page.
    
    Args:
        page: Parsed wiki page dict
    
    Returns:
        Graph node with id, label, type, metadata
    """
    fm = page.get('frontmatter', {})
    
    return {
        'id': page.get('slug', ''),
        'label': fm.get('title', page.get('slug', '')),
        'type': fm.get('type', 'page'),
        'slug': page.get('slug', ''),
        'tags': fm.get('tags', []),
        'provider': fm.get('provider'),
        'confidence': page.get('confidence'),
    }


def extract_edges_from_content(content: str, source_slug: str) -> list[dict]:
    """
    Extract edges from wikilinks in content.
    
    Matches [[link]] and [[link|text]] patterns.
    
    Args:
        content: Markdown content
        source_slug: Slug of the source page
    
    Returns:
        List of edge dicts
    """
    edges = []
    seen_targets = set()
    
    # Pattern for [[link]] or [[link|text]]
    pattern = r'\[\[([^\]|]+)(?:\|[^\]]*)?\]\]'
    
    for match in re.finditer(pattern, content):
        target = match.group(1).strip()
        
        # Skip if already processed (unique edges)
        if target in seen_targets:
            continue
        
        seen_targets.add(target)
        
        # Infer edge type from context
        edge_type = infer_edge_type(content, match.start())
        
        edges.append({
            'source': source_slug,
            'target': target,
            'type': edge_type,
        })
    
    return edges


def infer_edge_type(content: str, position: int) -> str:
    """
    Infer edge type from surrounding context.
    
    Simple heuristics based on nearby words.
    """
    # Look at words before the link
    context_start = max(0, position - 30)
    context = content[context_start:position].lower()
    
    if 'use' in context or 'using' in context:
        return 'uses'
    elif 'see' in context or 'refer' in context:
        return 'references'
    elif 'part' in context or 'component' in context:
        return 'part_of'
    else:
        return 'links_to'


def build_graph(pages: list[dict]) -> dict:
    """
    Build graph from wiki pages.
    
    Args:
        pages: List of parsed wiki pages
    
    Returns:
        Graph dict with nodes and edges
    """
    nodes = []
    edges = []
    seen_ids = set()
    
    for page in pages:
        # Create node
        node = create_node(page)
        
        # Skip duplicates
        if node['id'] in seen_ids:
            continue
        
        seen_ids.add(node['id'])
        nodes.append(node)
        
        # Extract edges from content
        content = page.get('content', '')
        page_edges = extract_edges_from_content(content, page.get('slug', ''))
        edges.extend(page_edges)
    
    return {
        'nodes': nodes,
        'edges': edges,
    }


def filter_graph(graph: dict, filters: Optional[dict] = None) -> dict:
    """
    Filter graph by various criteria.
    
    Args:
        graph: Graph dict
        filters: Filter dict with keys: types, tags, providers, minConfidence
    
    Returns:
        Filtered graph
    """
    if not filters:
        return graph
    
    filtered_nodes = []
    
    for node in graph['nodes']:
        # Filter by type
        if filters.get('types') and node.get('type') not in filters['types']:
            continue
        
        # Filter by tags (node must have at least one matching tag)
        if filters.get('tags'):
            node_tags = node.get('tags', [])
            if not any(tag in node_tags for tag in filters['tags']):
                continue
        
        # Filter by provider
        if filters.get('providers') and node.get('provider') not in filters['providers']:
            continue
        
        # Filter by minimum confidence
        if filters.get('minConfidence'):
            if node.get('confidence', 0) < filters['minConfidence']:
                continue
        
        filtered_nodes.append(node)
    
    # Keep edges that connect filtered nodes
    node_ids = {n['id'] for n in filtered_nodes}
    filtered_edges = [
        e for e in graph['edges']
        if e['source'] in node_ids and e['target'] in node_ids
    ]
    
    return {
        'nodes': filtered_nodes,
        'edges': filtered_edges,
    }


def get_graph_stats(graph: dict) -> dict:
    """Get statistics about the graph."""
    nodes = graph.get('nodes', [])
    edges = graph.get('edges', [])
    
    # Count by type
    by_type = {}
    for node in nodes:
        node_type = node.get('type', 'unknown')
        by_type[node_type] = by_type.get(node_type, 0) + 1
    
    return {
        'total_nodes': len(nodes),
        'total_edges': len(edges),
        'by_type': by_type,
        'avg_connections': len(edges) / len(nodes) if nodes else 0,
    }
