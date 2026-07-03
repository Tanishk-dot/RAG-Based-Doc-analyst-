# Streamlit Evaluation Dashboard

Real-time monitoring and visualization of RAG pipeline evaluation metrics using RAGAS framework.

## Overview

The dashboard provides comprehensive visualization of:
- **RAGAS Metrics** (Faithfulness, Answer Relevancy, Context Precision, Context Recall)
- **Retrieval Latency** (Document retrieval time)
- **Retrieved Chunk Count** (Number of documents)
- **Confidence Scores** (Pipeline confidence)
- **Citation Counts** (Answer citations)
- **Trends & Statistics** (Over-time analysis)

## Quick Start

### 1. Install Dependencies

```bash
pip install streamlit plotly pandas numpy
```

### 2. Generate Sample Data (Optional)

```bash
python generate_dashboard_data.py 20
```

This creates 20 sample evaluation results for testing.

### 3. Run Dashboard

```bash
streamlit run dashboard.py
```

Open browser to `http://localhost:8501`

## Dashboard Sections

### Key Metrics (Top Row)

Four main RAGAS metrics:

- **Faithfulness** (30% weight): How grounded is the answer in retrieved context?
  - Target: > 0.85
  - Below 0.70: Major hallucination issues

- **Answer Relevancy** (25% weight): How well does the answer address the query?
  - Target: > 0.80
  - Below 0.70: Answer is off-topic

- **Context Precision** (22.5% weight): What fraction of retrieved context is relevant?
  - Target: > 0.75
  - Below 0.70: Too much noise in retrieval

- **Context Recall** (22.5% weight): What fraction of needed information was retrieved?
  - Target: > 0.80
  - Below 0.70: Missing important information

**Overall Score**: Weighted average of all four metrics

### Operational Metrics

Performance and resource metrics:

- **Retrieval Latency**: Time to retrieve documents (ms)
  - Excellent: < 50ms
  - Good: 50-200ms
  - Warning: > 200ms

- **Retrieved Chunks**: Number of documents retrieved
  - Excellent: 3-5 chunks
  - Warning: < 3 (incomplete) or > 10 (noisy)

- **Confidence Score**: RAG pipeline confidence (0.0-1.0)
  - High: > 0.80
  - Moderate: 0.60-0.80
  - Low: < 0.60

- **Citation Count**: Number of citations in answer
  - Good: 2-5 citations
  - Warning: < 2 (insufficient) or > 10 (over-cited)

### Tabs

#### RAGAS Metrics Tab
- Line charts for each metric over time
- Overall score trend with quality thresholds
- Easy identification of improvements/degradation

#### Operational Tab
- Retrieval latency distribution histogram
- Retrieved chunk count distribution
- Identify performance patterns

#### Distribution Tab
- Confidence score box plot
- Citation count box plot
- Statistical distribution visualization

#### Details Tab
- Recent 20 evaluations in table format
- Quick inspection of individual results
- Query, scores, and timestamp visible

### Summary Statistics

Final section shows:
- Mean ± Standard Deviation for each metric
- Total evaluation count
- Last updated timestamp
- Data storage location

## Generating Evaluation Data

The dashboard displays data from evaluations. Generate evaluations using the API:

```bash
# Start RAG server
python -m uvicorn app.main:app --reload

# In another terminal, send evaluation requests
curl -X POST "http://localhost:8000/api/v1/evaluation/evaluate" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "answer": "Machine learning is a subset of AI...",
    "context": [
      "ML enables systems to learn from data",
      "Common approaches: supervised, unsupervised"
    ],
    "metadata": {
      "retrieval_latency_ms": 45,
      "retrieved_chunks": 3,
      "confidence_score": 0.85,
      "citation_count": 2
    }
  }'
```

Or use Python:

```python
import asyncio
from app.evaluation.ragas_evaluator import RAGASEvaluator

async def evaluate():
    evaluator = RAGASEvaluator()
    
    result = await evaluator.evaluate(
        query="What is AI?",
        answer="AI is artificial intelligence...",
        context=["AI enables machines to perform intelligent tasks"],
        metadata={
            "retrieval_latency_ms": 50,
            "retrieved_chunks": 3,
            "confidence_score": 0.85,
            "citation_count": 2
        }
    )

asyncio.run(evaluate())
```

Or generate sample data:

```bash
python generate_dashboard_data.py 50
```

## Data Storage

Evaluations stored in `./data/evaluations/`:

```
./data/evaluations/
├── query_001.json           # Individual evaluation result
├── query_002.json
├── ...
└── evaluation_log.jsonl     # Aggregated log (one entry per line)
```

Each evaluation JSON contains:
```json
{
  "query_id": "query_123",
  "query": "What is machine learning?",
  "answer": "ML is a subset of AI...",
  "context": ["Document 1", "Document 2"],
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
```

## Interpreting Results

### Score Ranges

**Excellent (> 0.85)**
- Answer is well-grounded and directly addresses query
- Retrieved context is highly relevant and complete
- Production ready

**Good (0.75-0.85)**
- Minor improvements possible
- Monitor for degradation
- Generally suitable for production

**Fair (0.60-0.75)**
- Significant issues present
- Requires attention
- Not suitable for production

**Poor (< 0.60)**
- Major problems
- Immediate action required
- Unfit for deployment

### Common Issues & Solutions

#### High Faithfulness, Low Relevancy
**Issue**: Answer is grounded but doesn't address query
**Solution**: 
- Improve prompt engineering
- Add query-specific instructions
- Better query preprocessing

#### High Relevancy, Low Faithfulness
**Issue**: Answer addresses query but has hallucinations
**Solution**:
- Use context verification before generation
- Add confidence thresholds
- Implement grounding checks
- Fine-tune LLM prompts

#### High Precision, Low Recall
**Issue**: Retrieved docs are relevant but incomplete
**Solution**:
- Increase top_k in retrieval
- Implement query expansion
- Use ensemble retrieval methods
- Improve similarity metrics

#### High Recall, Low Precision
**Issue**: Retrieved many docs, many irrelevant
**Solution**:
- Improve semantic search scoring
- Use re-ranking (CrossEncoder, Cohere)
- Implement hybrid retrieval
- Better query normalization

#### High Latency
**Issue**: Retrieval takes too long
**Solution**:
- Optimize embedding model
- Reduce top_k
- Implement caching
- Use parallel processing

## Usage Examples

### Example 1: Monitor Daily Performance

```bash
# Generate evaluations throughout the day
python generate_dashboard_data.py 10

# Refresh dashboard
# Use "🔄 Refresh Data" button

# View trends in RAGAS Metrics tab
# Check for degradation warnings
```

### Example 2: Compare Before/After Optimization

```bash
# Before optimization: Run 20 evaluations
python generate_dashboard_data.py 20

# Make improvements to RAG pipeline

# After optimization: Run 20 more evaluations
python generate_dashboard_data.py 20

# Compare scores in Summary Statistics section
# Check if metrics improved
```

### Example 3: Identify Bottleneck

```bash
# Run evaluations
python generate_dashboard_data.py 30

# Open dashboard
streamlit run dashboard.py

# Check Distribution tab for outliers
# Look at Details tab for anomalies
# Use Summary Statistics to find weak metrics
```

## Dashboard Controls

### Refresh Button
- Click "🔄 Refresh Data" to reload evaluations
- Automatically loads new data from disk
- Updates all charts and metrics

### Interactive Charts
- Hover over charts for exact values
- Click legend to toggle metrics
- Zoom, pan, and select on charts
- Download chart as PNG

### Tab Navigation
- RAGAS Metrics: Overall quality trends
- Operational: Performance characteristics
- Distribution: Statistical distributions
- Details: Individual evaluation records

## Advanced Features

### Automated Alerts
- Dashboard detects performance degradation
- Warnings displayed if metrics drop > 5%
- Anomaly detection using z-score method

### Trend Analysis
- Moving average calculation (5-evaluation window)
- Improvement rate over periods
- Direction classification (improving/degrading/stable)

### Percentile Analysis
- 25th, 50th, 75th, 95th percentiles
- Understand metric distribution
- Identify outliers

### Custom Recommendations
- Based on metric scores
- Actionable improvement suggestions
- Specific to each metric type

## Troubleshooting

### Dashboard shows "No evaluation data found"

**Solution:**
1. Check `./data/evaluations/` directory exists
2. Run `python generate_dashboard_data.py 20` to create sample data
3. Click "🔄 Refresh Data" button
4. Verify JSON files in directory: `ls -la ./data/evaluations/`

### Charts not displaying

**Solution:**
1. Ensure Plotly installed: `pip install plotly`
2. Check browser console for errors (F12)
3. Try refreshing page (F5)
4. Clear Streamlit cache: `streamlit cache clear`

### Dashboard is slow

**Solution:**
1. Reduce number of displayed evaluations (modify dashboard.py line ~400)
2. Archive old evaluation files
3. Close other browser tabs
4. Update Streamlit: `pip install --upgrade streamlit`

### Missing operational metrics

**Solution:**
1. Include metadata in evaluation requests:
   ```json
   "metadata": {
     "retrieval_latency_ms": 50,
     "retrieved_chunks": 3,
     "confidence_score": 0.85,
     "citation_count": 2
   }
   ```
2. Check evaluation JSON files have metadata section
3. Re-run evaluations with complete metadata

## Performance Tips

- Keep < 1000 evaluations for fast dashboard
- Archive old evaluations after analysis
- Use database instead of files for large scale
- Implement Streamlit caching (@st.cache_data)
- Run on machine with >= 4GB RAM

## Deployment

### Streamlit Cloud

```bash
# Push to GitHub repository
git push origin main

# Deploy on streamlit.io/cloud
# Connect GitHub repo
# Select dashboard.py as main file
```

### Docker

```dockerfile
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD ["streamlit", "run", "dashboard.py"]
```

```bash
docker build -t rag-dashboard .
docker run -p 8501:8501 rag-dashboard
```

### Self-Hosted (Nginx)

```nginx
server {
    listen 80;
    server_name dashboard.example.com;

    location / {
        proxy_pass http://localhost:8501;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
    }
}
```

## Customization

### Edit `dashboard.py` to:
- Change metric display order
- Modify color schemes
- Add custom charts
- Adjust thresholds
- Add filtering

### Edit `app/dashboard/dashboard_utils.py` to:
- Change score thresholds
- Customize recommendations
- Implement alert logic
- Create specialized reports

## Architecture

```
dashboard.py
├── DashboardDataLoader
│   ├── load_all_evaluations()
│   ├── load_evaluation_log()
│   └── get_statistics()
├── UI Components
│   ├── Key Metrics (Top Row)
│   ├── Operational Metrics
│   ├── Tabs (RAGAS, Operational, Distribution, Details)
│   └── Summary Statistics
└── Plotly Charts
    ├── Line charts (RAGAS trends)
    ├── Histograms (distributions)
    ├── Box plots (statistics)
    └── Tables (evaluations)

app/dashboard/dashboard_utils.py
├── DashboardMetricsCalculator
├── DashboardDataFormatter
├── DashboardAlerts
└── DashboardReportGenerator
```

## API Endpoints

### POST /api/v1/evaluation/evaluate
Evaluate a query-answer-context triple

### GET /api/v1/evaluation/stats
Get aggregate evaluation statistics

### GET /api/v1/evaluation/history
Get recent evaluation history

## Files

- `dashboard.py` - Main Streamlit application
- `generate_dashboard_data.py` - Sample data generator
- `app/dashboard/dashboard_utils.py` - Utility functions
- `app/evaluation/ragas_evaluator.py` - RAGAS evaluation engine
- `DASHBOARD_GUIDE.md` - Detailed usage guide
- `./data/evaluations/` - Evaluation data storage

## Support

For issues or questions:
1. Check DASHBOARD_GUIDE.md for common issues
2. Review evaluation data in `./data/evaluations/`
3. Check Streamlit logs: `streamlit run dashboard.py --logger.level=debug`
4. Verify dependencies installed correctly

## License

Part of RAG Pipeline project
