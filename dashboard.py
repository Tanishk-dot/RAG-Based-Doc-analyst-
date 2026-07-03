"""
Streamlit evaluation dashboard for RAG pipeline monitoring.

Displays:
- RAGAS metrics (faithfulness, answer relevancy, context precision, recall)
- Retrieval latency
- Retrieved chunk count
- Confidence scores
- Citation counts
- Trends and statistics
"""

import streamlit as st
import json
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pathlib import Path
from datetime import datetime, timedelta
import numpy as np
from typing import Dict, List, Any, Optional


# Page configuration
st.set_page_config(
    page_title="RAG Evaluation Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown(
    """
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .metric-title {
        font-size: 14px;
        color: #808080;
        font-weight: 600;
        margin-bottom: 10px;
    }
    .metric-value {
        font-size: 32px;
        font-weight: bold;
        color: #0068c9;
    }
    .metric-status-good { color: #09ab3b; }
    .metric-status-warning { color: #ff8c00; }
    .metric-status-critical { color: #ff0000; }
    </style>
    """,
    unsafe_allow_html=True,
)


class DashboardDataLoader:
    """Load and process evaluation data."""

    def __init__(self, storage_path: str = "./data/evaluations"):
        self.storage_path = Path(storage_path)

    def load_all_evaluations(self) -> List[Dict[str, Any]]:
        """Load all evaluation results."""
        evaluations = []

        if not self.storage_path.exists():
            return evaluations

        for json_file in sorted(self.storage_path.glob("*.json"), reverse=True):
            try:
                with open(json_file, "r") as f:
                    eval_data = json.load(f)
                    evaluations.append(eval_data)
            except Exception as e:
                st.warning(f"Error loading {json_file.name}: {e}")

        return evaluations

    def load_evaluation_log(self) -> List[Dict[str, Any]]:
        """Load evaluation log (JSONL format)."""
        log_file = self.storage_path / "evaluation_log.jsonl"
        entries = []

        if log_file.exists():
            try:
                with open(log_file, "r") as f:
                    for line in f:
                        if line.strip():
                            entries.append(json.loads(line))
            except Exception as e:
                st.warning(f"Error loading log: {e}")

        return entries

    def get_statistics(self, evaluations: List[Dict]) -> Dict[str, Any]:
        """Calculate statistics from evaluations."""
        if not evaluations:
            return {}

        scores = {
            "faithfulness": [],
            "answer_relevancy": [],
            "context_precision": [],
            "context_recall": [],
            "overall": [],
        }

        for eval_data in evaluations:
            try:
                scores["faithfulness"].append(eval_data.get("faithfulness", {}).get("score", 0))
                scores["answer_relevancy"].append(
                    eval_data.get("answer_relevancy", {}).get("score", 0)
                )
                scores["context_precision"].append(
                    eval_data.get("context_precision", {}).get("score", 0)
                )
                scores["context_recall"].append(eval_data.get("context_recall", {}).get("score", 0))
                scores["overall"].append(eval_data.get("overall_score", 0))
            except Exception as e:
                st.warning(f"Error processing evaluation: {e}")

        stats = {}
        for metric, values in scores.items():
            if values:
                stats[metric] = {
                    "mean": np.mean(values),
                    "min": np.min(values),
                    "max": np.max(values),
                    "std": np.std(values),
                }

        return stats

    def get_metadata_stats(self, evaluations: List[Dict]) -> Dict[str, Any]:
        """Extract metadata statistics (latency, chunks, confidence, citations)."""
        stats = {
            "latencies": [],
            "chunk_counts": [],
            "confidence_scores": [],
            "citation_counts": [],
        }

        for eval_data in evaluations:
            metadata = eval_data.get("metadata", {})

            if "retrieval_latency_ms" in metadata:
                stats["latencies"].append(metadata["retrieval_latency_ms"])

            if "retrieved_chunks" in metadata:
                stats["chunk_counts"].append(metadata["retrieved_chunks"])

            if "confidence_score" in metadata:
                stats["confidence_scores"].append(metadata["confidence_score"])

            if "citation_count" in metadata:
                stats["citation_counts"].append(metadata["citation_count"])

        return stats


def render_metric_card(title: str, value: Any, unit: str = "", status: str = "neutral"):
    """Render a metric card."""
    status_class = {
        "good": "metric-status-good",
        "warning": "metric-status-warning",
        "critical": "metric-status-critical",
        "neutral": "",
    }.get(status, "")

    status_emoji = {"good": "✓", "warning": "⚠️", "critical": "✗", "neutral": ""}.get(
        status, ""
    )

    col = st.container()
    with col:
        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-title">{title}</div>
                <div class="metric-value {status_class}">
                    {value} {unit} {status_emoji}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_metrics_row(columns: int, metrics: List[tuple]):
    """Render multiple metrics in a row."""
    cols = st.columns(columns)

    for col, (title, value, unit, status) in zip(cols, metrics):
        with col:
            render_metric_card(title, value, unit, status)


def determine_score_status(score: float) -> str:
    """Determine status color based on score."""
    if score >= 0.85:
        return "good"
    elif score >= 0.70:
        return "warning"
    else:
        return "critical"


def main():
    """Main dashboard application."""
    st.title("📊 RAG Pipeline Evaluation Dashboard")
    st.markdown("Real-time monitoring of RAG pipeline quality metrics")

    # Initialize data loader
    loader = DashboardDataLoader()

    # Sidebar filters
    st.sidebar.header("⚙️ Dashboard Controls")

    # Refresh button
    if st.sidebar.button("🔄 Refresh Data"):
        st.rerun()

    # Load data
    evaluations = loader.load_all_evaluations()
    log_entries = loader.load_evaluation_log()

    if not evaluations:
        st.warning(
            "No evaluation data found. Run evaluations using the API endpoint "
            "`POST /evaluation/evaluate` to populate the dashboard."
        )
        st.info(
            "Example:\n"
            "```python\n"
            "POST /api/v1/evaluation/evaluate\n"
            "{\n"
            '  "query": "What is AI?",\n'
            '  "answer": "AI is artificial intelligence...",\n'
            '  "context": ["Document 1", "Document 2"]\n'
            "}\n"
            "```"
        )
        return

    # Get statistics
    ragas_stats = loader.get_statistics(evaluations)
    metadata_stats = loader.get_metadata_stats(evaluations)

    # Main metrics row
    st.header("📈 Key Metrics")

    # RAGAS Metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        faith_score = ragas_stats.get("faithfulness", {}).get("mean", 0)
        faith_status = determine_score_status(faith_score)
        st.metric("Faithfulness", f"{faith_score:.2%}", help="Answer grounding in context")

    with col2:
        relev_score = ragas_stats.get("answer_relevancy", {}).get("mean", 0)
        relev_status = determine_score_status(relev_score)
        st.metric("Answer Relevancy", f"{relev_score:.2%}", help="Answer relevance to query")

    with col3:
        prec_score = ragas_stats.get("context_precision", {}).get("mean", 0)
        prec_status = determine_score_status(prec_score)
        st.metric("Context Precision", f"{prec_score:.2%}", help="Retrieved context relevance")

    with col4:
        recall_score = ragas_stats.get("context_recall", {}).get("mean", 0)
        recall_status = determine_score_status(recall_score)
        st.metric("Context Recall", f"{recall_score:.2%}", help="Coverage of relevant context")

    # Overall score
    st.divider()
    overall_score = ragas_stats.get("overall", {}).get("mean", 0)
    overall_status = determine_score_status(overall_score)

    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        # Overall score with progress bar
        st.markdown(f"### Overall Quality Score: {overall_score:.1%}")
        progress_color = "#09ab3b" if overall_status == "good" else (
            "#ff8c00" if overall_status == "warning" else "#ff0000"
        )

        st.progress(overall_score, text=f"{overall_score:.0%}")

    with col2:
        status_text = {"good": "Excellent ✓", "warning": "Fair ⚠️", "critical": "Poor ✗"}.get(
            overall_status, "Unknown"
        )
        st.markdown(f"**Status:** {status_text}")

    with col3:
        num_evals = len(evaluations)
        st.markdown(f"**Evaluations:** {num_evals}")

    st.divider()

    # Operational Metrics
    st.header("⚡ Operational Metrics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if metadata_stats["latencies"]:
            avg_latency = np.mean(metadata_stats["latencies"])
            st.metric("Avg Retrieval Latency", f"{avg_latency:.0f}ms", help="Average retrieval time")
        else:
            st.metric("Avg Retrieval Latency", "N/A", help="No latency data")

    with col2:
        if metadata_stats["chunk_counts"]:
            avg_chunks = np.mean(metadata_stats["chunk_counts"])
            st.metric("Avg Retrieved Chunks", f"{avg_chunks:.1f}", help="Average chunks retrieved")
        else:
            st.metric("Avg Retrieved Chunks", "N/A", help="No chunk data")

    with col3:
        if metadata_stats["confidence_scores"]:
            avg_confidence = np.mean(metadata_stats["confidence_scores"])
            st.metric("Avg Confidence", f"{avg_confidence:.2%}", help="Average confidence score")
        else:
            st.metric("Avg Confidence", "N/A", help="No confidence data")

    with col4:
        if metadata_stats["citation_counts"]:
            avg_citations = np.mean(metadata_stats["citation_counts"])
            st.metric("Avg Citations", f"{avg_citations:.1f}", help="Average citations per answer")
        else:
            st.metric("Avg Citations", "N/A", help="No citation data")

    st.divider()

    # Charts and Visualizations
    st.header("📊 Trends & Distribution")

    tab1, tab2, tab3, tab4 = st.tabs(["RAGAS Metrics", "Operational", "Distribution", "Details"])

    with tab1:
        # RAGAS metrics over time
        if log_entries:
            df = pd.DataFrame(log_entries)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp")

            # Extract individual metric scores
            scores_data = []
            for _, row in df.iterrows():
                scores = row.get("scores", {})
                scores_data.append(
                    {
                        "timestamp": row["timestamp"],
                        "Faithfulness": scores.get("faithfulness", None),
                        "Answer Relevancy": scores.get("answer_relevancy", None),
                        "Context Precision": scores.get("context_precision", None),
                        "Context Recall": scores.get("context_recall", None),
                    }
                )

            df_scores = pd.DataFrame(scores_data)

            fig = go.Figure()

            for column in ["Faithfulness", "Answer Relevancy", "Context Precision", "Context Recall"]:
                fig.add_trace(
                    go.Scatter(
                        x=df_scores["timestamp"],
                        y=df_scores[column],
                        mode="lines+markers",
                        name=column,
                        hovertemplate="<b>%{fullData.name}</b><br>Time: %{x}<br>Score: %{y:.2%}<extra></extra>",
                    )
                )

            fig.update_layout(
                title="RAGAS Metrics Over Time",
                xaxis_title="Timestamp",
                yaxis_title="Score",
                hovermode="x unified",
                height=400,
                yaxis=dict(range=[0, 1]),
            )

            st.plotly_chart(fig, use_container_width=True)

        # Overall score trend
        if log_entries:
            df = pd.DataFrame(log_entries)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp")
            df["overall"] = df["scores"].apply(lambda x: x.get("overall", None))

            fig = go.Figure()

            fig.add_trace(
                go.Scatter(
                    x=df["timestamp"],
                    y=df["overall"],
                    mode="lines+markers",
                    name="Overall Score",
                    fill="tozeroy",
                    line=dict(color="rgba(0, 104, 201, 1)"),
                    hovertemplate="<b>Overall Score</b><br>Time: %{x}<br>Score: %{y:.2%}<extra></extra>",
                )
            )

            # Add threshold lines
            fig.add_hline(y=0.85, line_dash="dash", line_color="green", annotation_text="Excellent (0.85)")
            fig.add_hline(y=0.70, line_dash="dash", line_color="orange", annotation_text="Fair (0.70)")
            fig.add_hline(y=0.60, line_dash="dash", line_color="red", annotation_text="Poor (0.60)")

            fig.update_layout(
                title="Overall Quality Score Trend",
                xaxis_title="Timestamp",
                yaxis_title="Score",
                height=400,
                yaxis=dict(range=[0, 1]),
            )

            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        # Operational metrics
        col1, col2 = st.columns(2)

        with col1:
            if metadata_stats["latencies"]:
                fig = go.Figure()

                fig.add_trace(
                    go.Histogram(
                        x=metadata_stats["latencies"],
                        nbinsx=20,
                        name="Latency",
                        hovertemplate="<b>Latency Range</b><br>%{x}ms<br>Count: %{y}<extra></extra>",
                    )
                )

                fig.update_layout(
                    title="Retrieval Latency Distribution",
                    xaxis_title="Latency (ms)",
                    yaxis_title="Count",
                    height=350,
                )

                st.plotly_chart(fig, use_container_width=True)

        with col2:
            if metadata_stats["chunk_counts"]:
                fig = go.Figure()

                fig.add_trace(
                    go.Histogram(
                        x=metadata_stats["chunk_counts"],
                        nbinsx=15,
                        name="Chunks",
                        hovertemplate="<b>Chunk Count</b><br>%{x} chunks<br>Count: %{y}<extra></extra>",
                    )
                )

                fig.update_layout(
                    title="Retrieved Chunk Count Distribution",
                    xaxis_title="Number of Chunks",
                    yaxis_title="Count",
                    height=350,
                )

                st.plotly_chart(fig, use_container_width=True)

    with tab3:
        # Distribution plots
        col1, col2 = st.columns(2)

        with col1:
            if metadata_stats["confidence_scores"]:
                fig = go.Figure()

                fig.add_trace(
                    go.Box(
                        y=metadata_stats["confidence_scores"],
                        name="Confidence",
                        hovertemplate="<b>Confidence Score</b><br>%{y:.2%}<extra></extra>",
                    )
                )

                fig.update_layout(
                    title="Confidence Score Distribution",
                    yaxis_title="Score",
                    height=350,
                    showlegend=False,
                )

                st.plotly_chart(fig, use_container_width=True)

        with col2:
            if metadata_stats["citation_counts"]:
                fig = go.Figure()

                fig.add_trace(
                    go.Box(
                        y=metadata_stats["citation_counts"],
                        name="Citations",
                        hovertemplate="<b>Citation Count</b><br>%{y:.0f}<extra></extra>",
                    )
                )

                fig.update_layout(
                    title="Citation Count Distribution",
                    yaxis_title="Count",
                    height=350,
                    showlegend=False,
                )

                st.plotly_chart(fig, use_container_width=True)

    with tab4:
        # Detailed evaluation data
        st.subheader("Recent Evaluations")

        if evaluations:
            # Create detailed table
            table_data = []

            for eval_data in evaluations[:20]:  # Last 20
                table_data.append(
                    {
                        "Query ID": eval_data.get("query_id", "N/A")[:20],
                        "Query": eval_data.get("query", "")[:50],
                        "Faithfulness": f"{eval_data.get('faithfulness', {}).get('score', 0):.2%}",
                        "Relevancy": f"{eval_data.get('answer_relevancy', {}).get('score', 0):.2%}",
                        "Precision": f"{eval_data.get('context_precision', {}).get('score', 0):.2%}",
                        "Recall": f"{eval_data.get('context_recall', {}).get('score', 0):.2%}",
                        "Overall": f"{eval_data.get('overall_score', 0):.2%}",
                        "Context": eval_data.get("evaluated_at", "N/A")[:19],
                    }
                )

            df_recent = pd.DataFrame(table_data)
            st.dataframe(df_recent, use_container_width=True)

    st.divider()

    # Summary Statistics
    st.header("📋 Summary Statistics")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.subheader("RAGAS Scores (Mean ± Std)")
        summary_text = ""
        for metric in ["faithfulness", "answer_relevancy", "context_precision", "context_recall", "overall"]:
            stats = ragas_stats.get(metric, {})
            mean = stats.get("mean", 0)
            std = stats.get("std", 0)
            summary_text += f"**{metric.title()}:** {mean:.2%} ± {std:.2%}\n\n"

        st.markdown(summary_text)

    with col2:
        st.subheader("Operational Metrics")
        op_text = ""

        if metadata_stats["latencies"]:
            mean_lat = np.mean(metadata_stats["latencies"])
            std_lat = np.std(metadata_stats["latencies"])
            op_text += f"**Latency:** {mean_lat:.0f}ms ± {std_lat:.0f}ms\n\n"

        if metadata_stats["chunk_counts"]:
            mean_chunks = np.mean(metadata_stats["chunk_counts"])
            std_chunks = np.std(metadata_stats["chunk_counts"])
            op_text += f"**Chunks:** {mean_chunks:.1f} ± {std_chunks:.1f}\n\n"

        if metadata_stats["confidence_scores"]:
            mean_conf = np.mean(metadata_stats["confidence_scores"])
            std_conf = np.std(metadata_stats["confidence_scores"])
            op_text += f"**Confidence:** {mean_conf:.2%} ± {std_conf:.2%}\n\n"

        if metadata_stats["citation_counts"]:
            mean_cites = np.mean(metadata_stats["citation_counts"])
            std_cites = np.std(metadata_stats["citation_counts"])
            op_text += f"**Citations:** {mean_cites:.1f} ± {std_cites:.1f}\n\n"

        st.markdown(op_text if op_text else "No operational data available")

    with col3:
        st.subheader("Data Summary")
        st.markdown(
            f"""
            **Total Evaluations:** {len(evaluations)}
            
            **Log Entries:** {len(log_entries)}
            
            **Data Location:** `./data/evaluations/`
            
            **Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
        )

    st.divider()

    # Footer
    st.markdown(
        """
        ---
        **RAG Evaluation Dashboard** | Built with Streamlit
        
        Metrics computed from RAGAS evaluation system:
        - Faithfulness: Answer grounding in retrieved context
        - Answer Relevancy: Answer relevance to query
        - Context Precision: Fraction of retrieved context relevant to query
        - Context Recall: Fraction of relevant context retrieved
        """
    )


if __name__ == "__main__":
    main()
