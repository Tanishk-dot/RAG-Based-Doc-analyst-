"""
Dashboard utilities for data processing and formatting.
"""

import json
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime


class DashboardMetricsCalculator:
    """Calculate derived metrics for dashboard display."""

    @staticmethod
    def calculate_score_trend(scores: List[float], window_size: int = 5) -> List[float]:
        """
        Calculate moving average trend of scores.

        Args:
            scores: List of scores over time
            window_size: Moving average window size

        Returns:
            List of trend values
        """
        if len(scores) < window_size:
            return scores

        trend = []
        for i in range(len(scores) - window_size + 1):
            window = scores[i : i + window_size]
            trend.append(np.mean(window))

        return trend

    @staticmethod
    def get_score_health(score: float) -> Dict[str, Any]:
        """
        Determine health status and recommendation for a score.

        Args:
            score: Score between 0.0 and 1.0

        Returns:
            Dict with status, color, and recommendation
        """
        if score >= 0.85:
            return {
                "status": "Excellent",
                "color": "#09ab3b",
                "emoji": "✓",
                "recommendation": "No action needed",
            }
        elif score >= 0.75:
            return {
                "status": "Good",
                "color": "#3fa796",
                "emoji": "→",
                "recommendation": "Monitor for improvements",
            }
        elif score >= 0.60:
            return {
                "status": "Fair",
                "color": "#ff8c00",
                "emoji": "⚠️",
                "recommendation": "Address weak points",
            }
        else:
            return {
                "status": "Poor",
                "color": "#ff0000",
                "emoji": "✗",
                "recommendation": "Immediate action required",
            }

    @staticmethod
    def calculate_improvement_rate(
        scores: List[float], period: int = 10
    ) -> Tuple[float, str]:
        """
        Calculate improvement rate (percentage change over period).

        Args:
            scores: List of scores over time
            period: Number of recent scores to compare

        Returns:
            Tuple of (improvement_rate, direction)
        """
        if len(scores) < period:
            return 0.0, "insufficient_data"

        recent = np.mean(scores[-period:])
        previous = np.mean(scores[:-period]) if len(scores) > period else scores[0]

        if previous == 0:
            change_rate = 0.0
        else:
            change_rate = (recent - previous) / previous

        if change_rate > 0.05:
            direction = "improving"
        elif change_rate < -0.05:
            direction = "degrading"
        else:
            direction = "stable"

        return change_rate, direction

    @staticmethod
    def get_metric_percentiles(
        values: List[float], percentiles: List[int] = [25, 50, 75, 95]
    ) -> Dict[int, float]:
        """
        Calculate percentiles for a list of values.

        Args:
            values: List of numeric values
            percentiles: List of percentile values to calculate

        Returns:
            Dict mapping percentile to value
        """
        if not values:
            return {}

        result = {}
        for p in percentiles:
            result[p] = np.percentile(values, p)

        return result


class DashboardDataFormatter:
    """Format data for dashboard display."""

    @staticmethod
    def format_score(score: float, decimals: int = 2) -> str:
        """Format score as percentage."""
        return f"{score:.{decimals}%}"

    @staticmethod
    def format_latency(ms: float) -> str:
        """Format latency in milliseconds."""
        if ms < 1:
            return f"{ms*1000:.0f}µs"
        elif ms < 1000:
            return f"{ms:.0f}ms"
        else:
            return f"{ms/1000:.2f}s"

    @staticmethod
    def format_metric(value: Any, unit: str = "") -> str:
        """Format generic metric."""
        if isinstance(value, float):
            return f"{value:.2f} {unit}".strip()
        return f"{value} {unit}".strip()

    @staticmethod
    def format_comparison(current: float, previous: float) -> str:
        """Format comparison between two values."""
        diff = current - previous
        pct_change = (diff / previous * 100) if previous != 0 else 0

        if diff > 0:
            return f"↑ +{pct_change:.1f}%"
        elif diff < 0:
            return f"↓ {pct_change:.1f}%"
        else:
            return "→ 0%"

    @staticmethod
    def create_summary_table(evaluations: List[Dict[str, Any]], limit: int = 10) -> pd.DataFrame:
        """
        Create summary table from evaluations.

        Args:
            evaluations: List of evaluation results
            limit: Maximum rows to return

        Returns:
            DataFrame with evaluation summaries
        """
        rows = []

        for eval_data in evaluations[:limit]:
            rows.append(
                {
                    "Query ID": eval_data.get("query_id", "N/A")[:15],
                    "Query": eval_data.get("query", "")[:40],
                    "Faith": f"{eval_data.get('faithfulness', {}).get('score', 0):.0%}",
                    "Relev": f"{eval_data.get('answer_relevancy', {}).get('score', 0):.0%}",
                    "Prec": f"{eval_data.get('context_precision', {}).get('score', 0):.0%}",
                    "Recall": f"{eval_data.get('context_recall', {}).get('score', 0):.0%}",
                    "Score": f"{eval_data.get('overall_score', 0):.0%}",
                    "Time": eval_data.get("evaluated_at", "N/A")[:10],
                }
            )

        return pd.DataFrame(rows)


class DashboardAlerts:
    """Generate alerts and recommendations."""

    @staticmethod
    def check_degradation(scores: List[float], threshold: float = 0.05) -> Optional[str]:
        """
        Check if performance is degrading.

        Args:
            scores: List of scores over time
            threshold: Degradation threshold (0.05 = 5%)

        Returns:
            Alert message if degradation detected
        """
        if len(scores) < 2:
            return None

        recent = scores[-1]
        average = np.mean(scores)

        degradation = average - recent
        pct_degradation = degradation / average if average > 0 else 0

        if pct_degradation > threshold:
            return f"⚠️ Performance degrading: {pct_degradation:.1%} below average"

        return None

    @staticmethod
    def get_metric_recommendations(
        metric_name: str, score: float
    ) -> List[str]:
        """
        Get recommendations for improving a metric.

        Args:
            metric_name: Name of metric (faithfulness, answer_relevancy, etc.)
            score: Current score

        Returns:
            List of recommendations
        """
        recommendations = {
            "faithfulness": [
                "Use context verification before generation",
                "Implement confidence thresholds",
                "Fine-tune LLM prompts for grounding",
                "Add explicit grounding in system prompt",
                "Use retrieval-augmented post-processing",
            ],
            "answer_relevancy": [
                "Improve prompt engineering",
                "Add query refinement/expansion",
                "Use query-specific generation instructions",
                "Filter irrelevant retrieved content",
                "Implement multi-turn clarification",
            ],
            "context_precision": [
                "Improve semantic search scoring",
                "Implement re-ranking (CrossEncoder, Cohere)",
                "Use hybrid retrieval (semantic + keyword)",
                "Better query normalization",
                "Optimize embedding model",
            ],
            "context_recall": [
                "Increase top_k in retrieval",
                "Implement query expansion",
                "Use ensemble retrieval methods",
                "Improve similarity metrics",
                "Consider iterative retrieval",
            ],
        }

        if score < 0.70:
            return recommendations.get(metric_name, ["Review metric computation"])[:3]

        return []

    @staticmethod
    def check_anomalies(values: List[float], z_score_threshold: float = 2.5) -> List[int]:
        """
        Detect anomalies using z-score method.

        Args:
            values: List of values
            z_score_threshold: Z-score threshold for anomaly

        Returns:
            List of indices of anomalous values
        """
        if len(values) < 2:
            return []

        mean = np.mean(values)
        std = np.std(values)

        if std == 0:
            return []

        z_scores = np.abs((np.array(values) - mean) / std)
        anomalies = np.where(z_scores > z_score_threshold)[0]

        return anomalies.tolist()


class DashboardReportGenerator:
    """Generate reports from evaluation data."""

    @staticmethod
    def generate_daily_report(
        evaluations: List[Dict[str, Any]], metrics_calculator: DashboardMetricsCalculator
    ) -> Dict[str, Any]:
        """
        Generate daily report summary.

        Args:
            evaluations: List of evaluations
            metrics_calculator: Calculator instance

        Returns:
            Report dictionary
        """
        if not evaluations:
            return {"error": "No evaluations found"}

        # Extract scores
        scores = {
            "faithfulness": [],
            "answer_relevancy": [],
            "context_precision": [],
            "context_recall": [],
            "overall": [],
        }

        for eval_data in evaluations:
            scores["faithfulness"].append(eval_data.get("faithfulness", {}).get("score", 0))
            scores["answer_relevancy"].append(
                eval_data.get("answer_relevancy", {}).get("score", 0)
            )
            scores["context_precision"].append(
                eval_data.get("context_precision", {}).get("score", 0)
            )
            scores["context_recall"].append(eval_data.get("context_recall", {}).get("score", 0))
            scores["overall"].append(eval_data.get("overall_score", 0))

        # Calculate statistics
        report = {
            "timestamp": datetime.now().isoformat(),
            "total_evaluations": len(evaluations),
            "metrics": {},
        }

        for metric, values in scores.items():
            if values:
                report["metrics"][metric] = {
                    "mean": np.mean(values),
                    "median": np.median(values),
                    "min": np.min(values),
                    "max": np.max(values),
                    "std": np.std(values),
                }

        return report

    @staticmethod
    def generate_comparison_report(
        current_evaluations: List[Dict[str, Any]],
        previous_evaluations: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Generate comparison report between two periods.

        Args:
            current_evaluations: Current period evaluations
            previous_evaluations: Previous period evaluations

        Returns:
            Comparison report
        """
        def extract_scores(evals):
            scores = []
            for eval_data in evals:
                scores.append(eval_data.get("overall_score", 0))
            return scores

        current_scores = extract_scores(current_evaluations)
        previous_scores = extract_scores(previous_evaluations)

        current_mean = np.mean(current_scores) if current_scores else 0
        previous_mean = np.mean(previous_scores) if previous_scores else 0

        improvement = current_mean - previous_mean
        pct_improvement = (improvement / previous_mean * 100) if previous_mean > 0 else 0

        return {
            "current_period": {
                "mean": current_mean,
                "count": len(current_evaluations),
            },
            "previous_period": {
                "mean": previous_mean,
                "count": len(previous_evaluations),
            },
            "improvement": improvement,
            "improvement_percent": pct_improvement,
            "direction": "improving" if improvement > 0 else "degrading",
        }
