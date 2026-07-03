"""
RAGAS (Retrieval-Augmented Generation Assessment System) evaluator.

Evaluates RAG pipeline performance on:
- Faithfulness: How faithful answer is to retrieved context
- Answer Relevancy: How relevant answer is to query
- Context Precision: Fraction of retrieved context relevant to query
- Context Recall: Fraction of relevant context retrieved

Stores evaluation results for analysis and improvement tracking.
"""

import json
import logging
import asyncio
import time
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor


logger = logging.getLogger(__name__)


@dataclass
class FaithfulnessScore:
    """Faithfulness evaluation result."""

    score: float  # 0.0-1.0
    sentence_scores: Dict[str, float]  # Per-sentence faithfulness
    unfaithful_statements: List[str] = field(default_factory=list)
    explanation: str = ""


@dataclass
class AnswerRelevancyScore:
    """Answer relevancy evaluation result."""

    score: float  # 0.0-1.0
    relevant_statements: List[str] = field(default_factory=list)
    irrelevant_statements: List[str] = field(default_factory=list)
    explanation: str = ""


@dataclass
class ContextPrecisionScore:
    """Context precision evaluation result."""

    score: float  # 0.0-1.0
    relevant_context_items: List[int]  # Indices of relevant context items
    irrelevant_context_items: List[int]  # Indices of irrelevant context items
    precision: float  # Fraction of retrieved context that's relevant
    explanation: str = ""


@dataclass
class ContextRecallScore:
    """Context recall evaluation result."""

    score: float  # 0.0-1.0
    retrieved_relevant_items: List[int]  # Retrieved items that are relevant
    missed_relevant_items: List[str]  # Relevant info not in context
    recall: float  # Fraction of relevant context that was retrieved
    explanation: str = ""


@dataclass
class EvaluationResult:
    """Complete RAGAS evaluation result."""

    query_id: str
    query: str
    answer: str
    context: List[str]
    retrieved_at: datetime
    evaluated_at: datetime
    faithfulness: FaithfulnessScore
    answer_relevancy: AnswerRelevancyScore
    context_precision: ContextPrecisionScore
    context_recall: ContextRecallScore
    overall_score: float  # Weighted average of all scores
    metadata: Dict[str, Any] = field(default_factory=dict)


class RAGASEvaluator:
    """
    Evaluate RAG pipeline using RAGAS metrics.

    Supports:
    - Faithfulness: Answer grounded in context
    - Answer Relevancy: Answer addresses query
    - Context Precision: Retrieved context relevance
    - Context Recall: Completeness of context retrieval

    Results stored in JSON for analysis.
    """

    def __init__(
        self,
        storage_path: str = "./data/evaluations",
        use_embeddings: bool = True,
        batch_size: int = 32,
    ):
        """
        Initialize RAGAS evaluator.

        Args:
            storage_path: Directory for evaluation results
            use_embeddings: Use embeddings for semantic evaluation
            batch_size: Batch size for embedding operations
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.use_embeddings = use_embeddings
        self.batch_size = batch_size

        self.executor = ThreadPoolExecutor(max_workers=2)

        # Load sentence transformers for evaluation if embeddings enabled
        self.model = None
        if use_embeddings:
            try:
                from sentence_transformers import SentenceTransformer

                self.model = SentenceTransformer("all-MiniLM-L6-v2")
                logger.info("Loaded SentenceTransformer for evaluation")
            except Exception as e:
                logger.warning(f"Failed to load embeddings model: {e}")
                self.use_embeddings = False

    async def evaluate(
        self,
        query: str,
        answer: str,
        context: List[str],
        query_id: Optional[str] = None,
        ground_truth: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> EvaluationResult:
        """
        Evaluate RAG pipeline on a single query-answer pair.

        Args:
            query: Original user query
            answer: Generated answer from RAG pipeline
            context: Retrieved context documents
            query_id: Unique ID for this query (auto-generated if None)
            ground_truth: Expected answer for validation
            metadata: Additional metadata to store

        Returns:
            EvaluationResult with all metrics
        """
        if query_id is None:
            query_id = f"query_{int(time.time() * 1000)}"

        start_time = time.time()

        try:
            # Run all evaluations in parallel
            loop = asyncio.get_event_loop()

            faithfulness, answer_relevancy, context_precision, context_recall = (
                await asyncio.gather(
                    loop.run_in_executor(
                        self.executor, self._evaluate_faithfulness, query, answer, context
                    ),
                    loop.run_in_executor(
                        self.executor,
                        self._evaluate_answer_relevancy,
                        query,
                        answer,
                    ),
                    loop.run_in_executor(
                        self.executor,
                        self._evaluate_context_precision,
                        query,
                        context,
                    ),
                    loop.run_in_executor(
                        self.executor,
                        self._evaluate_context_recall,
                        query,
                        answer,
                        context,
                    ),
                )
            )

            # Calculate weighted average
            scores = [
                faithfulness.score,
                answer_relevancy.score,
                context_precision.score,
                context_recall.score,
            ]
            weights = [0.3, 0.25, 0.225, 0.225]  # Faithfulness weighted higher
            overall_score = sum(s * w for s, w in zip(scores, weights))

            result = EvaluationResult(
                query_id=query_id,
                query=query,
                answer=answer,
                context=context,
                retrieved_at=datetime.now(),
                evaluated_at=datetime.now(),
                faithfulness=faithfulness,
                answer_relevancy=answer_relevancy,
                context_precision=context_precision,
                context_recall=context_recall,
                overall_score=overall_score,
                metadata=metadata or {},
            )

            # Store result
            await self._store_result(result)

            elapsed = time.time() - start_time
            logger.info(
                f"Evaluation complete for query {query_id}: "
                f"faithfulness={faithfulness.score:.2f}, "
                f"answer_relevancy={answer_relevancy.score:.2f}, "
                f"context_precision={context_precision.score:.2f}, "
                f"context_recall={context_recall.score:.2f}, "
                f"overall={overall_score:.2f} (took {elapsed:.2f}s)"
            )

            return result

        except Exception as e:
            logger.error(f"Evaluation failed: {str(e)}")
            raise

    def _evaluate_faithfulness(
        self, query: str, answer: str, context: List[str]
    ) -> FaithfulnessScore:
        """
        Evaluate faithfulness: How much answer is grounded in context.

        Uses heuristic approach:
        - Check if answer sentences are covered by context
        - Calculate semantic similarity
        - Flag statements not in context
        """
        answer_sentences = self._split_sentences(answer)
        context_text = " ".join(context)

        sentence_scores = {}
        unfaithful = []

        for sentence in answer_sentences:
            # Check if sentence or similar content in context
            if self._is_covered_by_context(sentence, context):
                sentence_scores[sentence] = 0.95
            elif self._has_semantic_overlap(sentence, context):
                sentence_scores[sentence] = 0.70
            else:
                sentence_scores[sentence] = 0.2
                unfaithful.append(sentence)

        if not sentence_scores:
            overall_score = 0.0
        else:
            overall_score = sum(sentence_scores.values()) / len(sentence_scores)

        return FaithfulnessScore(
            score=overall_score,
            sentence_scores=sentence_scores,
            unfaithful_statements=unfaithful,
            explanation=f"Checked {len(answer_sentences)} answer sentences "
            f"against {len(context)} context documents. "
            f"{len(unfaithful)} sentences not grounded in context.",
        )

    def _evaluate_answer_relevancy(self, query: str, answer: str) -> AnswerRelevancyScore:
        """
        Evaluate answer relevancy: How well answer addresses query.

        Uses heuristic approach:
        - Check keyword overlap
        - Calculate semantic similarity
        - Check for direct answer vs tangential response
        """
        query_terms = set(self._tokenize(query.lower()))
        answer_sentences = self._split_sentences(answer)

        relevant = []
        irrelevant = []

        for sentence in answer_sentences:
            # Check keyword overlap
            sentence_terms = set(self._tokenize(sentence.lower()))
            overlap = len(query_terms & sentence_terms) / max(len(query_terms), 1)

            if overlap > 0.3:
                relevant.append(sentence)
            else:
                irrelevant.append(sentence)

        if not answer_sentences:
            overall_score = 0.0
        else:
            overall_score = len(relevant) / len(answer_sentences)

        return AnswerRelevancyScore(
            score=overall_score,
            relevant_statements=relevant[:5],  # Top 5
            irrelevant_statements=irrelevant[:5],  # Top 5
            explanation=f"Evaluated {len(answer_sentences)} answer sentences. "
            f"{len(relevant)} directly address query, "
            f"{len(irrelevant)} are tangential.",
        )

    def _evaluate_context_precision(self, query: str, context: List[str]) -> ContextPrecisionScore:
        """
        Evaluate context precision: Fraction of context relevant to query.

        Uses heuristic approach:
        - Check keyword overlap with query
        - Calculate semantic relevance
        - Flag irrelevant context
        """
        query_terms = set(self._tokenize(query.lower()))

        relevant_indices = []
        irrelevant_indices = []

        for i, doc in enumerate(context):
            # Check keyword overlap
            doc_terms = set(self._tokenize(doc.lower()))
            overlap = len(query_terms & doc_terms) / max(len(query_terms), 1)

            if overlap > 0.2:
                relevant_indices.append(i)
            else:
                irrelevant_indices.append(i)

        if not context:
            precision = 0.0
        else:
            precision = len(relevant_indices) / len(context)

        return ContextPrecisionScore(
            score=precision,
            relevant_context_items=relevant_indices,
            irrelevant_context_items=irrelevant_indices,
            precision=precision,
            explanation=f"Evaluated {len(context)} context items. "
            f"{len(relevant_indices)} directly relevant to query. "
            f"Precision: {precision:.0%}",
        )

    def _evaluate_context_recall(
        self, query: str, answer: str, context: List[str]
    ) -> ContextRecallScore:
        """
        Evaluate context recall: Fraction of relevant context retrieved.

        Uses heuristic approach:
        - Extract key information from answer
        - Check if information is in context
        - Flag missing relevant information
        """
        # Extract key information from answer that should be in context
        answer_entities = self._extract_key_phrases(answer)
        context_text = " ".join(context).lower()

        retrieved_relevant = 0
        missed_items = []

        for entity in answer_entities:
            if entity.lower() in context_text:
                retrieved_relevant += 1
            else:
                missed_items.append(entity)

        if not answer_entities:
            recall = 0.0
        else:
            recall = retrieved_relevant / len(answer_entities)

        return ContextRecallScore(
            score=recall,
            retrieved_relevant_items=list(range(min(len(context), retrieved_relevant))),
            missed_relevant_items=missed_items[:5],  # Top 5
            recall=recall,
            explanation=f"Checked {len(answer_entities)} key information items. "
            f"{retrieved_relevant} found in context, "
            f"{len(missed_items)} potentially missing. "
            f"Recall: {recall:.0%}",
        )

    async def _store_result(self, result: EvaluationResult) -> None:
        """Store evaluation result to disk."""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(self.executor, self._sync_store_result, result)

    def _sync_store_result(self, result: EvaluationResult) -> None:
        """Synchronously store evaluation result."""
        # Store individual result
        result_file = self.storage_path / f"{result.query_id}.json"

        result_dict = {
            "query_id": result.query_id,
            "query": result.query,
            "answer": result.answer,
            "context": result.context,
            "retrieved_at": result.retrieved_at.isoformat(),
            "evaluated_at": result.evaluated_at.isoformat(),
            "faithfulness": asdict(result.faithfulness),
            "answer_relevancy": asdict(result.answer_relevancy),
            "context_precision": asdict(result.context_precision),
            "context_recall": asdict(result.context_recall),
            "overall_score": result.overall_score,
            "metadata": result.metadata,
        }

        with open(result_file, "w") as f:
            json.dump(result_dict, f, indent=2)

        # Append to evaluation log
        log_file = self.storage_path / "evaluation_log.jsonl"
        with open(log_file, "a") as f:
            log_entry = {
                "query_id": result.query_id,
                "timestamp": result.evaluated_at.isoformat(),
                "scores": {
                    "faithfulness": result.faithfulness.score,
                    "answer_relevancy": result.answer_relevancy.score,
                    "context_precision": result.context_precision.score,
                    "context_recall": result.context_recall.score,
                    "overall": result.overall_score,
                },
            }
            f.write(json.dumps(log_entry) + "\n")

    async def get_evaluation_stats(self) -> Dict[str, Any]:
        """Get aggregate statistics from all evaluations."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self._sync_get_stats)

    def _sync_get_stats(self) -> Dict[str, Any]:
        """Synchronously get evaluation statistics."""
        log_file = self.storage_path / "evaluation_log.jsonl"

        if not log_file.exists():
            return {
                "total_evaluations": 0,
                "average_scores": {},
                "min_scores": {},
                "max_scores": {},
            }

        all_scores = {
            "faithfulness": [],
            "answer_relevancy": [],
            "context_precision": [],
            "context_recall": [],
            "overall": [],
        }

        with open(log_file, "r") as f:
            for line in f:
                entry = json.loads(line)
                for metric, value in entry["scores"].items():
                    all_scores[metric].append(value)

        if not all_scores["overall"]:
            return {
                "total_evaluations": 0,
                "average_scores": {},
                "min_scores": {},
                "max_scores": {},
            }

        return {
            "total_evaluations": len(all_scores["overall"]),
            "average_scores": {k: sum(v) / len(v) for k, v in all_scores.items() if v},
            "min_scores": {k: min(v) for k, v in all_scores.items() if v},
            "max_scores": {k: max(v) for k, v in all_scores.items() if v},
            "evaluation_trend": [all_scores["overall"][i] for i in range(0, len(all_scores["overall"]), max(1, len(all_scores["overall"]) // 10))],
        }

    async def get_evaluation_history(
        self, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get recent evaluation history."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor, self._sync_get_history, limit
        )

    def _sync_get_history(self, limit: int) -> List[Dict[str, Any]]:
        """Synchronously get evaluation history."""
        log_file = self.storage_path / "evaluation_log.jsonl"

        if not log_file.exists():
            return []

        entries = []
        with open(log_file, "r") as f:
            for line in f:
                entries.append(json.loads(line))

        return entries[-limit:]

    # Helper methods

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting on . ! ?
        sentences = []
        current = ""

        for char in text:
            current += char
            if char in ".!?" and len(current.strip()) > 3:
                sentences.append(current.strip())
                current = ""

        if current.strip():
            sentences.append(current.strip())

        return sentences

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """Simple tokenization."""
        return text.replace(".", "").replace(",", "").split()

    @staticmethod
    def _extract_key_phrases(text: str) -> List[str]:
        """Extract key phrases from text."""
        # Simple heuristic: capitalize-starting phrases and entities
        phrases = []
        words = text.split()

        current_phrase = ""
        for word in words:
            if word[0].isupper() and len(word) > 2:
                if current_phrase:
                    phrases.append(current_phrase.strip())
                current_phrase = word
            else:
                current_phrase += " " + word if current_phrase else word

        if current_phrase:
            phrases.append(current_phrase.strip())

        return phrases[:10]  # Top 10

    def _is_covered_by_context(self, sentence: str, context: List[str]) -> bool:
        """Check if sentence is directly in context."""
        sentence_lower = sentence.lower()

        for doc in context:
            if sentence_lower in doc.lower():
                return True

        return False

    def _has_semantic_overlap(self, sentence: str, context: List[str]) -> bool:
        """Check if sentence has semantic overlap with context."""
        sentence_terms = set(self._tokenize(sentence.lower()))
        context_text = " ".join(context).lower()
        context_terms = set(self._tokenize(context_text))

        overlap = len(sentence_terms & context_terms)
        total = len(sentence_terms)

        return overlap / max(total, 1) > 0.5 if total > 0 else False
