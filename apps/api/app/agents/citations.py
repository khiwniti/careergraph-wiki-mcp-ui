"""
Citation and Confidence Policy

Defines rules for:
- When citations are required
- How confidence is calculated
- How to handle missing/conflicting evidence
"""
from typing import Optional


# Confidence thresholds
HIGH_CONFIDENCE_THRESHOLD = 0.7
MEDIUM_CONFIDENCE_THRESHOLD = 0.4

# Citation requirements
MIN_CITATIONS_FOR_HIGH_CONFIDENCE = 1
MIN_CITATION_CONFIDENCE = 0.5


def calculate_confidence(
    citations: list[dict],
    has_missing_evidence: bool = False,
    has_conflicting_evidence: bool = False
) -> float:
    """
    Calculate overall confidence score.
    
    Factors:
    - Number of citations
    - Citation confidence scores
    - Missing evidence penalty
    - Conflicting evidence penalty
    """
    if not citations:
        return 0.1 if not has_missing_evidence else 0.0
    
    # Average citation confidence
    avg_citation_confidence = sum(c.get('confidence', 0) for c in citations) / len(citations)
    
    # Bonus for multiple citations
    citation_count_bonus = min(0.2, len(citations) * 0.05)
    
    confidence = avg_citation_confidence + citation_count_bonus
    
    # Penalties
    if has_missing_evidence:
        confidence *= 0.5
    
    if has_conflicting_evidence:
        confidence *= 0.7
    
    return min(1.0, max(0.0, confidence))


def validate_citations(
    citations: list[dict],
    target_confidence: float
) -> tuple[bool, list[str]]:
    """
    Validate that citations support the claimed confidence.
    
    Returns:
        (is_valid, warnings)
    """
    warnings = []
    
    if target_confidence >= HIGH_CONFIDENCE_THRESHOLD:
        # High confidence requires citations
        if not citations:
            warnings.append('High confidence requires at least one citation')
            return False, warnings
        
        # Citations must meet minimum confidence
        for citation in citations:
            if citation.get('confidence', 0) < MIN_CITATION_CONFIDENCE:
                warnings.append(f"Citation '{citation.get('title', 'Unknown')}' has low confidence")
    
    return len(warnings) == 0, warnings


def should_disclose_missing_evidence(
    citations: list[dict],
    query: str
) -> tuple[bool, list[str]]:
    """
    Determine if missing evidence should be disclosed.
    
    Returns:
        (should_disclose, missing_evidence_list)
    """
    missing = []
    
    if not citations:
        missing.append(f"No evidence found for: {query}")
        return True, missing
    
    # Check if top citation is weak
    if citations[0].get('confidence', 0) < 0.3:
        missing.append("Low relevance matches found")
        return True, missing
    
    return False, []


def should_disclose_conflicting_evidence(
    citations: list[dict]
) -> tuple[bool, list[str]]:
    """
    Determine if conflicting evidence exists.
    
    Simple heuristic: if we have multiple citations with very different
    content, flag as potentially conflicting.
    
    Returns:
        (has_conflict, conflict_descriptions)
    """
    if len(citations) < 2:
        return False, []
    
    # For now, don't auto-detect conflicts
    # This would require LLM-based contradiction detection
    return False, []


def format_confidence_label(confidence: float) -> str:
    """Format confidence as human-readable label."""
    if confidence >= HIGH_CONFIDENCE_THRESHOLD:
        return "High"
    elif confidence >= MEDIUM_CONFIDENCE_THRESHOLD:
        return "Medium"
    else:
        return "Low"


def get_confidence_color(confidence: float) -> str:
    """Get color for confidence level."""
    if confidence >= HIGH_CONFIDENCE_THRESHOLD:
        return "green"
    elif confidence >= MEDIUM_CONFIDENCE_THRESHOLD:
        return "yellow"
    else:
        return "red"
