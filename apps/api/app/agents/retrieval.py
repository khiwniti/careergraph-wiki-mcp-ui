"""
Markdown Chunking and Citation Mapping

Splits wiki content into retrievable chunks and maps citations.
"""
import re
from typing import Optional


def chunk_markdown(
    content: str,
    max_chunk_size: int = 500,
    overlap: int = 50
) -> list[dict]:
    """
    Split markdown content into chunks for retrieval.
    
    Chunks are split by headers while respecting max size.
    Overlap ensures context is preserved between chunks.
    
    Args:
        content: Markdown content to chunk
        max_chunk_size: Maximum characters per chunk
        overlap: Overlap characters between chunks
    
    Returns:
        List of chunks with content and metadata
    """
    if not content.strip():
        return []
    
    # Split by headers
    sections = split_by_headers(content)
    
    chunks = []
    for section in sections:
        section_text = section['text']
        
        # If section is still too large, split by sentences
        if len(section_text) > max_chunk_size:
            sub_chunks = split_by_size(section_text, max_chunk_size, overlap)
            for sub in sub_chunks:
                chunks.append({
                    'content': sub,
                    'header': section.get('header', ''),
                    'size': len(sub)
                })
        else:
            chunks.append({
                'content': section_text,
                'header': section.get('header', ''),
                'size': len(section_text)
            })
    
    return chunks


def split_by_headers(content: str) -> list[dict]:
    """Split content by markdown headers."""
    sections = []
    current_header = ""
    current_content = []
    
    lines = content.split('\n')
    
    for line in lines:
        header_match = re.match(r'^(#{1,6})\s+(.+)$', line)
        
        if header_match:
            # Save previous section
            if current_content:
                sections.append({
                    'header': current_header,
                    'text': '\n'.join(current_content).strip()
                })
            
            # Start new section
            current_header = line
            current_content = []
        else:
            current_content.append(line)
    
    # Don't forget last section
    if current_content:
        sections.append({
            'header': current_header,
            'text': '\n'.join(current_content).strip()
        })
    
    return sections


def split_by_size(text: str, max_size: int, overlap: int) -> list[str]:
    """Split text by size with overlap."""
    if len(text) <= max_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + max_size
        
        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence end
            sentence_end = text.rfind('.', start, end)
            if sentence_end > start:
                end = sentence_end + 1
        
        chunk = text[start:end]
        chunks.append(chunk)
        
        # Move start with overlap
        start = end - overlap
        if start <= 0:
            break
    
    return chunks


def extract_citations(chunk: dict, query: str) -> dict:
    """
    Extract citation information from a chunk.
    
    Args:
        chunk: Chunk dict with content, path, metadata
        query: Original query for relevance
    
    Returns:
        Citation dict with path, title, excerpt, confidence
    """
    content = chunk.get('content', '')
    
    # Create excerpt (first 200 chars or relevant sentence)
    excerpt = create_excerpt(content, query)
    
    return {
        'path': chunk.get('path', ''),
        'title': chunk.get('metadata', {}).get('title', 'Unknown'),
        'excerpt': excerpt,
        'confidence': calculate_relevance(chunk, query)
    }


def create_excerpt(content: str, query: str, max_length: int = 200) -> str:
    """Create a relevant excerpt from content."""
    # Try to find query terms
    query_lower = query.lower()
    
    # Look for sentence containing query terms
    sentences = re.split(r'[.!?]+', content)
    for sentence in sentences:
        if query_lower in sentence.lower():
            excerpt = sentence.strip()
            if len(excerpt) > max_length:
                excerpt = excerpt[:max_length] + '...'
            return excerpt
    
    # Fallback to first max_length chars
    if len(content) > max_length:
        return content[:max_length] + '...'
    
    return content


def calculate_relevance(chunk: dict, query: str) -> float:
    """
    Calculate relevance score for a chunk.
    
    Simple keyword matching for now.
    Will be enhanced with vector similarity.
    """
    content_lower = chunk.get('content', '').lower()
    query_lower = query.lower()
    
    # Count query terms in content
    query_terms = query_lower.split()
    matches = sum(1 for term in query_terms if term in content_lower)
    
    if not query_terms:
        return 0.0
    
    # Base score from term matches
    base_score = matches / len(query_terms)
    
    # Bonus for header match
    header = chunk.get('header', '').lower()
    if any(term in header for term in query_terms):
        base_score += 0.2
    
    return min(1.0, base_score)


def rank_chunks(chunks: list[dict], query: str) -> list[dict]:
    """
    Rank chunks by relevance to query.
    
    Sorts chunks by relevance score descending.
    """
    for chunk in chunks:
        chunk['score'] = calculate_relevance(chunk, query)
    
    return sorted(chunks, key=lambda c: c.get('score', 0), reverse=True)
