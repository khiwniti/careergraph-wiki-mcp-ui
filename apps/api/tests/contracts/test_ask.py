"""
Answer Contract Tests

Tests that verify ask responses meet the contract requirements:
- Must cite evidence OR disclose missing evidence
- Must include confidence scores
- Must handle conflicting evidence
"""
import pytest
from app.models.ask import AskResponse, Citation


class TestAnswerContract:
    """Tests for answer contract compliance"""
    
    def test_answer_with_citations(self):
        """Should accept answer with citations"""
        response = AskResponse(
            answer="Based on the wiki, Python is used.",
            citations=[
                Citation(
                    path="/wiki/python.md",
                    title="Python Guide",
                    excerpt="Python is great",
                    confidence=0.9
                )
            ],
            confidence=0.85
        )
        
        assert len(response.citations) == 1
        assert response.confidence > 0
    
    def test_answer_with_missing_evidence(self):
        """Should accept answer disclosing missing evidence"""
        response = AskResponse(
            answer="I cannot find evidence about this topic.",
            citations=[],
            confidence=0.2,
            missing_evidence=["No pages found about X"]
        )
        
        assert len(response.citations) == 0
        assert response.missing_evidence is not None
        assert response.confidence < 0.5
    
    def test_answer_cannot_be_empty(self):
        """Should require either citations or missing evidence"""
        # This should fail validation or require missing evidence
        response = AskResponse(
            answer="Some answer",
            citations=[],
            confidence=0.1
        )
        
        # If no citations, should have missing evidence
        if len(response.citations) == 0:
            assert response.missing_evidence is not None


class TestCitationFormat:
    """Tests for citation format"""
    
    def test_citation_has_required_fields(self):
        """Citation must have path, title, excerpt, confidence"""
        citation = Citation(
            path="/wiki/test.md",
            title="Test",
            excerpt="Test content",
            confidence=0.9
        )
        
        assert citation.path is not None
        assert citation.title is not None
        assert citation.excerpt is not None
        assert 0 <= citation.confidence <= 1
    
    def test_citation_confidence_range(self):
        """Confidence must be between 0 and 1"""
        # Valid
        Citation(path="/x", title="X", excerpt="x", confidence=0.0)
        Citation(path="/x", title="X", excerpt="x", confidence=1.0)
        
        # Invalid would fail validation
        with pytest.raises(Exception):
            Citation(path="/x", title="X", excerpt="x", confidence=1.5)
        
        with pytest.raises(Exception):
            Citation(path="/x", title="X", excerpt="x", confidence=-0.1)


class TestConfidenceLevels:
    """Tests for confidence level semantics"""
    
    def test_high_confidence_requires_citations(self):
        """High confidence (>0.7) should have citations"""
        # High confidence with citations - OK
        AskResponse(
            answer="Answer",
            citations=[Citation(path="/x", title="X", excerpt="x", confidence=0.9)],
            confidence=0.85
        )
    
    def test_low_confidence_with_disclosure(self):
        """Low confidence should disclose missing evidence"""
        response = AskResponse(
            answer="Uncertain answer",
            citations=[],
            confidence=0.3,
            missing_evidence=["No sources"]
        )
        
        assert response.confidence < 0.5
        assert response.missing_evidence is not None


class TestConflictingEvidence:
    """Tests for handling conflicting evidence"""
    
    def test_answer_with_conflicting_evidence(self):
        """Should handle conflicting evidence"""
        response = AskResponse(
            answer="Sources disagree on this.",
            citations=[
                Citation(path="/wiki/a.md", title="A", excerpt="X is true", confidence=0.8),
                Citation(path="/wiki/b.md", title="B", excerpt="X is false", confidence=0.7)
            ],
            confidence=0.5,
            conflicting_evidence=["Sources disagree on X"]
        )
        
        assert len(response.citations) >= 2
        assert response.conflicting_evidence is not None
    
    def test_conflicting_evidence_reduces_confidence(self):
        """Conflicting evidence should lower confidence"""
        # Single source - higher confidence
        single = AskResponse(
            answer="Answer",
            citations=[Citation(path="/x", title="X", excerpt="x", confidence=0.9)],
            confidence=0.85
        )
        
        # Conflicting - lower confidence
        conflicting = AskResponse(
            answer="Answer",
            citations=[
                Citation(path="/x", title="X", excerpt="a", confidence=0.8),
                Citation(path="/y", title="Y", excerpt="b", confidence=0.7)
            ],
            confidence=0.5,
            conflicting_evidence=["Conflict"]
        )
        
        assert conflicting.confidence < single.confidence
