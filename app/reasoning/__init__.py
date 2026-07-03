"""
Multi-document reasoning module.

Provides reasoning capabilities across multiple documents:
- Comparison: Extract and compare facts
- Summarization: Aggregate information
- Contradiction Detection: Find conflicts
"""

from .multi_document_reasoner import (
    MultiDocumentReasoner,
    Document,
    Fact,
    ComparisonPoint,
    ComparisonResult,
    SummarizedInfo,
    SummarizationResult,
    Contradiction,
    ContradictionResult,
    ReasoningType,
)

__all__ = [
    "MultiDocumentReasoner",
    "Document",
    "Fact",
    "ComparisonPoint",
    "ComparisonResult",
    "SummarizedInfo",
    "SummarizationResult",
    "Contradiction",
    "ContradictionResult",
    "ReasoningType",
]
