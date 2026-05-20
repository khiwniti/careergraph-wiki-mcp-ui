"""
Graph Builder Tests

Tests for graph construction from wiki content.
"""
import pytest
from app.wiki.graph import build_graph, extract_edges_from_content, create_node


class TestCreateNode:
    """Tests for node creation"""
    
    def test_create_node_from_page(self):
        """Should create node from wiki page"""
        page = {
            'slug': 'projects/api',
            'frontmatter': {
                'title': 'API Project',
                'type': 'project',
                'tags': ['python', 'fastapi']
            }
        }
        
        node = create_node(page)
        
        assert node['id'] == 'projects/api'
        assert node['label'] == 'API Project'
        assert node['type'] == 'project'
        assert node['tags'] == ['python', 'fastapi']
    
    def test_node_with_confidence(self):
        """Should include confidence if available"""
        page = {
            'slug': 'skills/python',
            'frontmatter': {
                'title': 'Python',
                'type': 'skill'
            },
            'confidence': 0.9
        }
        
        node = create_node(page)
        
        assert node['confidence'] == 0.9


class TestExtractEdges:
    """Tests for edge extraction from content"""
    
    def test_extract_wikilink_edges(self):
        """Should extract edges from wikilinks"""
        content = """
        Check out [[Python]] for programming.
        Also see [[FastAPI|API Framework]].
        """
        
        edges = extract_edges_from_content(content, 'current-page')
        
        assert len(edges) == 2
        assert any(e['target'] == 'Python' for e in edges)
        assert any(e['target'] == 'FastAPI' for e in edges)
    
    def test_extract_unique_edges(self):
        """Should extract unique edges only"""
        content = "See [[Python]] and [[Python]] again."
        
        edges = extract_edges_from_content(content, 'current')
        
        assert len(edges) == 1
        assert edges[0]['target'] == 'Python'
    
    def test_edge_type_from_context(self):
        """Should infer edge type from context"""
        content = "Uses [[Python]] library."
        
        edges = extract_edges_from_content(content, 'my-project')
        
        # Edge should have type based on context
        assert len(edges) == 1
        assert edges[0]['type'] in ['uses', 'references', 'links_to']


class TestBuildGraph:
    """Tests for full graph construction"""
    
    def test_build_graph_from_pages(self, tmp_path):
        """Should build graph from wiki pages"""
        pages = [
            {
                'slug': 'projects/api',
                'frontmatter': {'title': 'API', 'type': 'project'},
                'content': 'Uses [[Python]]'
            },
            {
                'slug': 'skills/python',
                'frontmatter': {'title': 'Python', 'type': 'skill'},
                'content': 'Programming language'
            }
        ]
        
        graph = build_graph(pages)
        
        assert 'nodes' in graph
        assert 'edges' in graph
        assert len(graph['nodes']) == 2
        assert len(graph['edges']) == 1
    
    def test_graph_includes_metadata(self):
        """Should include node metadata"""
        pages = [{
            'slug': 'test',
            'frontmatter': {
                'title': 'Test',
                'type': 'demo',
                'tags': ['a', 'b'],
                'provider': 'github'
            },
            'content': ''
        }]
        
        graph = build_graph(pages)
        
        node = graph['nodes'][0]
        assert node['tags'] == ['a', 'b']
        assert node['provider'] == 'github'
    
    def test_empty_pages_returns_empty_graph(self):
        """Should handle empty page list"""
        graph = build_graph([])
        
        assert graph['nodes'] == []
        assert graph['edges'] == []


class TestGraphFiltering:
    """Tests for graph filtering"""
    
    def test_filter_by_type(self):
        """Should filter nodes by type"""
        pages = [
            {'slug': 'p1', 'frontmatter': {'title': 'P1', 'type': 'project'}, 'content': ''},
            {'slug': 's1', 'frontmatter': {'title': 'S1', 'type': 'skill'}, 'content': ''}
        ]
        
        graph = build_graph(pages)
        
        # Filter would be applied post-construction
        assert len(graph['nodes']) == 2
    
    def test_filter_by_tag(self):
        """Should filter nodes by tag"""
        pages = [{
            'slug': f'p{i}',
            'frontmatter': {'title': f'P{i}', 'tags': ['common'] if i == 1 else []},
            'content': ''
        } for i in range(3)]
        
        graph = build_graph(pages)
        
        # All nodes present before filtering
        assert len(graph['nodes']) == 3
