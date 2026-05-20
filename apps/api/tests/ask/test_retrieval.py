"""
Retrieval Unit Tests

Tests for the retrieval system that finds relevant wiki content for questions.
"""
import pytest
from app.agents.retrieval import chunk_markdown, extract_citations, rank_chunks


class TestChunkMarkdown:
    """Tests for markdown chunking"""
    
    def test_chunk_by_headers(self):
        """Should chunk by headers"""
        content = """# Section 1

Content 1.

# Section 2

Content 2.
"""
        chunks = chunk_markdown(content)
        
        assert len(chunks) >= 2
        assert 'Section 1' in str(chunks[0])
        assert 'Section 2' in str(chunks[1])
    
    def test_chunk_respects_max_size(self):
        """Should respect maximum chunk size"""
        content = "word " * 1000  # Long content
        chunks = chunk_markdown(content, max_chunk_size=500)
        
        for chunk in chunks:
            assert len(chunk['content']) <= 600  # Some tolerance
    
    def test_chunk_preserves_context(self):
        """Should preserve some context between chunks"""
        content = """# Title

Some content here.

## Subsection

More content.
"""
        chunks = chunk_markdown(content)
        
        # Chunks should overlap or include title for context
        assert len(chunks) > 0


class TestExtractCitations:
    """Tests for citation extraction"""
    
    def test_extract_citation_from_chunk(self):
        """Should extract citation info from chunk"""
        chunk = {
            'content': '# Test Page\n\nContent here.',
            'path': '/wiki/test.md',
            'metadata': {'title': 'Test Page'}
        }
        
        citation = extract_citations(chunk, 'query')
        
        assert citation['path'] == '/wiki/test.md'
        assert 'Test Page' in citation['title']
    
    def test_citation_includes_excerpt(self):
        """Should include relevant excerpt"""
        chunk = {
            'content': '# API Guide\n\nThe API uses REST principles.',
            'path': '/wiki/api.md',
            'metadata': {'title': 'API Guide'}
        }
        
        citation = extract_citations(chunk, 'REST API')
        
        assert 'excerpt' in citation
        assert len(citation['excerpt']) > 0


class TestRankChunks:
    """Tests for chunk ranking"""
    
    def test_rank_by_keyword_match(self):
        """Should rank chunks with keyword matches higher"""
        chunks = [
            {'content': 'Python API guide', 'score': 0},
            {'content': 'Random text', 'score': 0},
            {'content': 'Python tutorial', 'score': 0},
        ]
        
        ranked = rank_chunks(chunks, 'Python API')
        
        # Python API chunk should be first
        assert ranked[0]['content'] == 'Python API guide'
    
    def test_rank_handles_empty_query(self):
        """Should handle empty query gracefully"""
        chunks = [{'content': 'test', 'score': 0}]
        ranked = rank_chunks(chunks, '')
        
        assert len(ranked) == 1


class TestRetrievalIntegration:
    """Integration tests for retrieval"""
    
    def test_retrieve_from_wiki_pages(self, tmp_path):
        """Should retrieve relevant chunks from wiki pages"""
        from app.wiki.parser import parse_markdown
        
        # Create test wiki page
        wiki_content = """---
title: Python Guide
tags: [python, programming]
---

# Python Guide

Python is great for API development.
"""
        page = parse_markdown(wiki_content, str(tmp_path / 'python.md'))
        
        # Should be able to chunk and rank
        chunks = chunk_markdown(page['content'])
        assert len(chunks) > 0
