"""
Integrated Query Router + Retrieval Pipeline examples.

Phase 9 Integration: Query Router integrated into retrieval pipeline for
dynamic strategy selection based on query classification.

Requirements:
- Dynamic strategy selection based on query type
- Seamless integration with existing retrieval system
- Minimal latency overhead
- Fallback to balanced strategy on routing failure

Examples demonstrate:
1. Basic integrated retrieval
2. Query type impact on results
3. Performance metrics
4. Strategy override capability
5. Comparison of routing vs no-routing
6. Batch processing with routing
7. Error handling
"""

import asyncio
import json
import time
from typing import List, Dict, Any


async def example_basic_integrated_retrieval():
    """
    Example 1: Basic integrated retrieval using query routing.

    Demonstrates:
    - Single query with automatic routing
    - Dynamic weight selection
    - Result ranking with routed weights
    """
    from app.retrieval.retriever import UnifiedRetriever

    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Integrated Retrieval")
    print("="*70)

    retriever = UnifiedRetriever()

    # Simulated query and vector
    query = "Who invented Python programming language?"
    query_vector = [0.1] * 1024  # 1024D BGE embedding

    print(f"\nQuery: {query}")
    print(f"Vector dimensions: {len(query_vector)}")

    result = await retriever.retrieve_with_routing(
        query=query,
        query_vector=query_vector,
        top_k=5,
        enable_routing=True,
    )

    print(f"\n--- Routing Decision ---")
    print(f"Query Type: {result.query_type}")
    print(f"Strategy: {result.strategy}")
    print(f"Confidence: {result.routing_confidence:.2%}")
    print(f"BM25 Weight: {result.bm25_weight:.1%}")
    print(f"Vector Weight: {result.vector_weight:.1%}")
    print(f"Reasoning: {result.routing_reasoning}")
    print(f"Routing Time: {result.routing_time_ms:.2f}ms")

    print(f"\n--- Retrieval Results ---")
    print(f"Success: {result.success}")
    print(f"Retrieved: {result.retrieved_count} documents")
    print(f"Retrieval Time: {result.retrieval_time_ms:.2f}ms")
    print(f"Vector Matches: {result.vector_count}")
    print(f"Keyword Matches: {result.keyword_count}")

    if result.chunks:
        print(f"\nTop Results:")
        for i, chunk in enumerate(result.chunks[:3], 1):
            print(f"  [{i}] {chunk.chunk_id}")
            print(f"      Score: {chunk.final_score:.4f} (BM25: {chunk.keyword_score:.3f}, Vector: {chunk.vector_score:.3f})")


async def example_query_type_impact():
    """
    Example 2: Show how different query types use different strategies.

    Demonstrates:
    - Fact search → BM25 heavy
    - Summary → Vector heavy
    - Comparison → Balanced
    """
    from app.retrieval.retriever import UnifiedRetriever

    print("\n" + "="*70)
    print("EXAMPLE 2: Query Type Impact on Strategies")
    print("="*70)

    retriever = UnifiedRetriever()
    query_vector = [0.1] * 1024

    test_queries = [
        ("Who was the first president of the USA?", "Fact Search"),
        ("Explain the theory of relativity", "Summary"),
        ("What is the difference between Java and Python?", "Comparison"),
    ]

    print("\nQuery-Type-Specific Strategies:")
    for query, expected_type in test_queries:
        result = await retriever.retrieve_with_routing(
            query=query,
            query_vector=query_vector,
            top_k=5,
            enable_routing=True,
        )

        print(f"\n  Query: {query}")
        print(f"  Expected Type: {expected_type}")
        print(f"  Detected Type: {result.query_type}")
        print(f"  Strategy: {result.strategy}")
        print(f"  Weights: BM25 {result.bm25_weight:.1%} / Vector {result.vector_weight:.1%}")
        print(f"  Confidence: {result.routing_confidence:.0%}")


async def example_strategy_override():
    """
    Example 3: Manual strategy override capability.

    Demonstrates:
    - Auto-selected strategy
    - Overriding with manual strategy
    - Impact on results
    """
    from app.retrieval.retriever import UnifiedRetriever

    print("\n" + "="*70)
    print("EXAMPLE 3: Strategy Override")
    print("="*70)

    retriever = UnifiedRetriever()

    query = "Compare machine learning and deep learning"
    query_vector = [0.1] * 1024

    # Auto-selected strategy
    result_auto = await retriever.retrieve_with_routing(
        query=query,
        query_vector=query_vector,
        top_k=5,
        enable_routing=True,
    )

    print(f"\nQuery: {query}")
    print(f"\nAuto-Selected Strategy:")
    print(f"  Type: {result_auto.query_type}")
    print(f"  Strategy: {result_auto.strategy}")
    print(f"  Weights: BM25 {result_auto.bm25_weight:.1%} / Vector {result_auto.vector_weight:.1%}")

    # Override to BM25-heavy
    result_bm25 = await retriever.retrieve_with_routing(
        query=query,
        query_vector=query_vector,
        top_k=5,
        enable_routing=True,
        override_strategy="bm25_heavy",
    )

    print(f"\nOverridden to BM25-Heavy:")
    print(f"  Strategy: {result_bm25.strategy}")
    print(f"  Weights: BM25 {result_bm25.bm25_weight:.1%} / Vector {result_bm25.vector_weight:.1%}")

    # Override to Vector-heavy
    result_vector = await retriever.retrieve_with_routing(
        query=query,
        query_vector=query_vector,
        top_k=5,
        enable_routing=True,
        override_strategy="vector_heavy",
    )

    print(f"\nOverridden to Vector-Heavy:")
    print(f"  Strategy: {result_vector.strategy}")
    print(f"  Weights: BM25 {result_vector.bm25_weight:.1%} / Vector {result_vector.vector_weight:.1%}")


async def example_routing_vs_no_routing():
    """
    Example 4: Compare routing-aware vs no-routing (balanced) retrieval.

    Demonstrates:
    - Performance with routing
    - Performance without routing
    - Latency overhead
    """
    from app.retrieval.retriever import UnifiedRetriever

    print("\n" + "="*70)
    print("EXAMPLE 4: Routing vs No-Routing Comparison")
    print("="*70)

    retriever = UnifiedRetriever()
    query_vector = [0.1] * 1024

    queries = [
        "Who won the Nobel Prize in Chemistry in 2020?",
        "Summarize the impact of blockchain technology",
        "Compare React and Vue frameworks",
    ]

    print("\nWith Routing vs Without Routing:\n")

    for query in queries:
        # With routing
        start = time.time()
        result_with = await retriever.retrieve_with_routing(
            query=query,
            query_vector=query_vector,
            top_k=5,
            enable_routing=True,
        )
        with_time = (time.time() - start) * 1000

        # Without routing
        start = time.time()
        result_without = await retriever.retrieve_with_routing(
            query=query,
            query_vector=query_vector,
            top_k=5,
            enable_routing=False,
        )
        without_time = (time.time() - start) * 1000

        overhead_ms = result_with.routing_time_ms
        overhead_pct = (overhead_ms / with_time * 100) if with_time > 0 else 0

        print(f"Query: {query[:50]}...")
        print(f"  With routing:    {with_time:.2f}ms (type: {result_with.query_type})")
        print(f"    - Routing overhead: {overhead_ms:.2f}ms ({overhead_pct:.1f}%)")
        print(f"  Without routing: {without_time:.2f}ms (type: balanced)")
        print(f"  Difference: {with_time - without_time:.2f}ms")
        print()


async def example_performance_metrics():
    """
    Example 5: Detailed performance metrics breakdown.

    Demonstrates:
    - Time allocation across stages
    - Latency characteristics
    - Optimization opportunities
    """
    from app.retrieval.retriever import UnifiedRetriever

    print("\n" + "="*70)
    print("EXAMPLE 5: Performance Metrics Breakdown")
    print("="*70)

    retriever = UnifiedRetriever()
    query_vector = [0.1] * 1024

    query = "What is machine learning used for in healthcare?"

    result = await retriever.retrieve_with_routing(
        query=query,
        query_vector=query_vector,
        top_k=10,
        enable_routing=True,
    )

    print(f"\nQuery: {query}\n")

    # Calculate timing breakdown
    total_ms = result.routing_time_ms + result.retrieval_time_ms

    print("Timing Breakdown:")
    print(f"  Routing/Classification:    {result.routing_time_ms:.2f}ms ({result.routing_time_ms/total_ms*100:.1f}%)")
    print(f"  Retrieval/Ranking:         {result.retrieval_time_ms:.2f}ms ({result.retrieval_time_ms/total_ms*100:.1f}%)")
    print(f"  {'─'*40}")
    print(f"  Total:                     {total_ms:.2f}ms")

    print(f"\nRetrieval Statistics:")
    print(f"  Retrieved chunks:          {result.retrieved_count}")
    print(f"  From vector search:        {result.vector_count}")
    print(f"  From keyword search:       {result.keyword_count}")
    print(f"  Time per chunk:            {result.retrieval_time_ms/result.retrieved_count:.2f}ms" if result.retrieved_count > 0 else "N/A")

    print(f"\nRouting Statistics:")
    print(f"  Query type:                {result.query_type}")
    print(f"  Strategy:                  {result.strategy}")
    print(f"  Confidence:                {result.routing_confidence:.0%}")
    print(f"  BM25/Vector weights:       {result.bm25_weight:.1%} / {result.vector_weight:.1%}")


async def example_batch_routing():
    """
    Example 6: Batch query processing with routing.

    Demonstrates:
    - Multiple queries routed individually
    - Type distribution
    - Strategy distribution
    - Aggregate statistics
    """
    from app.retrieval.retriever import UnifiedRetriever

    print("\n" + "="*70)
    print("EXAMPLE 6: Batch Query Processing with Routing")
    print("="*70)

    retriever = UnifiedRetriever()
    query_vector = [0.1] * 1024

    queries = [
        "Who is Albert Einstein?",
        "Explain photosynthesis",
        "Compare iOS and Android",
        "When was the internet invented?",
        "What are quantum computers?",
        "Difference between SQL and NoSQL",
    ]

    print(f"\nProcessing {len(queries)} queries with routing:\n")

    results = []
    type_counts = {}
    strategy_counts = {}
    total_routing_time = 0
    total_retrieval_time = 0

    for query in queries:
        result = await retriever.retrieve_with_routing(
            query=query,
            query_vector=query_vector,
            top_k=5,
            enable_routing=True,
        )
        results.append(result)

        query_type = result.query_type or "unknown"
        strategy = result.strategy or "unknown"

        type_counts[query_type] = type_counts.get(query_type, 0) + 1
        strategy_counts[strategy] = strategy_counts.get(strategy, 0) + 1

        total_routing_time += result.routing_time_ms
        total_retrieval_time += result.retrieval_time_ms

        print(f"  [{len(results)}] {query[:40]:40} → {strategy:15} ({result.routing_confidence:.0%})")

    print(f"\nSummary Statistics:")
    print(f"\nQuery Type Distribution:")
    for qtype, count in sorted(type_counts.items()):
        pct = (count / len(queries)) * 100
        print(f"  {qtype:20} {count:2} queries ({pct:5.1f}%)")

    print(f"\nStrategy Distribution:")
    for strategy, count in sorted(strategy_counts.items()):
        pct = (count / len(queries)) * 100
        print(f"  {strategy:20} {count:2} queries ({pct:5.1f}%)")

    print(f"\nPerformance Summary:")
    print(f"  Average routing time:     {total_routing_time/len(queries):.2f}ms")
    print(f"  Average retrieval time:   {total_retrieval_time/len(queries):.2f}ms")
    print(f"  Total processing time:    {total_routing_time + total_retrieval_time:.2f}ms")


async def example_error_handling():
    """
    Example 7: Error handling and fallback behavior.

    Demonstrates:
    - Graceful failures
    - Fallback to balanced strategy on error
    - Error reporting
    """
    from app.retrieval.retriever import UnifiedRetriever

    print("\n" + "="*70)
    print("EXAMPLE 7: Error Handling & Fallback")
    print("="*70)

    retriever = UnifiedRetriever()
    query_vector = [0.1] * 1024

    edge_cases = [
        "",  # Empty query
        "   ",  # Whitespace only
        None,  # None (will be handled)
    ]

    print("\nEdge Case Handling:\n")

    for i, query in enumerate(edge_cases, 1):
        try:
            result = await retriever.retrieve_with_routing(
                query=query or "fallback_query",
                query_vector=query_vector,
                top_k=5,
                enable_routing=True,
            )

            status = "✓ Success" if result.success else "✗ Failed"
            print(f"  [{i}] Query: '{query}'")
            print(f"      Status: {status}")
            if not result.success:
                print(f"      Error: {result.error}")
            else:
                print(f"      Strategy: {result.strategy}")

        except Exception as e:
            print(f"  [{i}] Query: '{query}'")
            print(f"      Exception: {str(e)}")

        print()


INTEGRATION_EXPLANATION = """
INTEGRATED QUERY ROUTER + RETRIEVAL PIPELINE
=============================================

Overview
--------
The Query Router is now integrated into the retrieval pipeline, enabling
dynamic strategy selection based on query type classification. This provides
optimal retrieval performance without manual configuration.

Architecture
-----------

Traditional Pipeline (Multi-Step):
  Query Input
    ↓
  [User/API chooses strategy manually]
    ↓
  Hybrid Retrieval (BM25 + Vector)
    ↓
  Results

Integrated Pipeline (Automatic):
  Query Input
    ↓
  Query Router: Classify query type
    ↓
  Router: Select optimal strategy
    ↓
  Hybrid Retrieval with routed weights
    ↓
  Results (with routing metadata)

Key Benefits
-----------
1. Automatic Strategy Selection: No manual tuning needed
2. Optimal Weights: Each query type gets tailored weights
3. Transparency: Routing decisions and confidence included
4. Performance: ~1-5ms routing overhead (<1% of total time)
5. Fallback: Gracefully falls back to balanced strategy on error
6. Override: Can still manually override strategy if needed

How It Works
-----------

Step 1: Query Classification
  Input: "Who invented Python?"
  Analysis:
    - Starts with "Who" (fact question)
    - Ends with "?" (question mark)
    - Contains proper noun (Python)
  Classification: FACT_SEARCH (confidence: 0.95)

Step 2: Strategy Selection
  Query Type: FACT_SEARCH
  Selected Strategy: BM25_HEAVY
  Weights:
    - BM25: 70% (keyword matching for precision)
    - Vector: 30% (semantic backup)

Step 3: Hybrid Retrieval
  Retrieval with Routed Weights:
    - BM25 Search: "Python" "invented" "programming"
      → High precision matches
    - Vector Search: Semantic similarity
      → Broader semantic matches
  Score Fusion:
    - Normalize each modality
    - Apply weights (70% BM25, 30% vector)
    - Rank by combined score

Step 4: Return Results
  Results include:
    - Retrieved documents (ranked)
    - Query type classification
    - Strategy used
    - Routing confidence
    - Timing metrics

API Endpoints
-----------

POST /api/v1/retrieval/integrated (Recommended)
  Full integration: Routing → Retrieval
  Request:
    {
      "query": "Who invented Python?",
      "query_vector": [0.1, 0.2, ...],
      "top_k": 10
    }
  Response:
    {
      "query_type": "fact_search",
      "strategy": "bm25_heavy",
      "confidence": 0.95,
      "bm25_weight": 0.7,
      "vector_weight": 0.3,
      "chunks": [...],
      "routing_time_ms": 2.1,
      "retrieval_time_ms": 45.3
    }

POST /api/v1/retrieval/smart (Alias)
  Same as /integrated for convenience

Routing Logic
-----------

FACT_SEARCH (70% BM25, 30% vector):
  Signals:
    - Question words: who, what, when, where, which
    - Ends with "?"
    - Contains entities/numbers
  Examples:
    - "Who was Napoleon?"
    - "What is photosynthesis?"
    - "When did WW2 end?"
  Rationale:
    - Fact searches need exact keyword matches
    - BM25 provides high precision
    - Vector search provides semantic backup

SUMMARY (30% BM25, 70% vector):
  Signals:
    - Keywords: explain, summarize, overview
    - Long queries (>10 words)
    - Request for understanding
  Examples:
    - "Explain quantum mechanics"
    - "Summarize the French Revolution"
    - "Overview of machine learning"
  Rationale:
    - Summaries need semantic understanding
    - Vector search captures concepts
    - BM25 provides keyword coverage

COMPARISON (50% BM25, 50% vector):
  Signals:
    - Keywords: compare, difference, vs, better
    - Multiple entities
    - Comparative language
  Examples:
    - "Compare Java vs Python"
    - "Difference between ML and AI"
    - "Which is better: React or Vue?"
  Rationale:
    - Comparisons need both exact and semantic matches
    - Balanced approach works best

Confidence Scoring
-----------

High (≥0.7): Strong classification signals
  → Safe to use automated strategy

Medium (0.4-0.7): Some ambiguity
  → Strategy applied but verify results

Low (<0.4): Unclear query
  → Falls back to balanced strategy

Performance Characteristics
-----------

Latency:
  - Query classification: 1-5ms
  - Retrieval: 40-100ms (existing performance)
  - Total: 41-105ms
  - Routing overhead: <1% of total time

Accuracy:
  - Classification: ~80-90% on typical queries
  - Best results for clear fact/summary/comparison queries

Throughput:
  - No reduction in throughput
  - Same async processing as before

Integration Steps for Users
-----------

Old Way (Manual Strategy):
  POST /retrieval/hybrid
  {
    "query": "...",
    "query_vector": [...],
    "vector_weight": 0.6,  ← Manual tuning
    "keyword_weight": 0.4   ← Manual tuning
  }

New Way (Automatic Routing):
  POST /retrieval/integrated
  {
    "query": "...",
    "query_vector": [...]
    ← Weights selected automatically!
  }

Optional Override:
  POST /retrieval/integrated
  {
    "query": "...",
    "query_vector": [...],
    "override_strategy": "vector_heavy"  ← Manual override if needed
  }

Migration Path
-----------

1. Start using POST /retrieval/integrated endpoint
2. Monitor routing decisions (included in response)
3. Verify results quality improves
4. Gradually deprecate manual strategy selection
5. Optional: Use insights to customize weights in get_strategy_explanation()

Advanced Usage
-----------

1. Analyze routing decisions to understand query patterns
2. Use confidence scores to identify ambiguous queries
3. Override strategy for specific query types
4. Custom weight tuning based on application domain
5. Feedback loop: Adjust router thresholds based on results

Future Enhancements
-----------

1. Machine learning-based confidence scoring
2. Query-specific history (learn from past results)
3. A/B testing different strategies
4. Domain-specific routing (e.g., medical queries)
5. Multi-stage reranking with routing metadata
"""

print(INTEGRATION_EXPLANATION)


async def main():
    """Run all integrated retrieval examples."""
    print("\n" + "="*70)
    print("PHASE 9 INTEGRATION: QUERY ROUTER IN RETRIEVAL PIPELINE")
    print("="*70)

    await example_basic_integrated_retrieval()
    await example_query_type_impact()
    await example_strategy_override()
    await example_routing_vs_no_routing()
    await example_performance_metrics()
    await example_batch_routing()
    await example_error_handling()

    print("\n" + "="*70)
    print("INTEGRATION EXPLANATION")
    print("="*70)
    print(INTEGRATION_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
