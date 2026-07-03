"""
Query router for intelligent query classification and retrieval strategy selection.

Classifies queries into types (Fact Search, Summary, Comparison) and recommends
optimal retrieval strategies (BM25 heavy, Vector heavy, Balanced Hybrid).

Phase 9: Query Router with multi-classifier approach
"""

import logging
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class QueryType(str, Enum):
    """Classification of query type."""

    FACT_SEARCH = "fact_search"  # Questions requiring specific facts/entities
    SUMMARY = "summary"  # Questions requiring overview/explanation
    COMPARISON = "comparison"  # Questions comparing entities/concepts


class RetrievalStrategy(str, Enum):
    """Recommended retrieval strategy based on query type."""

    BM25_HEAVY = "bm25_heavy"  # 70% BM25, 30% vector
    VECTOR_HEAVY = "vector_heavy"  # 30% BM25, 70% vector
    BALANCED = "balanced"  # 50% BM25, 50% vector


@dataclass
class RoutingDecision:
    """Routing decision with classification and strategy."""

    query: str
    query_type: QueryType
    strategy: RetrievalStrategy
    confidence: float
    bm25_weight: float
    vector_weight: float
    reasoning: str


class QueryClassifier:
    """Multi-classifier approach for query type classification."""

    # Question words for fact search
    FACT_QUESTION_WORDS = {
        "who": 1.0,
        "what": 0.8,
        "when": 1.0,
        "where": 1.0,
        "how": 0.9,
        "which": 0.7,
        "is": 0.5,
        "are": 0.5,
        "was": 0.5,
        "were": 0.5,
    }

    # Keywords for summary queries
    SUMMARY_KEYWORDS = {
        "summarize": 1.0,
        "summary": 1.0,
        "explain": 0.9,
        "overview": 1.0,
        "introduction": 0.8,
        "background": 0.8,
        "describe": 0.7,
        "tell": 0.6,
        "what": 0.4,
        "understand": 0.6,
    }

    # Keywords for comparison queries
    COMPARISON_KEYWORDS = {
        "compare": 1.0,
        "difference": 1.0,
        "differences": 1.0,
        "vs": 1.0,
        "versus": 1.0,
        "better": 0.9,
        "worse": 0.9,
        "similar": 0.8,
        "different": 0.7,
        "advantage": 0.8,
        "disadvantage": 0.8,
        "between": 0.6,
    }

    def __init__(self):
        """Initialize query classifier."""
        self.compiled_patterns = self._compile_patterns()

    @staticmethod
    def _compile_patterns() -> Dict[str, re.Pattern]:
        """Compile regex patterns for efficiency."""
        return {
            "url": re.compile(r"https?://", re.IGNORECASE),
            "entity": re.compile(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b"),
            "number": re.compile(r"\b\d+(?:\.\d+)?\b"),
            "quote": re.compile(r'["\'].*?["\']'),
        }

    def classify(self, query: str) -> Tuple[QueryType, float, str]:
        """
        Classify query into type using multi-classifier approach.

        Args:
            query: Input query string

        Returns:
            Tuple of (QueryType, confidence_score, reasoning)
        """
        query_lower = query.lower()
        query_words = set(query_lower.split())

        # Calculate scores for each type
        fact_score = self._score_fact_search(query_lower, query_words)
        summary_score = self._score_summary(query_lower, query_words)
        comparison_score = self._score_comparison(query_lower, query_words)

        # Determine type and confidence
        scores = {
            QueryType.FACT_SEARCH: fact_score,
            QueryType.SUMMARY: summary_score,
            QueryType.COMPARISON: comparison_score,
        }

        query_type = max(scores, key=scores.get)
        max_score = scores[query_type]
        confidence = min(1.0, max(0.0, max_score))

        # Generate reasoning
        reasoning = self._generate_reasoning(
            query_type, scores, query_lower, query_words
        )

        return query_type, confidence, reasoning

    def _score_fact_search(self, query_lower: str, query_words: set) -> float:
        """Score likelihood of fact search query."""
        score = 0.0

        # Check for question words
        for word, weight in self.FACT_QUESTION_WORDS.items():
            if word in query_words or query_lower.startswith(word):
                score += weight * 0.3

        # Check for specific entities (capitalized words)
        entity_matches = self.compiled_patterns["entity"].findall(query_lower.replace(query_lower, query_lower.upper() if query_lower.isupper() else query_lower))
        if entity_matches:
            score += min(1.0, len(entity_matches) * 0.15)

        # Check for numbers (dates, quantities)
        if self.compiled_patterns["number"].search(query_lower):
            score += 0.2

        # Check question mark (indicates fact-seeking)
        if query_lower.endswith("?"):
            score += 0.3

        # Penalize summary keywords
        for keyword in self.SUMMARY_KEYWORDS:
            if keyword in query_lower:
                score -= 0.2

        return max(0.0, score)

    def _score_summary(self, query_lower: str, query_words: set) -> float:
        """Score likelihood of summary query."""
        score = 0.0

        # Check for summary keywords
        for keyword, weight in self.SUMMARY_KEYWORDS.items():
            if keyword in query_lower or keyword in query_words:
                score += weight * 0.4

        # Long queries often need summaries
        query_length = len(query_words)
        if query_length > 10:
            score += 0.2
        elif query_length > 5:
            score += 0.1

        # Check for context request
        if any(phrase in query_lower for phrase in ["about", "regarding", "concerning"]):
            score += 0.15

        # Penalize comparison keywords
        for keyword in self.COMPARISON_KEYWORDS:
            if keyword in query_lower:
                score -= 0.15

        return max(0.0, min(1.0, score))

    def _score_comparison(self, query_lower: str, query_words: set) -> float:
        """Score likelihood of comparison query."""
        score = 0.0

        # Check for comparison keywords
        for keyword, weight in self.COMPARISON_KEYWORDS.items():
            if keyword in query_lower or keyword in query_words:
                score += weight * 0.5

        # Multiple entities suggest comparison
        entity_count = len(query_words)
        if entity_count >= 4:
            score += 0.15

        return max(0.0, min(1.0, score))

    def _generate_reasoning(
        self,
        query_type: QueryType,
        scores: Dict[QueryType, float],
        query_lower: str,
        query_words: set,
    ) -> str:
        """Generate human-readable reasoning for classification."""
        reasons = []

        if query_type == QueryType.FACT_SEARCH:
            if any(word in query_words for word in self.FACT_QUESTION_WORDS):
                reasons.append("Contains question words")
            if query_lower.endswith("?"):
                reasons.append("Ends with question mark")
            if self.compiled_patterns["number"].search(query_lower):
                reasons.append("Contains numbers/entities")

        elif query_type == QueryType.SUMMARY:
            for keyword in self.SUMMARY_KEYWORDS:
                if keyword in query_lower:
                    reasons.append(f'Contains "{keyword}"')
                    break
            if len(query_words) > 10:
                reasons.append("Long query suggests need for overview")

        elif query_type == QueryType.COMPARISON:
            for keyword in self.COMPARISON_KEYWORDS:
                if keyword in query_lower:
                    reasons.append(f'Contains "{keyword}"')
                    break

        return "; ".join(reasons) if reasons else "Default classification"


class QueryRouter:
    """
    Query router that classifies queries and recommends retrieval strategies.

    Strategy Selection:
    - FACT_SEARCH → BM25_HEAVY (70% BM25, 30% vector)
      Rationale: Fact searches need exact keyword matches
    - SUMMARY → VECTOR_HEAVY (30% BM25, 70% vector)
      Rationale: Summaries need semantic understanding
    - COMPARISON → BALANCED (50% BM25, 50% vector)
      Rationale: Comparisons need both exact matches and semantics
    """

    def __init__(self):
        """Initialize query router."""
        self.classifier = QueryClassifier()
        logger.info("Query router initialized")

    async def route(self, query: str) -> RoutingDecision:
        """
        Route query to optimal retrieval strategy.

        Args:
            query: Input query string

        Returns:
            RoutingDecision with type, strategy, and weights
        """
        # Classify query
        query_type, confidence, reasoning = self.classifier.classify(query)

        # Select strategy based on type
        if query_type == QueryType.FACT_SEARCH:
            strategy = RetrievalStrategy.BM25_HEAVY
            bm25_weight, vector_weight = 0.7, 0.3

        elif query_type == QueryType.SUMMARY:
            strategy = RetrievalStrategy.VECTOR_HEAVY
            bm25_weight, vector_weight = 0.3, 0.7

        else:  # COMPARISON
            strategy = RetrievalStrategy.BALANCED
            bm25_weight, vector_weight = 0.5, 0.5

        # Normalize weights
        total = bm25_weight + vector_weight
        bm25_weight /= total
        vector_weight /= total

        decision = RoutingDecision(
            query=query,
            query_type=query_type,
            strategy=strategy,
            confidence=confidence,
            bm25_weight=bm25_weight,
            vector_weight=vector_weight,
            reasoning=reasoning,
        )

        logger.info(
            f"Query routed: {query_type.value} "
            f"(confidence: {confidence:.2f}) → {strategy.value}"
        )

        return decision

    def get_strategy_explanation(self) -> Dict[str, Dict[str, str]]:
        """
        Get explanation of query types and strategies.

        Returns:
            Dictionary mapping types to descriptions and strategies
        """
        return {
            QueryType.FACT_SEARCH.value: {
                "description": "Questions seeking specific facts, entities, or named information",
                "examples": [
                    "Who won the Nobel Prize in Physics in 2020?",
                    "What is the capital of France?",
                    "When was Python created?",
                    "Where is Mount Everest located?",
                ],
                "strategy": RetrievalStrategy.BM25_HEAVY.value,
                "weights": {"bm25": 0.7, "vector": 0.3},
                "reasoning": "Fact searches need exact keyword matches for precision",
            },
            QueryType.SUMMARY.value: {
                "description": "Queries asking for explanations, overviews, or background information",
                "examples": [
                    "Summarize the French Revolution",
                    "Explain how machine learning works",
                    "What is quantum computing? Give an overview.",
                    "Tell me about climate change",
                ],
                "strategy": RetrievalStrategy.VECTOR_HEAVY.value,
                "weights": {"bm25": 0.3, "vector": 0.7},
                "reasoning": "Summaries need semantic understanding of concepts",
            },
            QueryType.COMPARISON.value: {
                "description": "Queries comparing entities, concepts, or approaches",
                "examples": [
                    "Compare Python and Java",
                    "What is the difference between SQL and NoSQL?",
                    "Which is better: React or Vue?",
                    "Difference between supervised and unsupervised learning",
                ],
                "strategy": RetrievalStrategy.BALANCED.value,
                "weights": {"bm25": 0.5, "vector": 0.5},
                "reasoning": "Comparisons need both exact matches and semantic similarity",
            },
        }
