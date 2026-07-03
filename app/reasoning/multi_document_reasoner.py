"""
Multi-document reasoning module.

Enables reasoning across multiple documents:
- Comparison: Extract and compare facts across documents
- Summarization: Aggregate information from multiple sources
- Contradiction Detection: Find conflicting statements

Uses semantic similarity (CrossEncoder) to identify comparable
concepts and detect contradictions across documents.
"""

import logging
import asyncio
import time
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from concurrent.futures import ThreadPoolExecutor

try:
    from sentence_transformers import CrossEncoder
except ImportError:
    CrossEncoder = None

logger = logging.getLogger(__name__)


class ReasoningType(str, Enum):
    """Types of multi-document reasoning."""

    COMPARISON = "comparison"
    SUMMARIZATION = "summarization"
    CONTRADICTION_DETECTION = "contradiction_detection"


@dataclass
class Document:
    """Document for reasoning."""

    doc_id: str
    source_file: str
    page_number: Optional[int]
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Fact:
    """Extracted fact from a document."""

    fact_text: str
    doc_id: str
    source_file: str
    page_number: Optional[int]
    confidence: float  # 0.0-1.0


@dataclass
class ComparisonPoint:
    """Comparison between facts across documents."""

    concept: str  # What is being compared
    facts: List[Fact]  # Facts for this concept
    similarities: List[float]  # Similarity scores between fact pairs
    differences: List[str]  # Noted differences
    consensus: bool  # True if all documents agree


@dataclass
class ComparisonResult:
    """Result of multi-document comparison."""

    success: bool
    query: str
    comparison_points: List[ComparisonPoint] = field(default_factory=list)
    agreements: List[str] = field(default_factory=list)
    disagreements: List[str] = field(default_factory=list)
    confidence_score: float = 0.0
    reasoning_time_ms: float = 0.0
    error: Optional[str] = None


@dataclass
class SummarizedInfo:
    """Information aggregated from multiple documents."""

    topic: str
    aggregated_statement: str
    supporting_facts: List[Fact]
    consensus_level: float  # 0.0-1.0 (how much docs agree)
    unique_perspectives: List[str]  # Perspectives unique to certain documents


@dataclass
class SummarizationResult:
    """Result of multi-document summarization."""

    success: bool
    query: str
    summarized_info: List[SummarizedInfo] = field(default_factory=list)
    overall_summary: str = ""
    doc_coverage: Dict[str, int] = field(default_factory=dict)  # docs used per topic
    consensus_average: float = 0.0
    reasoning_time_ms: float = 0.0
    error: Optional[str] = None


@dataclass
class Contradiction:
    """Detected contradiction between documents."""

    concept: str
    statement1: str
    statement2: str
    doc1: str
    doc2: str
    confidence: float  # 0.0-1.0 (how confident it's a real contradiction)
    category: str  # "factual", "numerical", "temporal", "logical"


@dataclass
class ContradictionResult:
    """Result of contradiction detection."""

    success: bool
    query: str
    contradictions: List[Contradiction] = field(default_factory=list)
    contradiction_count: int = 0
    high_confidence_count: int = 0  # confidence >= 0.7
    consistency_score: float = 1.0  # 1.0 = no contradictions, 0.0 = all contradict
    reasoning_time_ms: float = 0.0
    error: Optional[str] = None


class MultiDocumentReasoner:
    """Performs reasoning across multiple documents."""

    def __init__(self, executor: Optional[ThreadPoolExecutor] = None):
        """
        Initialize multi-document reasoner.

        Args:
            executor: Optional ThreadPoolExecutor for blocking operations
        """
        self.executor = executor or ThreadPoolExecutor(max_workers=2)
        self.reranker = None

        # Try to load CrossEncoder for semantic similarity
        try:
            self.reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-12-v2")
        except Exception as e:
            logger.warning(f"Could not load CrossEncoder: {e}")
            self.reranker = None

    async def compare_documents(
        self,
        query: str,
        documents: List[Document],
        concepts: Optional[List[str]] = None,
    ) -> ComparisonResult:
        """
        Compare information across multiple documents.

        Extracts comparable facts and identifies agreements/disagreements.

        Args:
            query: User query for context
            documents: Documents to compare
            concepts: Optional specific concepts to compare (else auto-detect)

        Returns:
            ComparisonResult with comparison points
        """
        start_time = time.time()

        try:
            if not documents:
                return ComparisonResult(
                    success=False,
                    query=query,
                    error="No documents provided",
                )

            if len(documents) < 2:
                return ComparisonResult(
                    success=False,
                    query=query,
                    error="At least 2 documents required for comparison",
                )

            # Extract facts from each document
            facts_by_doc = {}
            loop = asyncio.get_event_loop()

            for doc in documents:
                facts = await loop.run_in_executor(
                    self.executor,
                    self._extract_facts,
                    doc.text,
                    query,
                )
                facts_by_doc[doc.doc_id] = [
                    Fact(
                        fact_text=f,
                        doc_id=doc.doc_id,
                        source_file=doc.source_file,
                        page_number=doc.page_number,
                        confidence=0.7,  # Default confidence
                    )
                    for f in facts
                ]

            # Find comparable facts
            comparison_points = self._find_comparable_facts(
                facts_by_doc, documents
            )

            # Calculate metrics
            agreements = self._extract_agreements(comparison_points)
            disagreements = self._extract_disagreements(comparison_points)
            confidence = self._calculate_comparison_confidence(comparison_points)

            reasoning_time_ms = (time.time() - start_time) * 1000

            return ComparisonResult(
                success=True,
                query=query,
                comparison_points=comparison_points,
                agreements=agreements,
                disagreements=disagreements,
                confidence_score=confidence,
                reasoning_time_ms=reasoning_time_ms,
            )

        except Exception as e:
            reasoning_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Comparison error: {e}")
            return ComparisonResult(
                success=False,
                query=query,
                error=str(e),
                reasoning_time_ms=reasoning_time_ms,
            )

    async def summarize_documents(
        self,
        query: str,
        documents: List[Document],
    ) -> SummarizationResult:
        """
        Summarize information across multiple documents.

        Aggregates information from all sources on key topics.

        Args:
            query: Query for context
            documents: Documents to summarize

        Returns:
            SummarizationResult with aggregated information
        """
        start_time = time.time()

        try:
            if not documents:
                return SummarizationResult(
                    success=False,
                    query=query,
                    error="No documents provided",
                )

            # Extract facts from each document
            facts_by_doc = {}
            loop = asyncio.get_event_loop()

            for doc in documents:
                facts = await loop.run_in_executor(
                    self.executor,
                    self._extract_facts,
                    doc.text,
                    query,
                )
                facts_by_doc[doc.doc_id] = [
                    Fact(
                        fact_text=f,
                        doc_id=doc.doc_id,
                        source_file=doc.source_file,
                        page_number=doc.page_number,
                        confidence=0.75,
                    )
                    for f in facts
                ]

            # Group facts by topic/concept
            topics = self._extract_topics(facts_by_doc)

            # Create summarized info for each topic
            summarized_info = []
            doc_coverage = {}

            for topic in topics:
                info = self._create_summarized_info(
                    topic, facts_by_doc, documents
                )
                summarized_info.append(info)

                # Track which docs covered this topic
                for fact in info.supporting_facts:
                    doc_coverage[fact.source_file] = (
                        doc_coverage.get(fact.source_file, 0) + 1
                    )

            # Generate overall summary
            overall_summary = self._generate_overall_summary(
                summarized_info, query
            )

            # Calculate consensus
            consensus_average = (
                sum(info.consensus_level for info in summarized_info)
                / len(summarized_info)
                if summarized_info
                else 0.0
            )

            reasoning_time_ms = (time.time() - start_time) * 1000

            return SummarizationResult(
                success=True,
                query=query,
                summarized_info=summarized_info,
                overall_summary=overall_summary,
                doc_coverage=doc_coverage,
                consensus_average=consensus_average,
                reasoning_time_ms=reasoning_time_ms,
            )

        except Exception as e:
            reasoning_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Summarization error: {e}")
            return SummarizationResult(
                success=False,
                query=query,
                error=str(e),
                reasoning_time_ms=reasoning_time_ms,
            )

    async def detect_contradictions(
        self,
        query: str,
        documents: List[Document],
    ) -> ContradictionResult:
        """
        Detect contradictions across documents.

        Identifies conflicting statements, numerical discrepancies, etc.

        Args:
            query: Query for context
            documents: Documents to analyze

        Returns:
            ContradictionResult with detected contradictions
        """
        start_time = time.time()

        try:
            if not documents:
                return ContradictionResult(
                    success=False,
                    query=query,
                    error="No documents provided",
                )

            if len(documents) < 2:
                return ContradictionResult(
                    success=False,
                    query=query,
                    error="At least 2 documents required",
                )

            # Extract facts from each document
            facts_by_doc = {}
            loop = asyncio.get_event_loop()

            for doc in documents:
                facts = await loop.run_in_executor(
                    self.executor,
                    self._extract_facts,
                    doc.text,
                    query,
                )
                facts_by_doc[doc.doc_id] = [
                    Fact(
                        fact_text=f,
                        doc_id=doc.doc_id,
                        source_file=doc.source_file,
                        page_number=doc.page_number,
                        confidence=0.75,
                    )
                    for f in facts
                ]

            # Compare facts pairwise
            contradictions = self._find_contradictions(
                facts_by_doc, documents
            )

            # Calculate metrics
            contradiction_count = len(contradictions)
            high_confidence_count = sum(
                1 for c in contradictions if c.confidence >= 0.7
            )
            consistency_score = max(
                0.0, 1.0 - (contradiction_count / 10.0)
            )  # Normalized

            reasoning_time_ms = (time.time() - start_time) * 1000

            return ContradictionResult(
                success=True,
                query=query,
                contradictions=contradictions,
                contradiction_count=contradiction_count,
                high_confidence_count=high_confidence_count,
                consistency_score=consistency_score,
                reasoning_time_ms=reasoning_time_ms,
            )

        except Exception as e:
            reasoning_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Contradiction detection error: {e}")
            return ContradictionResult(
                success=False,
                query=query,
                error=str(e),
                reasoning_time_ms=reasoning_time_ms,
            )

    def _extract_facts(self, text: str, query: str) -> List[str]:
        """
        Extract key facts from text relevant to query.

        Heuristic: Split on sentences and filter for query relevance.
        In production, would use NLP model.

        Args:
            text: Document text
            query: Query context

        Returns:
            List of fact strings
        """
        # Simple sentence splitting
        sentences = [s.strip() for s in text.split(".") if s.strip()]

        # Filter for relevance (heuristic: contains query terms or is substantive)
        query_terms = set(query.lower().split())
        facts = []

        for sent in sentences:
            sent_lower = sent.lower()

            # Check if contains any query terms or is substantive statement
            if any(term in sent_lower for term in query_terms):
                facts.append(sent)
            elif len(sent.split()) >= 8:  # Substantive statement
                facts.append(sent)

        return facts[:10]  # Limit to top 10 facts

    def _find_comparable_facts(
        self,
        facts_by_doc: Dict[str, List[Fact]],
        documents: List[Document],
    ) -> List[ComparisonPoint]:
        """
        Find facts that can be compared across documents.

        Uses semantic similarity to group comparable facts.

        Args:
            facts_by_doc: Facts extracted from each document
            documents: Documents (for metadata)

        Returns:
            List of comparison points
        """
        comparison_points = []

        # Get all unique facts
        all_facts = []
        for facts in facts_by_doc.values():
            all_facts.extend(facts)

        if not all_facts:
            return comparison_points

        # Simple grouping: if facts contain similar keywords, compare them
        # In production, would use semantic clustering
        fact_texts = [f.fact_text for f in all_facts]

        # Group by document pairs
        doc_ids = list(facts_by_doc.keys())

        for i, doc1_id in enumerate(doc_ids):
            for doc2_id in doc_ids[i + 1 :]:
                doc1_facts = facts_by_doc[doc1_id]
                doc2_facts = facts_by_doc[doc2_id]

                # Compare each pair
                for f1 in doc1_facts[:3]:  # Limit comparisons
                    for f2 in doc2_facts[:3]:
                        if self._are_comparable(f1.fact_text, f2.fact_text):
                            similarity = self._compute_similarity(
                                f1.fact_text, f2.fact_text
                            )

                            if similarity > 0.5:
                                concept = self._extract_concept(
                                    f1.fact_text, f2.fact_text
                                )

                                comparison_points.append(
                                    ComparisonPoint(
                                        concept=concept,
                                        facts=[f1, f2],
                                        similarities=[similarity],
                                        differences=self._find_differences(
                                            f1.fact_text, f2.fact_text
                                        ),
                                        consensus=similarity > 0.8,
                                    )
                                )

        return comparison_points[:5]  # Limit to top 5 comparisons

    def _find_contradictions(
        self,
        facts_by_doc: Dict[str, List[Fact]],
        documents: List[Document],
    ) -> List[Contradiction]:
        """
        Find contradictions between facts in different documents.

        Args:
            facts_by_doc: Facts extracted from each document
            documents: Documents (for metadata)

        Returns:
            List of detected contradictions
        """
        contradictions = []

        doc_ids = list(facts_by_doc.keys())

        for i, doc1_id in enumerate(doc_ids):
            for doc2_id in doc_ids[i + 1 :]:
                doc1_facts = facts_by_doc[doc1_id]
                doc2_facts = facts_by_doc[doc2_id]

                for f1 in doc1_facts[:3]:
                    for f2 in doc2_facts[:3]:
                        # Check if facts are contradictory
                        contradiction_score = self._check_contradiction(
                            f1.fact_text, f2.fact_text
                        )

                        if contradiction_score > 0.6:
                            category = self._categorize_contradiction(
                                f1.fact_text, f2.fact_text
                            )

                            contradictions.append(
                                Contradiction(
                                    concept=self._extract_concept(
                                        f1.fact_text, f2.fact_text
                                    ),
                                    statement1=f1.fact_text,
                                    statement2=f2.fact_text,
                                    doc1=f1.source_file,
                                    doc2=f2.source_file,
                                    confidence=contradiction_score,
                                    category=category,
                                )
                            )

        return contradictions

    def _are_comparable(self, fact1: str, fact2: str) -> bool:
        """Check if two facts are comparable."""
        # Heuristic: Share significant keywords
        words1 = set(fact1.lower().split())
        words2 = set(fact2.lower().split())

        # Remove common words
        common_words = {"the", "a", "is", "are", "to", "of", "in", "on", "and"}
        words1 -= common_words
        words2 -= common_words

        overlap = len(words1 & words2)
        return overlap >= 2  # At least 2 keywords in common

    def _compute_similarity(self, fact1: str, fact2: str) -> float:
        """Compute semantic similarity between two facts."""
        if not self.reranker:
            # Fallback: keyword overlap
            words1 = set(fact1.lower().split())
            words2 = set(fact2.lower().split())
            overlap = len(words1 & words2)
            total = len(words1 | words2)
            return overlap / total if total > 0 else 0.0

        # Use CrossEncoder
        try:
            score = self.reranker.predict([[fact1, fact2]])[0]
            # Normalize to 0-1
            return (score + 5) / 10.0  # CrossEncoder typically -5 to 5
        except Exception as e:
            logger.warning(f"Similarity computation error: {e}")
            return 0.5

    def _check_contradiction(self, fact1: str, fact2: str) -> float:
        """
        Check if two facts contradict each other.

        Returns confidence score 0.0-1.0.
        """
        # Heuristic: Look for negation patterns
        negation_words = {"not", "no", "deny", "reject", "against", "exclude"}

        f1_lower = fact1.lower()
        f2_lower = fact2.lower()

        # Check for direct negation
        f1_negated = any(word in f1_lower for word in negation_words)
        f2_negated = any(word in f2_lower for word in negation_words)

        # If one is negated and they're similar, likely contradiction
        if f1_negated != f2_negated:
            similarity = self._compute_similarity(fact1, fact2)
            if similarity > 0.6:
                return 0.7  # Medium-high confidence

        # Check for numerical contradictions
        import re

        numbers1 = re.findall(r"\d+", fact1)
        numbers2 = re.findall(r"\d+", fact2)

        if numbers1 and numbers2 and numbers1[0] != numbers2[0]:
            similarity = self._compute_similarity(fact1, fact2)
            if similarity > 0.7:
                return 0.75  # Higher confidence for numerical contradictions

        return 0.0

    def _extract_concept(self, fact1: str, fact2: str) -> str:
        """Extract the main concept being compared/contradicted."""
        # Heuristic: First few words often contain the subject
        words1 = fact1.split()[:5]
        words2 = fact2.split()[:5]

        common = [w for w in words1 if w in words2]
        return " ".join(common) if common else fact1[:30]

    def _find_differences(self, fact1: str, fact2: str) -> List[str]:
        """Find differences between two similar facts."""
        # Simple: identify words that differ
        words1 = set(fact1.lower().split())
        words2 = set(fact2.lower().split())

        only_in_1 = words1 - words2
        only_in_2 = words2 - words1

        differences = []
        if only_in_1:
            differences.append(f"Fact 1 mentions: {', '.join(list(only_in_1)[:3])}")
        if only_in_2:
            differences.append(f"Fact 2 mentions: {', '.join(list(only_in_2)[:3])}")

        return differences

    def _extract_topics(
        self, facts_by_doc: Dict[str, List[Fact]]
    ) -> List[str]:
        """Extract main topics/concepts from facts."""
        topics = set()

        for facts in facts_by_doc.values():
            for fact in facts[:3]:
                # Simple: first 5 words
                words = fact.fact_text.split()[:5]
                topic = " ".join(words)
                topics.add(topic)

        return list(topics)

    def _create_summarized_info(
        self,
        topic: str,
        facts_by_doc: Dict[str, List[Fact]],
        documents: List[Document],
    ) -> SummarizedInfo:
        """Create summarized info for a topic."""
        # Find all facts related to this topic
        supporting_facts = []

        for facts in facts_by_doc.values():
            for fact in facts:
                if any(word in fact.fact_text.lower() for word in topic.lower().split()):
                    supporting_facts.append(fact)

        supporting_facts = supporting_facts[:5]  # Limit to 5

        # Calculate consensus
        consensus = (
            1.0 if len(supporting_facts) >= len(facts_by_doc) else 0.5
        )

        # Generate statement
        if supporting_facts:
            aggregated = (
                f"Multiple sources discuss {topic}. "
                f"Key points: {', '.join(f.fact_text[:30] for f in supporting_facts[:2])}"
            )
        else:
            aggregated = f"No specific information found on {topic}"

        return SummarizedInfo(
            topic=topic,
            aggregated_statement=aggregated,
            supporting_facts=supporting_facts,
            consensus_level=consensus,
            unique_perspectives=[],
        )

    def _generate_overall_summary(
        self, summarized_info: List[SummarizedInfo], query: str
    ) -> str:
        """Generate overall summary across topics."""
        if not summarized_info:
            return "No information available."

        topics = [info.topic for info in summarized_info]
        return (
            f"Based on {len(summarized_info)} key topics: "
            f"{', '.join(topics[:3])}. "
            f"Average consensus across sources: "
            f"{sum(info.consensus_level for info in summarized_info) / len(summarized_info):.0%}"
        )

    def _categorize_contradiction(self, fact1: str, fact2: str) -> str:
        """Categorize the type of contradiction."""
        import re

        # Check for numerical contradiction
        if re.search(r"\d+", fact1) and re.search(r"\d+", fact2):
            return "numerical"

        # Check for logical contradiction
        if any(word in fact1.lower() for word in ["always", "never"]):
            return "logical"

        # Check for temporal contradiction
        if any(
            word in fact1.lower()
            for word in ["before", "after", "earlier", "later"]
        ):
            return "temporal"

        return "factual"

    def _calculate_comparison_confidence(
        self, comparison_points: List[ComparisonPoint]
    ) -> float:
        """Calculate overall confidence in comparisons."""
        if not comparison_points:
            return 0.0

        # Average similarity scores
        all_similarities = [
            sim for cp in comparison_points for sim in cp.similarities
        ]

        return (
            sum(all_similarities) / len(all_similarities)
            if all_similarities
            else 0.0
        )
