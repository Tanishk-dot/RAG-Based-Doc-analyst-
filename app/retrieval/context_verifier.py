"""
Context verification module for RAG.

Verifies that retrieved context is sufficient before LLM generation.
Uses multiple confidence factors:
- Similarity scores from vector search
- Reranker scores
- Retrieval coverage

If confidence below threshold, prevents hallucination by returning
"Context is missing." instead of generating answer.
"""

import logging
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


# ============= Data Models =============


class ConfidenceLevel(str, Enum):
    """Confidence level enumeration."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INSUFFICIENT = "insufficient"


@dataclass
class SimilarityMetrics:
    """Similarity score metrics."""

    mean_similarity: float
    max_similarity: float
    min_similarity: float
    std_dev: float
    percentile_90: float

    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary."""
        return {
            "mean_similarity": self.mean_similarity,
            "max_similarity": self.max_similarity,
            "min_similarity": self.min_similarity,
            "std_dev": std_dev,
            "percentile_90": self.percentile_90,
        }


@dataclass
class RerankingMetrics:
    """Reranking score metrics."""

    mean_rerank_score: float
    max_rerank_score: float
    min_rerank_score: float
    has_rerank_scores: bool

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "mean_rerank_score": self.mean_rerank_score,
            "max_rerank_score": self.max_rerank_score,
            "min_rerank_score": self.min_rerank_score,
            "has_rerank_scores": self.has_rerank_scores,
        }


@dataclass
class CoverageMetrics:
    """Retrieval coverage metrics."""

    retrieved_count: int
    total_available: int
    coverage_ratio: float
    unique_sources: int
    avg_chunk_length: float

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "retrieved_count": self.retrieved_count,
            "total_available": self.total_available,
            "coverage_ratio": self.coverage_ratio,
            "unique_sources": self.unique_sources,
            "avg_chunk_length": self.avg_chunk_length,
        }


@dataclass
class ConfidenceScores:
    """Individual confidence component scores."""

    similarity_confidence: float  # 0.0-1.0
    reranking_confidence: float  # 0.0-1.0
    coverage_confidence: float  # 0.0-1.0
    overall_confidence: float  # 0.0-1.0

    def to_dict(self) -> Dict[str, float]:
        """Convert to dictionary."""
        return {
            "similarity_confidence": self.similarity_confidence,
            "reranking_confidence": self.reranking_confidence,
            "coverage_confidence": self.coverage_confidence,
            "overall_confidence": self.overall_confidence,
        }


@dataclass
class VerificationResult:
    """Context verification result."""

    query: str
    verified: bool  # True if context sufficient
    confidence_level: ConfidenceLevel
    confidence_scores: ConfidenceScores
    similarity_metrics: SimilarityMetrics
    reranking_metrics: RerankingMetrics
    coverage_metrics: CoverageMetrics
    reasoning: str
    recommendations: List[str]
    verification_time_ms: float

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "query": self.query,
            "verified": self.verified,
            "confidence_level": self.confidence_level.value,
            "confidence_scores": self.confidence_scores.to_dict(),
            "similarity_metrics": self.similarity_metrics.to_dict(),
            "reranking_metrics": self.reranking_metrics.to_dict(),
            "coverage_metrics": self.coverage_metrics.to_dict(),
            "reasoning": self.reasoning,
            "recommendations": self.recommendations,
            "verification_time_ms": self.verification_time_ms,
        }


# ============= Context Verifier =============


class ContextVerifier:
    """
    Verifies if retrieved context is sufficient for LLM generation.

    Uses multiple confidence factors:
    - Similarity scores from vector search
    - Reranker scores from reranking stage
    - Retrieval coverage metrics
    """

    def __init__(
        self,
        similarity_threshold: float = 0.5,
        reranking_threshold: float = 0.4,
        coverage_threshold: float = 0.3,
        overall_threshold: float = 0.5,
        min_retrieved_count: int = 2,
    ):
        """
        Initialize context verifier.

        Args:
            similarity_threshold: Min avg similarity score (0.0-1.0)
            reranking_threshold: Min avg reranking score (0.0-1.0)
            coverage_threshold: Min coverage ratio (0.0-1.0)
            overall_threshold: Min overall confidence (0.0-1.0)
            min_retrieved_count: Minimum documents to retrieve
        """
        self.similarity_threshold = similarity_threshold
        self.reranking_threshold = reranking_threshold
        self.coverage_threshold = coverage_threshold
        self.overall_threshold = overall_threshold
        self.min_retrieved_count = min_retrieved_count

        logger.info(
            f"ContextVerifier initialized: "
            f"sim_threshold={similarity_threshold}, "
            f"rerank_threshold={reranking_threshold}, "
            f"coverage_threshold={coverage_threshold}, "
            f"overall_threshold={overall_threshold}"
        )

    async def verify_context(
        self,
        query: str,
        retrieved_chunks: List[Dict[str, Any]],
        reranked_chunks: Optional[List[Dict[str, Any]]] = None,
    ) -> VerificationResult:
        """
        Verify if context is sufficient for answer generation.

        Args:
            query: User query
            retrieved_chunks: Chunks from retrieval stage
            reranked_chunks: Chunks after reranking (if available)

        Returns:
            VerificationResult with verification outcome
        """
        import time

        start_time = time.time()

        try:
            # Compute metrics
            similarity_metrics = self._compute_similarity_metrics(retrieved_chunks)
            reranking_metrics = self._compute_reranking_metrics(
                reranked_chunks or retrieved_chunks
            )
            coverage_metrics = self._compute_coverage_metrics(retrieved_chunks)

            # Compute confidence scores
            confidence_scores = self._compute_confidence_scores(
                similarity_metrics,
                reranking_metrics,
                coverage_metrics,
            )

            # Determine overall result
            verified = confidence_scores.overall_confidence >= self.overall_threshold
            confidence_level = self._get_confidence_level(
                confidence_scores.overall_confidence
            )

            # Generate reasoning
            reasoning = self._generate_reasoning(
                retrieved_chunks,
                confidence_scores,
                similarity_metrics,
                reranking_metrics,
                coverage_metrics,
            )

            # Generate recommendations
            recommendations = self._generate_recommendations(
                verified,
                confidence_scores,
                similarity_metrics,
                reranking_metrics,
                coverage_metrics,
            )

            verification_time = (time.time() - start_time) * 1000

            result = VerificationResult(
                query=query,
                verified=verified,
                confidence_level=confidence_level,
                confidence_scores=confidence_scores,
                similarity_metrics=similarity_metrics,
                reranking_metrics=reranking_metrics,
                coverage_metrics=coverage_metrics,
                reasoning=reasoning,
                recommendations=recommendations,
                verification_time_ms=verification_time,
            )

            logger.info(
                f"Context verification: verified={verified}, "
                f"confidence={confidence_scores.overall_confidence:.0%}"
            )

            return result

        except Exception as e:
            logger.error(f"Context verification error: {str(e)}")
            raise

    def _compute_similarity_metrics(
        self,
        chunks: List[Dict[str, Any]],
    ) -> SimilarityMetrics:
        """
        Compute similarity score metrics from retrieved chunks.

        Args:
            chunks: Retrieved chunks with similarity scores

        Returns:
            SimilarityMetrics object
        """
        if not chunks:
            return SimilarityMetrics(
                mean_similarity=0.0,
                max_similarity=0.0,
                min_similarity=0.0,
                std_dev=0.0,
                percentile_90=0.0,
            )

        # Extract similarity scores
        scores = [
            chunk.get("vector_score", 0.0) or chunk.get("similarity_score", 0.0)
            for chunk in chunks
        ]

        if not scores:
            return SimilarityMetrics(
                mean_similarity=0.0,
                max_similarity=0.0,
                min_similarity=0.0,
                std_dev=0.0,
                percentile_90=0.0,
            )

        import statistics

        mean_score = statistics.mean(scores)
        max_score = max(scores)
        min_score = min(scores)

        if len(scores) > 1:
            std_dev = statistics.stdev(scores)
        else:
            std_dev = 0.0

        # Compute 90th percentile
        sorted_scores = sorted(scores)
        percentile_idx = max(0, int(len(sorted_scores) * 0.9) - 1)
        percentile_90 = sorted_scores[percentile_idx]

        return SimilarityMetrics(
            mean_similarity=mean_score,
            max_similarity=max_score,
            min_similarity=min_score,
            std_dev=std_dev,
            percentile_90=percentile_90,
        )

    def _compute_reranking_metrics(
        self,
        chunks: List[Dict[str, Any]],
    ) -> RerankingMetrics:
        """
        Compute reranking score metrics.

        Args:
            chunks: Chunks with reranking scores

        Returns:
            RerankingMetrics object
        """
        # Check if reranking scores exist
        rerank_scores = [
            chunk.get("rerank_score")
            for chunk in chunks
            if chunk.get("rerank_score") is not None
        ]

        if not rerank_scores:
            return RerankingMetrics(
                mean_rerank_score=0.0,
                max_rerank_score=0.0,
                min_rerank_score=0.0,
                has_rerank_scores=False,
            )

        import statistics

        mean_score = statistics.mean(rerank_scores)
        max_score = max(rerank_scores)
        min_score = min(rerank_scores)

        return RerankingMetrics(
            mean_rerank_score=mean_score,
            max_rerank_score=max_score,
            min_rerank_score=min_score,
            has_rerank_scores=True,
        )

    def _compute_coverage_metrics(
        self,
        chunks: List[Dict[str, Any]],
    ) -> CoverageMetrics:
        """
        Compute retrieval coverage metrics.

        Args:
            chunks: Retrieved chunks

        Returns:
            CoverageMetrics object
        """
        retrieved_count = len(chunks)

        # Estimate total available (use retrieved count as proxy)
        total_available = max(retrieved_count * 2, 10)

        coverage_ratio = retrieved_count / total_available if total_available > 0 else 0.0

        # Count unique sources
        unique_sources = len(
            set(chunk.get("source_file", "unknown") for chunk in chunks)
        )

        # Compute average chunk length
        if chunks:
            avg_length = sum(
                len(chunk.get("text", "")) for chunk in chunks
            ) / len(chunks)
        else:
            avg_length = 0.0

        return CoverageMetrics(
            retrieved_count=retrieved_count,
            total_available=total_available,
            coverage_ratio=coverage_ratio,
            unique_sources=unique_sources,
            avg_chunk_length=avg_length,
        )

    def _compute_confidence_scores(
        self,
        similarity_metrics: SimilarityMetrics,
        reranking_metrics: RerankingMetrics,
        coverage_metrics: CoverageMetrics,
    ) -> ConfidenceScores:
        """
        Compute confidence scores for each factor.

        Args:
            similarity_metrics: Vector search similarity scores
            reranking_metrics: Reranking scores
            coverage_metrics: Retrieval coverage

        Returns:
            ConfidenceScores object
        """
        # Similarity confidence: based on mean similarity score
        # Normalize to 0-1 range (assuming similarity is 0-1)
        similarity_confidence = min(1.0, similarity_metrics.mean_similarity)

        # Reranking confidence
        if reranking_metrics.has_rerank_scores:
            reranking_confidence = min(1.0, reranking_metrics.mean_rerank_score)
        else:
            # No reranking scores, use 0.5 as neutral
            reranking_confidence = 0.5

        # Coverage confidence
        # High confidence if we have multiple documents from multiple sources
        coverage_score = 0.0

        # Factor 1: Number of retrieved documents
        if coverage_metrics.retrieved_count >= self.min_retrieved_count:
            coverage_score += 0.4
        elif coverage_metrics.retrieved_count >= 1:
            coverage_score += 0.2

        # Factor 2: Coverage ratio
        coverage_score += min(0.3, coverage_metrics.coverage_ratio)

        # Factor 3: Unique sources
        if coverage_metrics.unique_sources >= 2:
            coverage_score += 0.3
        elif coverage_metrics.unique_sources >= 1:
            coverage_score += 0.15

        coverage_confidence = min(1.0, coverage_score)

        # Overall confidence: weighted average
        # Weights: similarity (40%), reranking (30%), coverage (30%)
        overall_confidence = (
            similarity_confidence * 0.4
            + reranking_confidence * 0.3
            + coverage_confidence * 0.3
        )

        return ConfidenceScores(
            similarity_confidence=similarity_confidence,
            reranking_confidence=reranking_confidence,
            coverage_confidence=coverage_confidence,
            overall_confidence=overall_confidence,
        )

    def _get_confidence_level(self, confidence: float) -> ConfidenceLevel:
        """Determine confidence level from score."""
        if confidence >= 0.7:
            return ConfidenceLevel.HIGH
        elif confidence >= 0.5:
            return ConfidenceLevel.MEDIUM
        elif confidence >= 0.3:
            return ConfidenceLevel.LOW
        else:
            return ConfidenceLevel.INSUFFICIENT

    def _generate_reasoning(
        self,
        chunks: List[Dict[str, Any]],
        confidence_scores: ConfidenceScores,
        similarity_metrics: SimilarityMetrics,
        reranking_metrics: RerankingMetrics,
        coverage_metrics: CoverageMetrics,
    ) -> str:
        """Generate human-readable reasoning for verification."""
        lines = []

        lines.append("Context Verification Analysis:")
        lines.append("")

        # Similarity analysis
        lines.append(
            f"Similarity Scores: Mean={similarity_metrics.mean_similarity:.2f}, "
            f"Max={similarity_metrics.max_similarity:.2f}, "
            f"Min={similarity_metrics.min_similarity:.2f}"
        )
        if similarity_metrics.mean_similarity >= self.similarity_threshold:
            lines.append(f"  ✓ Strong semantic match (>{self.similarity_threshold})")
        else:
            lines.append(
                f"  ✗ Weak semantic match (<{self.similarity_threshold})"
            )

        # Reranking analysis
        if reranking_metrics.has_rerank_scores:
            lines.append(
                f"Reranking Scores: Mean={reranking_metrics.mean_rerank_score:.2f}, "
                f"Max={reranking_metrics.max_rerank_score:.2f}"
            )
            if reranking_metrics.mean_rerank_score >= self.reranking_threshold:
                lines.append(
                    f"  ✓ High relevance after reranking (>{self.reranking_threshold})"
                )
            else:
                lines.append(
                    f"  ✗ Low relevance after reranking (<{self.reranking_threshold})"
                )
        else:
            lines.append("Reranking Scores: Not available (using retrieval scores)")

        # Coverage analysis
        lines.append(
            f"Coverage: {coverage_metrics.retrieved_count} docs from "
            f"{coverage_metrics.unique_sources} sources "
            f"({coverage_metrics.coverage_ratio:.0%} coverage)"
        )
        if coverage_metrics.retrieved_count >= self.min_retrieved_count:
            lines.append(
                f"  ✓ Sufficient document count (>={self.min_retrieved_count})"
            )
        else:
            lines.append(
                f"  ✗ Insufficient documents (<{self.min_retrieved_count})"
            )

        # Overall assessment
        lines.append("")
        lines.append(
            f"Overall Confidence: {confidence_scores.overall_confidence:.0%} "
            f"(Threshold: {self.overall_threshold:.0%})"
        )

        return "\n".join(lines)

    def _generate_recommendations(
        self,
        verified: bool,
        confidence_scores: ConfidenceScores,
        similarity_metrics: SimilarityMetrics,
        reranking_metrics: RerankingMetrics,
        coverage_metrics: CoverageMetrics,
    ) -> List[str]:
        """Generate recommendations based on verification."""
        recommendations = []

        if verified:
            recommendations.append("Context is sufficient for answer generation.")
        else:
            recommendations.append(
                "Context is missing. Cannot generate reliable answer."
            )

        # Specific recommendations
        if similarity_metrics.mean_similarity < self.similarity_threshold:
            recommendations.append(
                "Similarity scores are low. Consider reformulating the query "
                "or expanding the search."
            )

        if (
            reranking_metrics.has_rerank_scores
            and reranking_metrics.mean_rerank_score < self.reranking_threshold
        ):
            recommendations.append(
                "Reranking scores are low. Retrieved documents may not be relevant."
            )

        if coverage_metrics.retrieved_count < self.min_retrieved_count:
            recommendations.append(
                f"Only {coverage_metrics.retrieved_count} documents retrieved. "
                f"Recommend retrieval of at least {self.min_retrieved_count}."
            )

        if coverage_metrics.unique_sources == 1:
            recommendations.append(
                "All documents from single source. Seek information from multiple sources."
            )

        if coverage_metrics.avg_chunk_length < 50:
            recommendations.append(
                "Average chunk size is small. Consider using longer chunks."
            )

        return recommendations


# ============= Convenience Functions =============


async def verify_context(
    query: str,
    retrieved_chunks: List[Dict[str, Any]],
    reranked_chunks: Optional[List[Dict[str, Any]]] = None,
    overall_threshold: float = 0.5,
) -> VerificationResult:
    """
    Verify context sufficiency (convenience function).

    Args:
        query: User query
        retrieved_chunks: Retrieved chunks
        reranked_chunks: Reranked chunks (optional)
        overall_threshold: Confidence threshold

    Returns:
        VerificationResult
    """
    verifier = ContextVerifier(overall_threshold=overall_threshold)
    return await verifier.verify_context(query, retrieved_chunks, reranked_chunks)


def should_answer(verification_result: VerificationResult) -> Tuple[bool, str]:
    """
    Determine if LLM should generate answer based on verification.

    Args:
        verification_result: Context verification result

    Returns:
        Tuple of (should_answer, message)
    """
    if verification_result.verified:
        return True, "Context verified. Proceeding with answer generation."
    else:
        return False, "Context is missing."
