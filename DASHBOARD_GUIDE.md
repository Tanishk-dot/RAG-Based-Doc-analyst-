"""
Streamlit Dashboard Usage Guide and Examples.

Shows how to:
1. Run the dashboard
2. Generate evaluation data
3. Interpret metrics
4. Use dashboard features
5. Troubleshooting
"""

# ============================================================================
# DASHBOARD QUICKSTART
# ============================================================================

"""
RUNNING THE DASHBOARD
---------------------

1. Install Streamlit if not already installed:
   pip install streamlit plotly pandas numpy

2. Run the dashboard:
   streamlit run dashboard.py

3. Open browser to http://localhost:8501

4. Dashboard will automatically load evaluation data from ./data/evaluations/


GENERATING EVALUATION DATA
---------------------------

The dashboard displays evaluation data. To generate data:

1. Run the RAG pipeline and capture outputs
2. Call the evaluation endpoint:

   POST /api/v1/evaluation/evaluate
   {
     "query": "What is machine learning?",
     "answer": "Machine learning is a subset of AI...",
     "context": [
       "ML enables systems to learn from data",
       "Common approaches: supervised, unsupervised, reinforcement"
     ],
     "metadata": {
       "retrieval_latency_ms": 45,
       "retrieved_chunks": 3,
       "confidence_score": 0.85,
       "citation_count": 2
     }
   }

3. Evaluation results stored in ./data/evaluations/
4. Dashboard automatically loads and displays them


DASHBOARD SECTIONS
------------------

1. Key Metrics (Top Row)
   - Faithfulness: Answer grounding in context
   - Answer Relevancy: Answer relevance to query
   - Context Precision: Retrieved context relevance
   - Context Recall: Coverage of needed information
   - Overall Score: Weighted combination

2. Operational Metrics
   - Retrieval Latency: Time to retrieve documents (ms)
   - Retrieved Chunks: Number of documents retrieved
   - Confidence Score: RAG pipeline confidence
   - Citation Count: Number of citations in answer

3. Trends Tab
   - RAGAS Metrics Over Time: Line charts for each metric
   - Overall Score Trend: With thresholds (excellent/fair/poor)

4. Operational Tab
   - Latency Distribution: Histogram of retrieval times
   - Chunk Distribution: Histogram of retrieved chunk counts

5. Distribution Tab
   - Confidence Score Distribution: Box plot
   - Citation Count Distribution: Box plot

6. Details Tab
   - Recent Evaluations: Table of last 20 evaluations
   - Full evaluation details

7. Summary Statistics
   - RAGAS Scores: Mean ± Standard Deviation
   - Operational Metrics: Mean ± Standard Deviation
   - Data Summary: Total count, last updated


INTERPRETING METRICS
--------------------

RAGAS Scores (0.0 to 1.0):

Faithfulness:
  > 0.85: Excellent - Answer well-grounded in context
  0.7-0.85: Good - Mostly grounded, minor issues
  < 0.7: Poor - Significant unsupported claims

Answer Relevancy:
  > 0.85: Excellent - Directly answers query
  0.7-0.85: Good - Mostly relevant, some tangential
  < 0.7: Poor - Off-topic or incomplete

Context Precision:
  > 0.85: Excellent - Retrieved docs all relevant
  0.7-0.85: Good - Mix of relevant and noise
  < 0.7: Poor - Many irrelevant documents

Context Recall:
  > 0.85: Excellent - All needed info retrieved
  0.7-0.85: Good - Most information retrieved
  < 0.7: Poor - Missing important information

Overall Score:
  > 0.85: Excellent - Production ready
  0.7-0.85: Good - Monitor and improve
  0.6-0.7: Fair - Needs attention
  < 0.6: Poor - Major issues


OPERATIONAL METRICS
-------------------

Retrieval Latency:
  < 50ms: Excellent - Very fast retrieval
  50-200ms: Good - Acceptable performance
  > 200ms: Warning - Consider optimization

Retrieved Chunks:
  3-5: Good - Balanced retrieval
  < 3: Warning - May miss information
  > 10: Warning - Noisy retrieval

Confidence Score:
  > 0.8: High confidence in answers
  0.6-0.8: Moderate confidence
  < 0.6: Low confidence

Citation Count:
  2-5: Good - Well-supported answers
  < 2: Warning - Insufficient citations
  > 10: Warning - Over-cited


USING DASHBOARD FEATURES
------------------------

Refresh Data:
  - Click "🔄 Refresh Data" button to reload evaluations
  - Auto-updates all charts and metrics

Filter by Tab:
  - RAGAS Metrics: Detailed metric trends
  - Operational: Performance characteristics
  - Distribution: Statistical distributions
  - Details: Individual evaluation records

Export Data:
  - Summary statistics available in last section
  - Click data icons in tables to export to CSV

Hover Information:
  - Hover over charts to see exact values
  - Charts are interactive (zoom, pan, select)


IMPROVING LOW METRICS
---------------------

Low Faithfulness:
  → Use context verification
  → Add confidence thresholds
  → Fine-tune LLM prompts
  → Implement grounding checks

Low Answer Relevancy:
  → Improve prompt engineering
  → Add query refinement
  → Use specific instructions
  → Filter irrelevant content

Low Context Precision:
  → Improve semantic search
  → Use re-ranking
  → Implement hybrid retrieval
  → Better query understanding

Low Context Recall:
  → Increase top_k retrieval
  → Implement query expansion
  → Use ensemble methods
  → Improve similarity metrics

High Latency:
  → Optimize embedding model
  → Reduce top_k
  → Use caching
  → Parallel processing

High Chunk Count:
  → Improve retrieval ranking
  → Use re-ranking
  → Adjust similarity threshold
  → Implement filtering


ADVANCED FEATURES
-----------------

1. Automated Alerts:
   - Dashboard displays warnings for degrading metrics
   - Check for anomalies in evaluation data

2. Trend Analysis:
   - View improvement/degradation over time
   - Compare with thresholds (0.85/0.70/0.60)

3. Percentile Analysis:
   - 25th/50th/75th/95th percentiles available
   - Understand metric distribution

4. Performance Correlation:
   - See relationship between metrics
   - Identify bottlenecks


TROUBLESHOOTING
---------------

No data displayed:
  1. Check ./data/evaluations/ directory exists
  2. Run evaluations using API endpoint
  3. Click "Refresh Data" button

Charts not loading:
  1. Ensure Plotly installed: pip install plotly
  2. Check browser console for errors
  3. Try refreshing page

Performance slow:
  1. Reduce number of evaluations to display
  2. Clear old evaluation files
  3. Use newer Streamlit/Plotly versions

Missing operational metrics:
  1. Include metadata in evaluation request
  2. Metadata must contain: retrieval_latency_ms, retrieved_chunks, etc.
  3. Check evaluation JSON files for structure


EXAMPLE WORKFLOW
----------------

1. Start RAG System:
   python -m uvicorn app.main:app --reload

2. Start Dashboard:
   streamlit run dashboard.py

3. Generate Sample Data:
   # Call evaluation endpoint multiple times
   for i in range(10):
       POST /api/v1/evaluation/evaluate
       # Different queries/answers each time

4. Monitor Dashboard:
   - Watch metrics update in real-time
   - Analyze trends and patterns
   - Identify improvements/issues

5. Make Improvements:
   - Based on dashboard insights
   - Re-evaluate after changes
   - Compare before/after metrics

6. Export Results:
   - Screenshot dashboards for reports
   - Export tables to CSV
   - Share with team


DASHBOARD DATA STRUCTURE
------------------------

Stored Evaluations:
./data/evaluations/
  ├── query_001.json        (Individual evaluation results)
  ├── query_002.json
  ├── ...
  └── evaluation_log.jsonl  (Aggregated log file)

Each evaluation JSON contains:
{
  "query_id": "query_123",
  "query": "Original question",
  "answer": "Generated answer",
  "context": ["Doc 1", "Doc 2"],
  "retrieved_at": "2024-01-15T10:30:00",
  "evaluated_at": "2024-01-15T10:30:02",
  "faithfulness": {
    "score": 0.92,
    "sentence_scores": {...},
    "unfaithful_statements": [],
    "explanation": "..."
  },
  "answer_relevancy": {...},
  "context_precision": {...},
  "context_recall": {...},
  "overall_score": 0.88,
  "metadata": {
    "retrieval_latency_ms": 45,
    "retrieved_chunks": 3,
    "confidence_score": 0.85,
    "citation_count": 2
  }
}

Log file (evaluation_log.jsonl):
- One JSON object per line
- Lightweight format for streaming
- Contains: query_id, timestamp, scores


DASHBOARD CUSTOMIZATION
-----------------------

Edit dashboard.py to:
1. Change metric display order
2. Add custom charts
3. Modify thresholds
4. Add filtering options
5. Custom color schemes

Edit dashboard_utils.py to:
1. Change score thresholds
2. Add custom recommendations
3. Implement new alert logic
4. Create specialized reports


PERFORMANCE OPTIMIZATION
------------------------

For large evaluation datasets:
1. Limit displayed evaluations to recent N
2. Archive old evaluations
3. Use database instead of files
4. Implement caching
5. Use Streamlit caching (@st.cache_data)


NEXT STEPS
----------

1. Deploy Dashboard:
   - Streamlit Cloud: streamlit.io/cloud
   - Docker: containerize with Dockerfile
   - Self-hosted: nginx + Streamlit

2. Integrate with Monitoring:
   - Export metrics to Prometheus
   - Create Grafana dashboards
   - Set up alerts

3. Extend Features:
   - Add custom filters
   - Implement drill-down analysis
   - Add report generation
   - Create team collaboration features

4. Advanced Analytics:
   - Correlate metrics with user satisfaction
   - Identify patterns in failures
   - Predictive performance modeling
   - A/B testing framework
"""


# ============================================================================
# QUICK REFERENCE
# ============================================================================

DASHBOARD_QUICK_REFERENCE = """
╔════════════════════════════════════════════════════════════════════════╗
║                    DASHBOARD QUICK REFERENCE                          ║
╚════════════════════════════════════════════════════════════════════════╝

RUN DASHBOARD:
  streamlit run dashboard.py

KEY METRICS (Top Row):
  ✓ Faithfulness     - Answer grounded in context (target > 0.85)
  ✓ Relevancy        - Answer addresses query (target > 0.80)
  ✓ Context Precision- Retrieved content relevant (target > 0.75)
  ✓ Context Recall   - All info retrieved (target > 0.80)
  ✓ Overall Score    - Weighted average (target > 0.80)

OPERATIONAL METRICS:
  ⚡ Retrieval Latency   - Document retrieval time (target < 100ms)
  📦 Retrieved Chunks    - Number of documents (target 3-5)
  🎯 Confidence Score    - Pipeline confidence (target > 0.80)
  📝 Citation Count      - Answer citations (target 2-5)

TABS:
  📊 RAGAS Metrics      - Trend charts for each metric
  ⚡ Operational       - Latency and chunk distributions
  📈 Distribution      - Box plots of metrics
  📋 Details           - Recent evaluations table

SCORE INTERPRETATION:
  ✓✓✓ > 0.85: Excellent - Production ready
  ✓✓  0.7-0.85: Good - Monitor for improvements
  ✓   0.6-0.7: Fair - Needs attention
  ✗   < 0.6: Poor - Major issues

GENERATE EVALUATION DATA:
  POST /api/v1/evaluation/evaluate
  {
    "query": "Your question",
    "answer": "Generated answer",
    "context": ["Doc 1", "Doc 2"],
    "metadata": {
      "retrieval_latency_ms": 50,
      "retrieved_chunks": 3,
      "confidence_score": 0.85,
      "citation_count": 2
    }
  }

DATA LOCATION:
  ./data/evaluations/query_*.json    - Individual results
  ./data/evaluations/evaluation_log.jsonl - Aggregated log

TROUBLESHOOTING:
  No data?     → Run evaluations first, check ./data/evaluations/
  Slow?        → Reduce displayed evaluations
  Missing ops? → Add metadata to evaluation requests

IMPROVE LOW SCORES:
  Low Faithfulness?    → Use context verification
  Low Relevancy?       → Improve prompt engineering
  Low Precision?       → Use re-ranking or hybrid search
  Low Recall?          → Increase top_k retrieval
  High Latency?        → Optimize embeddings or add caching
"""

print(DASHBOARD_QUICK_REFERENCE)


if __name__ == "__main__":
    print(DASHBOARD_QUICK_REFERENCE)
    print("\n" + "="*70)
    print("TO RUN DASHBOARD:")
    print("  streamlit run dashboard.py")
    print("="*70)
