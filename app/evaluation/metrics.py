"""Evaluation layer - Quality assessment and metrics"""

from typing import List, Dict, Any
from abc import ABC, abstractmethod


class BaseEvaluator(ABC):
    """Abstract base class for evaluators"""

    @abstractmethod
    async def evaluate(self, *args, **kwargs) -> Dict[str, float]:
        """Evaluate and return metrics"""
        pass


class RetrievalEvaluator(BaseEvaluator):
    """Evaluate retrieval quality"""

    async def evaluate(self, ground_truth: List[str], retrieved: List[str]) -> Dict[str, float]:
        """Calculate precision, recall, F1 score"""
        pass

    async def calculate_ndcg(self, ground_truth: List[str], retrieved: List[str]) -> float:
        """Calculate Normalized Discounted Cumulative Gain"""
        pass


class AnswerEvaluator(BaseEvaluator):
    """Evaluate answer quality"""

    async def evaluate(self, question: str, answer: str, reference: str) -> Dict[str, float]:
        """Evaluate answer relevance and correctness"""
        pass

    async def calculate_bleu_score(self, candidate: str, reference: str) -> float:
        """Calculate BLEU score"""
        pass


class PerformanceEvaluator:
    """Evaluate system performance metrics"""

    async def calculate_latency(self, start_time: float, end_time: float) -> float:
        """Calculate query latency"""
        pass

    async def calculate_throughput(self) -> float:
        """Calculate system throughput"""
        pass

    async def generate_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        pass
