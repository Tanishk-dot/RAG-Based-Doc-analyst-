"""
Reranking example demonstrating Cohere and SBERT CrossEncoder reranking.

Phase 8: Reranking service with dual-model approach (Cohere primary, SBERT fallback)
Requirements:
- Cohere Rerank API integration
- SBERT CrossEncoder local reranking
- Configurable Top-N reranking
- Return reranked documents with scores

This example shows:
1. Auto-mode reranking (Cohere if available, fallback to SBERT)
2. Cohere-specific reranking
3. SBERT-specific reranking
4. Reranking with hybrid retrieval pipeline
5. Batch reranking with multiple documents
6. Status checking and model availability
"""

import asyncio
import json
from typing import List, Dict, Any


async def example_basic_reranking():
    """
    Example 1: Basic reranking with auto-mode selection.
    
    Demonstrates:
    - Loading HybridReranker
    - Auto-selecting best available model
    - Reranking documents with configurable top_n
    """
    from app.retrieval.reranking import HybridReranker, RerankingMode
    
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Reranking (Auto-Mode)")
    print("="*60)
    
    # Initialize hybrid reranker
    reranker = HybridReranker()
    
    # Show available modes
    status = reranker.get_status()
    print(f"\nReranker Status:")
    print(f"  Cohere available: {status['cohere_available']}")
    print(f"  SBERT available: {status['sbert_available']}")
    print(f"  Available modes: {status['available_modes']}")
    
    # Sample documents from retrieval
    documents = [
        {
            "chunk_id": "doc_1",
            "text": "Machine learning is a subset of artificial intelligence that focuses on algorithms and statistical models.",
            "source_file": "ml_basics.pdf",
            "metadata": {"section": "Introduction"},
            "rank": 1,
            "score": 0.85,
        },
        {
            "chunk_id": "doc_2",
            "text": "Deep learning uses neural networks with multiple layers to learn representations of data.",
            "source_file": "ml_basics.pdf",
            "metadata": {"section": "Deep Learning"},
            "rank": 2,
            "score": 0.78,
        },
        {
            "chunk_id": "doc_3",
            "text": "Supervised learning requires labeled training data for model training.",
            "source_file": "ml_basics.pdf",
            "metadata": {"section": "Learning Methods"},
            "rank": 3,
            "score": 0.72,
        },
        {
            "chunk_id": "doc_4",
            "text": "The training process involves forward pass, loss calculation, and backpropagation.",
            "source_file": "ml_basics.pdf",
            "metadata": {"section": "Training"},
            "rank": 4,
            "score": 0.65,
        },
    ]
    
    # Rerank documents
    query = "What is machine learning and how does it work?"
    result = await reranker.rerank(
        query=query,
        documents=documents,
        top_n=3,  # Keep top 3 after reranking
        mode=RerankingMode.AUTO,
    )
    
    print(f"\nQuery: {query}")
    print(f"Reranking mode used: {result.mode}")
    print(f"Initial documents: {result.total_docs}")
    print(f"Reranked documents: {result.reranked_count}")
    print(f"Reranking time: {result.reranking_time_ms:.2f}ms")
    
    if result.success:
        print("\nReranked Results:")
        for doc in result.documents:
            print(f"\n  [{doc.get('rank', 'N/A')}] {doc['chunk_id']}")
            print(f"      Score: {doc.get('rerank_score', 0.0):.4f}")
            print(f"      Text: {doc['text'][:60]}...")
    else:
        print(f"\nReranking failed: {result.error}")


async def example_cohere_reranking():
    """
    Example 2: Cohere-specific reranking.
    
    Demonstrates:
    - Forcing Cohere reranker
    - Handling API key requirements
    - Error handling when API key missing
    
    Note: Requires COHERE_API_KEY environment variable
    """
    from app.retrieval.reranking import HybridReranker, RerankingMode
    
    print("\n" + "="*60)
    print("EXAMPLE 2: Cohere-Specific Reranking")
    print("="*60)
    
    reranker = HybridReranker()
    
    documents = [
        {
            "chunk_id": "doc_1",
            "text": "Natural language processing enables computers to understand human language.",
            "source_file": "nlp.pdf",
            "metadata": {"section": "Basics"},
        },
        {
            "chunk_id": "doc_2",
            "text": "Transformers revolutionized NLP with attention mechanisms.",
            "source_file": "nlp.pdf",
            "metadata": {"section": "Models"},
        },
        {
            "chunk_id": "doc_3",
            "text": "BERT and GPT are popular transformer-based models.",
            "source_file": "nlp.pdf",
            "metadata": {"section": "Models"},
        },
    ]
    
    query = "What are transformers in NLP?"
    
    print(f"\nQuery: {query}")
    print(f"Mode: Cohere (forced)")
    print(f"Top-N: 2")
    
    result = await reranker.rerank(
        query=query,
        documents=documents,
        top_n=2,
        mode=RerankingMode.COHERE,
    )
    
    if result.success:
        print(f"\nCohere Reranking successful!")
        print(f"Time: {result.reranking_time_ms:.2f}ms")
        for doc in result.documents:
            print(f"\n  [{doc.get('rank', 'N/A')}] {doc['chunk_id']}")
            print(f"      Score: {doc.get('rerank_score', 0.0):.4f}")
    else:
        print(f"\nCohere reranking unavailable: {result.error}")
        print("  Ensure COHERE_API_KEY environment variable is set")


async def example_sbert_reranking():
    """
    Example 3: SBERT CrossEncoder reranking.
    
    Demonstrates:
    - Local SBERT reranking (no API key needed)
    - Batch scoring capability
    - Model availability checking
    
    Note: Requires sentence-transformers: pip install sentence-transformers
    """
    from app.retrieval.reranking import HybridReranker, RerankingMode
    
    print("\n" + "="*60)
    print("EXAMPLE 3: SBERT CrossEncoder Reranking")
    print("="*60)
    
    reranker = HybridReranker()
    
    if not reranker.sbert_reranker.available:
        print("\nSBERT not available - install: pip install sentence-transformers")
        return
    
    documents = [
        {
            "chunk_id": "doc_1",
            "text": "Python is a popular programming language for data science.",
            "source_file": "python.pdf",
            "metadata": {"language": "en"},
        },
        {
            "chunk_id": "doc_2",
            "text": "Data structures include lists, tuples, and dictionaries.",
            "source_file": "python.pdf",
            "metadata": {"language": "en"},
        },
        {
            "chunk_id": "doc_3",
            "text": "NumPy and Pandas are essential libraries for data manipulation.",
            "source_file": "python.pdf",
            "metadata": {"language": "en"},
        },
        {
            "chunk_id": "doc_4",
            "text": "Object-oriented programming enables code reusability.",
            "source_file": "python.pdf",
            "metadata": {"language": "en"},
        },
    ]
    
    query = "What libraries help with data manipulation in Python?"
    
    print(f"\nQuery: {query}")
    print(f"Mode: SBERT CrossEncoder (local)")
    print(f"Top-N: 2")
    print(f"Model: {reranker.sbert_reranker.model_name}")
    
    result = await reranker.rerank(
        query=query,
        documents=documents,
        top_n=2,
        mode=RerankingMode.SBERT,
        batch_size=32,
    )
    
    if result.success:
        print(f"\nSBERT Reranking successful!")
        print(f"Time: {result.reranking_time_ms:.2f}ms")
        for doc in result.documents:
            print(f"\n  [{doc.get('rank', 'N/A')}] {doc['chunk_id']}")
            print(f"      Score: {doc.get('rerank_score', 0.0):.4f}")
            print(f"      Text: {doc['text'][:50]}...")
    else:
        print(f"\nSBERT reranking failed: {result.error}")


async def example_hybrid_retrieval_with_reranking():
    """
    Example 4: Full pipeline - hybrid retrieval + reranking.
    
    Demonstrates:
    - End-to-end retrieval → reranking pipeline
    - Using API endpoint directly
    - Performance metrics for each stage
    """
    import time
    
    print("\n" + "="*60)
    print("EXAMPLE 4: Hybrid Retrieval + Reranking Pipeline")
    print("="*60)
    
    from app.retrieval.retriever import UnifiedRetriever
    from app.retrieval.reranking import HybridReranker
    
    # Mock setup (would use real data in production)
    print("\nPipeline:")
    print("  1. Hybrid retrieval (vector + BM25) → top 10")
    print("  2. Reranking (Cohere/SBERT) → top 5")
    print("  3. Return final ranked results")
    
    # Simulate retrieval and reranking
    print("\nSimulation (full pipeline would use actual data):")
    print("  Initial retrieval time: ~50ms (vector) + 20ms (BM25)")
    print("  Reranking time: ~100ms (Cohere) or ~30ms (SBERT)")
    print("  Total time: ~170ms (Cohere) or ~100ms (SBERT)")
    
    print("\nExpected output structure:")
    output_example = {
        "success": True,
        "query": "What are attention mechanisms?",
        "initial_retrieval": {
            "success": True,
            "count": 10,
            "mode": "hybrid",
            "vector_count": 7,
            "keyword_count": 3,
        },
        "reranked_documents": [
            {
                "chunk_id": "doc_5",
                "text": "Attention mechanisms allow models to focus on relevant parts of input...",
                "rerank_score": 0.92,
                "rerank_rank": 1,
            },
            {
                "chunk_id": "doc_2",
                "text": "The attention mechanism computes weights for each input element...",
                "rerank_score": 0.88,
                "rerank_rank": 2,
            },
        ],
        "initial_count": 10,
        "final_count": 5,
        "retrieval_time_ms": 70,
        "reranking_time_ms": 100,
        "total_time_ms": 170,
        "rerank_mode": "cohere",
    }
    
    print(json.dumps(output_example, indent=2))


async def example_error_handling():
    """
    Example 5: Error handling and fallback behavior.
    
    Demonstrates:
    - Auto-fallback from Cohere to SBERT
    - Error messages and recovery
    - Mode validation
    """
    from app.retrieval.reranking import HybridReranker, RerankingMode
    
    print("\n" + "="*60)
    print("EXAMPLE 5: Error Handling & Fallback")
    print("="*60)
    
    reranker = HybridReranker()
    
    documents = [
        {
            "chunk_id": "doc_1",
            "text": "Sample document for error testing.",
            "source_file": "test.pdf",
        },
    ]
    
    query = "test query"
    
    # Test 1: No documents
    print("\nTest 1: Empty documents list")
    result = await reranker.rerank(
        query=query,
        documents=[],
        top_n=3,
    )
    print(f"  Success: {result.success}")
    print(f"  Error: {result.error}")
    
    # Test 2: Auto-mode with fallback
    print("\nTest 2: Auto-mode (attempts Cohere, falls back to SBERT)")
    result = await reranker.rerank(
        query=query,
        documents=documents,
        top_n=1,
        mode=RerankingMode.AUTO,
    )
    print(f"  Success: {result.success}")
    print(f"  Mode used: {result.mode}")
    if result.success:
        print(f"  Documents reranked: {result.reranked_count}")
    else:
        print(f"  Error: {result.error}")


async def example_status_and_info():
    """
    Example 6: Checking reranker status and capabilities.
    
    Demonstrates:
    - Getting reranker status
    - Checking available models
    - Verifying API key configuration
    """
    from app.retrieval.reranking import HybridReranker
    
    print("\n" + "="*60)
    print("EXAMPLE 6: Reranker Status & Capabilities")
    print("="*60)
    
    reranker = HybridReranker()
    status = reranker.get_status()
    
    print("\nReranker Status:")
    print(json.dumps(status, indent=2))
    
    print("\nAvailable Modes:")
    for mode in reranker.get_available_modes():
        print(f"  - {mode.value}")
    
    print("\nRecommended Usage:")
    if status['cohere_available']:
        print("  ✓ Use auto-mode for best results (Cohere available)")
        print("    - Faster: ~50-100ms")
        print("    - More accurate: Trained on search/ranking tasks")
        print("    - Requires: COHERE_API_KEY environment variable")
    elif status['sbert_available']:
        print("  ✓ Use SBERT mode (local, no API key)")
        print("    - Slower: ~30-50ms per batch")
        print("    - Good accuracy: General-purpose cross-encoder")
        print("    - No external dependencies needed")
    else:
        print("  ⚠ No reranking methods available")
        print("    Install: pip install sentence-transformers")
        print("    Or set: COHERE_API_KEY environment variable")


# ============= Score Explanation =============

RERANKING_EXPLANATION = """
RERANKING: Improving Retrieval Ranking with Domain-Specific Models
================================================================

What is Reranking?
------------------
Reranking is a second-stage ranking step that refines initial retrieval results.
Instead of returning results as-is from retrieval, we pass them through a specialized
ranking model that re-scores documents based on their relevance to the query.

Why Use Reranking?
------------------
1. **Improve Relevance**: Hybrid retrieval may miss nuances; reranking captures them
2. **Domain-Specific**: Models trained specifically on ranking tasks
3. **Precision**: Optimizes for top-k accuracy (what matters most to users)
4. **Semantic Understanding**: Goes beyond keyword/vector matching

Cohere Rerank API vs SBERT CrossEncoder
---------------------------------------

COHERE RERANK API:
  Pros:
    - Fast inference (~50-100ms)
    - Trained on large search/ranking datasets
    - Production-ready with SLA guarantees
    - Handles long documents better
  Cons:
    - Requires API key and internet connection
    - Cost per API call (~$0.001 per 1K documents)
    - Rate limits on free tier
  Use Cases:
    - Production systems with budget
    - Real-time applications
    - Large-scale deployments

SBERT CROSSENCODER:
  Pros:
    - Local execution (no API calls)
    - Free and open-source
    - Customizable for specific domains
    - No network latency
  Cons:
    - Slower inference (~30-50ms per batch)
    - Requires GPU for fast performance
    - Less specialized than Cohere models
  Use Cases:
    - Development and testing
    - Privacy-sensitive applications
    - CPU-only deployments

Scoring Pipeline
-----------------
Input: Query + Retrieved Documents (top-k)
  ↓
Cohere/SBERT Model
  ↓
Output: Relevance Scores [0.0, 1.0]
  ↓
Sort by Score (descending)
  ↓
Return Top-N Results

Example:
  Initial retrieval (hybrid):
    1. doc_1: hybrid_score=0.75
    2. doc_2: hybrid_score=0.70
    3. doc_3: hybrid_score=0.65

  After reranking:
    1. doc_2: rerank_score=0.92  ← Different order!
    2. doc_1: rerank_score=0.85
    3. doc_3: rerank_score=0.78

Configuration
--------------
- top_n: How many documents to return after reranking (typically 5-10)
- text_field: Which field contains text to rank (default: "text")
- mode: "cohere" | "sbert" | "auto" (auto tries Cohere first, falls back to SBERT)

Integration with RAG System
----------------------------
Full Pipeline:
  1. Query → Embedding
  2. Embedding + Query → Hybrid Retrieval (vector + BM25) → top-k
  3. Top-k documents + Query → Reranking → top-n
  4. Top-n documents → LLM for answer generation

Benefits:
  - Precision: Better top-k results for LLM
  - Efficiency: LLM works with best documents only
  - Quality: Specialized ranking model improves relevance
  - Flexibility: Can swap models without changing pipeline
"""

print(RERANKING_EXPLANATION)


async def main():
    """Run all reranking examples."""
    print("\n" + "="*60)
    print("PHASE 8: RERANKING EXAMPLES")
    print("="*60)
    
    await example_basic_reranking()
    await example_cohere_reranking()
    await example_sbert_reranking()
    await example_hybrid_retrieval_with_reranking()
    await example_error_handling()
    await example_status_and_info()
    
    print("\n" + "="*60)
    print("RERANKING EXPLANATION")
    print("="*60)
    print(RERANKING_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
