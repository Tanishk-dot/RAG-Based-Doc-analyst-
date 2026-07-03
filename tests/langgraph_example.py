"""
LangGraph RAG Workflow examples.

Demonstrates:
1. Basic workflow execution
2. Workflow state inspection
3. Performance metrics per stage
4. Error handling and recovery
5. Batch processing with workflows
6. Result analysis
7. Pipeline visualization
"""

import asyncio
import json
import time
from typing import List, Dict, Any
from tabulate import tabulate


async def example_basic_workflow_execution():
    """
    Example 1: Execute complete RAG workflow.

    Demonstrates:
    - Full pipeline: Router → Retrieval → Reranking → LLM → Citations
    - Query input and result collection
    - Basic output formatting
    """
    from app.workflows import RAGWorkflow

    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Workflow Execution")
    print("="*70)

    workflow = RAGWorkflow()

    query = "Who invented the World Wide Web?"
    query_vector = [0.1] * 1024

    print(f"\nQuery: {query}")
    print(f"Starting workflow...\n")

    # Execute workflow
    result = await workflow.run(
        query=query,
        query_vector=query_vector,
        top_k=10,
        collection_name="documents",
    )

    # Display results
    print("--- Query Routing ---")
    print(f"Query Type:        {result.get('query_type')}")
    print(f"Strategy:          {result.get('strategy')}")
    print(f"Confidence:        {result.get('routing_confidence'):.0%}")

    print("\n--- Retrieval Results ---")
    print(f"Retrieved:         {result.get('retrieval_count')} documents")
    print(f"From Vector:       {result.get('vector_count')}")
    print(f"From Keyword:      {result.get('keyword_count')}")

    print("\n--- Reranking Results ---")
    print(f"After Reranking:   {result.get('reranked_count')} documents")

    print("\n--- LLM Response ---")
    response = result.get('llm_response', 'No response')
    print(f"{response[:150]}...")

    print("\n--- Citations ---")
    citations = result.get('citations', [])
    print(f"Citation Count:    {len(citations)}")
    for i, cite in enumerate(citations, 1):
        print(f"  [{i}] {cite.get('source_file')} - {cite.get('text')[:50]}...")

    print("\n--- Execution Summary ---")
    summary = workflow.get_summary(result)
    print(json.dumps(summary, indent=2))


async def example_workflow_state_inspection():
    """
    Example 2: Inspect complete workflow state.

    Demonstrates:
    - Access all state fields at each stage
    - Understanding state structure
    - Data flow through pipeline
    """
    from app.workflows import RAGWorkflow

    print("\n" + "="*70)
    print("EXAMPLE 2: Workflow State Inspection")
    print("="*70)

    workflow = RAGWorkflow()

    query = "What is machine learning?"
    query_vector = [0.1] * 1024

    print(f"\nQuery: {query}\n")

    result = await workflow.run(
        query=query,
        query_vector=query_vector,
        top_k=5,
    )

    # Display state structure
    print("State Fields Available:")
    sections = {
        "Input": ["query", "query_vector", "top_k", "collection_name"],
        "Routing": ["query_type", "strategy", "routing_confidence", "bm25_weight", "vector_weight"],
        "Retrieval": ["retrieval_count", "retrieval_time_ms", "vector_count", "keyword_count"],
        "Reranking": ["reranked_count", "reranking_time_ms", "rerank_mode"],
        "LLM": ["llm_response", "llm_time_ms", "llm_model"],
        "Citations": ["citations", "citation_time_ms"],
        "Metadata": ["workflow_start_time", "workflow_end_time", "workflow_total_time_ms"],
    }

    for section, fields in sections.items():
        print(f"\n{section}:")
        for field in fields:
            value = result.get(field)
            if isinstance(value, float):
                print(f"  {field:25} {value:.4f}")
            elif isinstance(value, list) and len(str(value)) > 60:
                print(f"  {field:25} [list of {len(value)} items]")
            else:
                print(f"  {field:25} {str(value)[:50]}")


async def example_performance_analysis():
    """
    Example 3: Analyze performance across pipeline stages.

    Demonstrates:
    - Per-stage timing breakdown
    - Bottleneck identification
    - Overall latency analysis
    """
    from app.workflows import RAGWorkflow

    print("\n" + "="*70)
    print("EXAMPLE 3: Performance Analysis")
    print("="*70)

    workflow = RAGWorkflow()

    query = "Explain quantum computing"
    query_vector = [0.1] * 1024

    print(f"\nQuery: {query}\n")

    start = time.time()
    result = await workflow.run(
        query=query,
        query_vector=query_vector,
        top_k=10,
    )
    total_time = (time.time() - start) * 1000

    # Extract timing
    timing_data = [
        ["Query Routing", f"{result.get('routing_time_ms', 0):.2f}ms"],
        ["Hybrid Retrieval", f"{result.get('retrieval_time_ms', 0):.2f}ms"],
        ["Reranking", f"{result.get('reranking_time_ms', 0):.2f}ms"],
        ["LLM Response", f"{result.get('llm_time_ms', 0):.2f}ms"],
        ["Citation Generation", f"{result.get('citation_time_ms', 0):.2f}ms"],
        ["─" * 20, "─" * 10],
        ["Total Workflow", f"{result.get('workflow_total_time_ms', 0):.2f}ms"],
    ]

    print("Timing Breakdown:")
    print(tabulate(timing_data, tablefmt="grid"))

    # Calculate percentages
    total_ms = result.get('workflow_total_time_ms', 1)
    print("\nPercentage Breakdown:")
    stages = [
        ("Router", result.get('routing_time_ms', 0)),
        ("Retrieval", result.get('retrieval_time_ms', 0)),
        ("Reranking", result.get('reranking_time_ms', 0)),
        ("LLM", result.get('llm_time_ms', 0)),
        ("Citations", result.get('citation_time_ms', 0)),
    ]

    for stage, time_ms in stages:
        pct = (time_ms / total_ms * 100) if total_ms > 0 else 0
        bar = "█" * int(pct / 2) + "░" * (50 - int(pct / 2))
        print(f"  {stage:15} {pct:5.1f}% {bar}")

    print(f"\nOptimal for: {result.get('strategy')} strategy")
    print(f"Query type: {result.get('query_type')}")


async def example_error_handling():
    """
    Example 4: Error handling in workflow.

    Demonstrates:
    - Graceful error recovery
    - Error reporting
    - Fallback behavior
    """
    from app.workflows import RAGWorkflow

    print("\n" + "="*70)
    print("EXAMPLE 4: Error Handling & Recovery")
    print("="*70)

    workflow = RAGWorkflow()

    test_cases = [
        ("", "Empty query"),
        ("   ", "Whitespace query"),
        (None, "None query"),
    ]

    print("\nError Handling Scenarios:\n")

    for query, description in test_cases:
        try:
            query_vector = [0.1] * 1024

            result = await workflow.run(
                query=query or "fallback",
                query_vector=query_vector,
                top_k=5,
            )

            has_error = result.get('error')
            error_node = result.get('error_node')

            print(f"Test: {description}")
            print(f"  Status: {'✗ Error' if has_error else '✓ Success'}")
            if has_error:
                print(f"  Error Node: {error_node}")
                print(f"  Message: {result.get('error')}")
            else:
                print(f"  Type: {result.get('query_type')}")
                print(f"  Retrieved: {result.get('retrieval_count')} docs")
            print()

        except Exception as e:
            print(f"Test: {description}")
            print(f"  Exception: {str(e)}\n")


async def example_batch_workflow_execution():
    """
    Example 5: Batch process multiple queries.

    Demonstrates:
    - Parallel query processing
    - Aggregate statistics
    - Comparative analysis
    """
    from app.workflows import RAGWorkflow

    print("\n" + "="*70)
    print("EXAMPLE 5: Batch Workflow Execution")
    print("="*70)

    workflow = RAGWorkflow()
    query_vector = [0.1] * 1024

    queries = [
        "What is artificial intelligence?",
        "How does machine learning work?",
        "Explain neural networks",
        "What is deep learning?",
        "Compare supervised and unsupervised learning",
    ]

    print(f"\nProcessing {len(queries)} queries...\n")

    results = []
    type_distribution = {}
    strategy_distribution = {}

    for i, query in enumerate(queries, 1):
        print(f"[{i}] Processing: {query[:40]}...")

        result = await workflow.run(
            query=query,
            query_vector=query_vector,
            top_k=5,
        )

        results.append(result)

        # Track distributions
        qtype = result.get('query_type', 'unknown')
        strategy = result.get('strategy', 'unknown')

        type_distribution[qtype] = type_distribution.get(qtype, 0) + 1
        strategy_distribution[strategy] = strategy_distribution.get(strategy, 0) + 1

    print("\n--- Batch Results Summary ---")

    # Query type distribution
    print("\nQuery Type Distribution:")
    for qtype, count in sorted(type_distribution.items()):
        pct = (count / len(queries)) * 100
        print(f"  {qtype:20} {count:2} queries ({pct:5.1f}%)")

    # Strategy distribution
    print("\nStrategy Distribution:")
    for strategy, count in sorted(strategy_distribution.items()):
        pct = (count / len(queries)) * 100
        print(f"  {strategy:20} {count:2} queries ({pct:5.1f}%)")

    # Performance summary
    print("\nPerformance Summary:")
    total_time = sum(r.get('workflow_total_time_ms', 0) for r in results)
    avg_time = total_time / len(results)
    total_docs = sum(r.get('retrieval_count', 0) for r in results)
    total_reranked = sum(r.get('reranked_count', 0) for r in results)

    print(f"  Total time:        {total_time:.2f}ms")
    print(f"  Average per query: {avg_time:.2f}ms")
    print(f"  Total retrieved:   {total_docs} documents")
    print(f"  Total reranked:    {total_reranked} documents")
    print(f"  Avg reranked:      {total_reranked/len(queries):.1f} per query")


async def example_workflow_result_analysis():
    """
    Example 6: Analyze and extract workflow results.

    Demonstrates:
    - Accessing specific result fields
    - Data transformation
    - Result validation
    """
    from app.workflows import RAGWorkflow

    print("\n" + "="*70)
    print("EXAMPLE 6: Workflow Result Analysis")
    print("="*70)

    workflow = RAGWorkflow()

    query = "What is reinforcement learning?"
    query_vector = [0.1] * 1024

    print(f"\nQuery: {query}\n")

    result = await workflow.run(
        query=query,
        query_vector=query_vector,
        top_k=10,
    )

    # Extract and analyze
    print("--- Input Analysis ---")
    print(f"Query:          {result.get('query')}")
    print(f"Collection:     {result.get('collection_name', 'default')}")
    print(f"Requested top-k: {result.get('top_k', 10)}")

    print("\n--- Routing Decision Analysis ---")
    print(f"Query Type:     {result.get('query_type')}")
    print(f"Strategy:       {result.get('strategy')}")
    print(f"Confidence:     {result.get('routing_confidence'):.0%}")
    print(f"Reasoning:      {result.get('routing_reasoning', 'N/A')}")
    print(f"Weights:        BM25={result.get('bm25_weight'):.0%}, Vector={result.get('vector_weight'):.0%}")

    print("\n--- Retrieval Analysis ---")
    print(f"Retrieved:      {result.get('retrieval_count')} documents")
    print(f"Vector matches: {result.get('vector_count')}")
    print(f"Keyword matches:{result.get('keyword_count')}")

    print("\n--- Reranking Analysis ---")
    print(f"After reranking: {result.get('reranked_count')} documents")
    print(f"Reranking mode:  {result.get('rerank_mode', 'unknown')}")

    if result.get('reranked_results'):
        print("\nTop Reranked Documents:")
        for i, doc in enumerate(result.get('reranked_results', [])[:3], 1):
            print(f"  [{i}] {doc.get('source_file', 'Unknown')}")
            print(f"      Score: {doc.get('rerank_score', 0):.4f}")
            print(f"      Text: {doc.get('text', '')[:60]}...")

    print("\n--- LLM Response Analysis ---")
    response = result.get('llm_response', '')
    print(f"Response length: {len(response)} characters")
    print(f"Response: {response[:100]}...")

    print("\n--- Citations Analysis ---")
    citations = result.get('citations', [])
    print(f"Citation count: {len(citations)}")
    for cite in citations[:3]:
        print(f"  [{cite.get('id')}] {cite.get('source_file')}")
        print(f"       Text: {cite.get('text', '')[:50]}...")


async def example_pipeline_visualization():
    """
    Example 7: Visualize pipeline flow and state.

    Demonstrates:
    - Pipeline structure
    - State flow through nodes
    - Data transformations
    """
    from app.workflows import RAGWorkflow

    print("\n" + "="*70)
    print("EXAMPLE 7: Pipeline Visualization")
    print("="*70)

    workflow = RAGWorkflow()

    query = "What is natural language processing?"
    query_vector = [0.1] * 1024

    print("\nWorkflow Pipeline Architecture:\n")
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │ Input: Query + Embedding                                    │")
    print("  └──────────────────────────┬──────────────────────────────────┘")
    print("                             │")
    print("                             ▼")
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │ Query Router: Classify & Route                              │")
    print("  │ → Query Type: FACT_SEARCH | SUMMARY | COMPARISON            │")
    print("  │ → Strategy: BM25_HEAVY | VECTOR_HEAVY | BALANCED            │")
    print("  │ → Confidence: [0.0 - 1.0]                                   │")
    print("  └──────────────────────────┬──────────────────────────────────┘")
    print("                             │")
    print("                             ▼")
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │ Hybrid Retrieval: BM25 + Vector Search                      │")
    print("  │ → BM25 Search: Keyword matching                             │")
    print("  │ → Vector Search: Semantic similarity                        │")
    print("  │ → Fusion: Weighted combination                              │")
    print("  │ → Output: Top-K documents with scores                       │")
    print("  └──────────────────────────┬──────────────────────────────────┘")
    print("                             │")
    print("                             ▼")
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │ Reranking: Optimize Document Order                          │")
    print("  │ → Primary: Cohere Rerank API                                │")
    print("  │ → Fallback: SBERT CrossEncoder                              │")
    print("  │ → Output: Reranked top-N documents                          │")
    print("  └──────────────────────────┬──────────────────────────────────┘")
    print("                             │")
    print("                             ▼")
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │ LLM Generation: Answer Synthesis                            │")
    print("  │ → Input: Query + Reranked documents                         │")
    print("  │ → Model: Claude/GPT/Llama                                   │")
    print("  │ → Output: Generated answer text                             │")
    print("  └──────────────────────────┬──────────────────────────────────┘")
    print("                             │")
    print("                             ▼")
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │ Citation Generator: Create References                       │")
    print("  │ → Extract source documents                                  │")
    print("  │ → Create citations with scores                              │")
    print("  │ → Output: Structured citation list                          │")
    print("  └──────────────────────────┬──────────────────────────────────┘")
    print("                             │")
    print("                             ▼")
    print("  ┌─────────────────────────────────────────────────────────────┐")
    print("  │ Output: Complete Answer + Citations                         │")
    print("  └─────────────────────────────────────────────────────────────┘")

    print("\n\nExecuting workflow to show state transformations...\n")

    result = await workflow.run(
        query=query,
        query_vector=query_vector,
        top_k=5,
    )

    print("State Transformations Through Pipeline:\n")

    transformations = [
        ("Input", f"Query: '{query[:30]}...'"),
        ("→ Router", f"Type={result.get('query_type')}, Strategy={result.get('strategy')}"),
        ("→ Retrieval", f"Retrieved={result.get('retrieval_count')} docs"),
        ("→ Reranking", f"Reranked={result.get('reranked_count')} docs"),
        ("→ LLM", "Generated answer"),
        ("→ Citations", f"Created {len(result.get('citations', []))} citations"),
    ]

    for step, state_desc in transformations:
        print(f"  {step:15} {state_desc}")


WORKFLOW_EXPLANATION = """
LANGGRAPH RAG WORKFLOW
======================

Overview
--------
LangGraph provides a structured way to orchestrate complex multi-stage pipelines
using typed graph states, node functions, and deterministic edges. Our RAG workflow
implements the complete retrieval-augmented generation pipeline as a state graph.

Key Concepts
-----------

1. Typed Graph State (WorkflowState)
   - Single source of truth for all pipeline data
   - Type-safe using TypedDict
   - Fields for each stage: routing, retrieval, reranking, llm, citations
   - Preserves all metadata for analysis and debugging

2. Node Functions
   - Async functions that process state
   - Pure functions: input state → output state
   - Stateless and composable
   - Can be run in parallel (future enhancement)

3. Graph Edges
   - Deterministic connections between nodes
   - Linear pipeline in current implementation
   - Can be extended with conditional routing

4. Compiled Graph
   - Optimized executable form of the graph
   - Handles state transitions automatically
   - Provides introspection capabilities

Pipeline Stages
-----------

Stage 1: Query Router
  Input:  Raw query string
  Output: Query classification + strategy weights
  Function: query_router_node()
  Time: 1-5ms
  
  Example:
    Input: "Who invented Python?"
    → Query Type: FACT_SEARCH
    → Strategy: BM25_HEAVY (70% keyword, 30% semantic)
    → Confidence: 0.95 (95% confidence in classification)

Stage 2: Hybrid Retrieval
  Input:  Query + embedding + routing weights
  Output: Top-K documents with multiple scores
  Function: retrieval_node()
  Time: 40-80ms
  
  Combines:
    - BM25 search: High precision keyword matching
    - Vector search: Semantic similarity search
    - Score fusion: Weighted combination using routed weights
    
  Example:
    Input: Query + Embedding + Weights (70% BM25, 30% vector)
    → BM25 results: [doc1, doc2, doc3, ...]
    → Vector results: [docA, docB, docC, ...]
    → Fused & ranked: [top-10 combined results]

Stage 3: Reranking
  Input:  Query + retrieved documents
  Output: Reranked documents optimized for relevance
  Function: reranking_node()
  Time: 30-50ms
  
  Primary: Cohere Rerank API (ML-based relevance scoring)
  Fallback: SBERT CrossEncoder (local model)
  
  Example:
    Input: [doc1, doc2, doc3, doc4, doc5] (initial ranking)
    → Rerank using semantic relevance to query
    → Output: [doc3, doc1, doc5, doc2, doc4] (optimized ranking)

Stage 4: LLM Answer Generation
  Input:  Query + top reranked documents
  Output: Generated answer text
  Function: llm_node()
  Time: 500ms - 5s (varies by model size)
  
  Process:
    1. Format context from reranked documents
    2. Create prompt: "Q: [query]\nContext: [docs]\nA:"
    3. Call LLM (Claude, GPT, Llama, etc.)
    4. Extract answer text
  
  Example:
    Input: Query="What is NLP?" + Top documents
    → LLM processes with documents as context
    → Output: Generated answer paragraph

Stage 5: Citation Generator
  Input:  Reranked documents (source for answer)
  Output: Structured citations with metadata
  Function: citation_generator_node()
  Time: 1-3ms
  
  For each reranked document:
    - Extract source file name
    - Track relevance score
    - Store document excerpt
    - Include metadata
  
  Example:
    Input: [doc1(score=0.95), doc2(score=0.87), doc3(score=0.76)]
    → Citations:
       [1] document.pdf (score: 0.95)
           "Excerpt from document..."
       [2] research_paper.md (score: 0.87)
           "Excerpt from paper..."

State Flow Example
-----------

Query: "What is machine learning?"

Step 1 - Router:
  state.query_type = "SUMMARY"
  state.strategy = "VECTOR_HEAVY"  (30% BM25, 70% vector)
  state.routing_confidence = 0.88

Step 2 - Retrieval:
  state.retrieval_results = [
    {chunk_id: "doc1_chunk5", score: 0.92, text: "..."},
    {chunk_id: "doc2_chunk3", score: 0.85, text: "..."},
    ...
  ]
  state.retrieval_count = 10

Step 3 - Reranking:
  state.reranked_results = [
    {chunk_id: "doc1_chunk5", rerank_score: 0.96},
    {chunk_id: "doc2_chunk3", rerank_score: 0.87},
    ...
  ]
  state.reranked_count = 5

Step 4 - LLM:
  state.llm_response = "Machine learning is a subset of AI..."

Step 5 - Citations:
  state.citations = [
    {id: 1, source: "ml_guide.md", score: 0.96},
    {id: 2, source: "ai_overview.pdf", score: 0.87},
    ...
  ]

Final Output
-----------

{
  "query": "What is machine learning?",
  "query_type": "summary",
  "strategy": "vector_heavy",
  "answer": "Machine learning is...",
  "citations": [
    {id: 1, source: "ml_guide.md", ...},
    {id: 2, source: "ai_overview.pdf", ...}
  ],
  "metadata": {
    "routing_time_ms": 2.1,
    "retrieval_time_ms": 45.3,
    "reranking_time_ms": 28.7,
    "llm_time_ms": 1250.0,
    "total_time_ms": 1326.1
  }
}

Benefits of LangGraph Approach
-----------

1. Composability: Easy to add/modify stages
2. Type Safety: TypedDict enforces structure
3. Observability: Complete state at each step
4. Testability: Each node can be tested independently
5. Scalability: Nodes can be parallelized
6. Extensibility: Easy to add conditional routing
7. Debugging: Full state history for analysis
8. Reproducibility: Deterministic execution

Future Enhancements
-----------

1. Conditional Routing: Different paths based on query type
2. Parallel Execution: Process BM25 and vector search simultaneously
3. Feedback Loops: Learn from user feedback to improve routing
4. Caching: Cache frequently asked questions
5. Streaming: Stream LLM response chunks
6. A/B Testing: Compare different strategies
7. Custom Nodes: Domain-specific processing nodes
8. State Persistence: Save/load workflow states

Usage Pattern
-----------

# Initialize workflow
workflow = RAGWorkflow()

# Run query
result = await workflow.run(
    query="Your question?",
    query_vector=[0.1, 0.2, ...],  # 1024D embedding
    top_k=10,
    collection_name="documents"
)

# Access results
answer = result["llm_response"]
citations = result["citations"]
metrics = {
    "total_time_ms": result["workflow_total_time_ms"],
    "routing_time_ms": result["routing_time_ms"],
    "retrieval_time_ms": result["retrieval_time_ms"],
}

# Get summary
summary = workflow.get_summary(result)
print(json.dumps(summary, indent=2))
"""

print(WORKFLOW_EXPLANATION)


async def main():
    """Run all workflow examples."""
    print("\n" + "="*70)
    print("LANGGRAPH RAG WORKFLOW EXAMPLES")
    print("="*70)

    await example_basic_workflow_execution()
    await example_workflow_state_inspection()
    await example_performance_analysis()
    await example_error_handling()
    await example_batch_workflow_execution()
    await example_workflow_result_analysis()
    await example_pipeline_visualization()

    print("\n" + "="*70)
    print("WORKFLOW EXPLANATION")
    print("="*70)
    print(WORKFLOW_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
