"""
Context verification examples.

Demonstrates:
1. Basic context verification
2. Multi-factor confidence scoring
3. Verification edge cases
4. Threshold behavior
5. Batch verification
6. Confidence analysis
7. Integration with LLM workflow
"""

import asyncio
import json
from typing import List, Dict, Any


async def example_basic_context_verification():
    """
    Example 1: Basic context verification.

    Demonstrates:
    - Verifying if context is sufficient
    - Computing confidence scores
    - Determining if LLM should answer
    """
    from app.retrieval.context_verifier import ContextVerifier, should_answer

    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Context Verification")
    print("="*70)

    verifier = ContextVerifier(overall_threshold=0.5)

    # Simulate retrieved chunks
    retrieved_chunks = [
        {
            "chunk_id": "doc1_chunk5",
            "source_file": "machine_learning_guide.pdf",
            "page_number": 15,
            "text": "Machine learning is a subset of artificial intelligence that enables computers to learn from data.",
            "vector_score": 0.92,
        },
        {
            "chunk_id": "doc2_chunk3",
            "source_file": "ai_fundamentals.pdf",
            "page_number": 8,
            "text": "AI systems can process information and make decisions based on patterns.",
            "vector_score": 0.87,
        },
        {
            "chunk_id": "doc1_chunk6",
            "source_file": "machine_learning_guide.pdf",
            "page_number": 20,
            "text": "Deep learning uses neural networks with multiple layers.",
            "vector_score": 0.78,
        },
    ]

    query = "What is machine learning and how does it relate to AI?"

    print(f"\nQuery: {query}")
    print(f"Retrieved chunks: {len(retrieved_chunks)}\n")

    result = await verifier.verify_context(
        query=query,
        retrieved_chunks=retrieved_chunks,
    )

    print(f"Verification Result:")
    print(f"  Status:          {'✓ VERIFIED' if result.verified else '✗ NOT VERIFIED'}")
    print(f"  Confidence:      {result.confidence_scores.overall_confidence:.0%}")
    print(f"  Confidence Level: {result.confidence_level.value.upper()}")
    print(f"\nConfidence Breakdown:")
    print(f"  Similarity:      {result.confidence_scores.similarity_confidence:.0%}")
    print(f"  Reranking:       {result.confidence_scores.reranking_confidence:.0%}")
    print(f"  Coverage:        {result.confidence_scores.coverage_confidence:.0%}")

    # Check if LLM should answer
    should_gen_answer, message = should_answer(result)
    print(f"\n{message}")

    print(f"\n--- Reasoning ---")
    print(result.reasoning)

    print(f"\n--- Recommendations ---")
    for i, rec in enumerate(result.recommendations, 1):
        print(f"  [{i}] {rec}")


async def example_multi_factor_scoring():
    """
    Example 2: Multi-factor confidence scoring.

    Demonstrates:
    - How similarity, reranking, and coverage combine
    - Different confidence component weights
    - Individual score contributions
    """
    from app.retrieval.context_verifier import ContextVerifier

    print("\n" + "="*70)
    print("EXAMPLE 2: Multi-Factor Confidence Scoring")
    print("="*70)

    verifier = ContextVerifier()

    # Case 1: Strong similarity, good coverage
    case1_chunks = [
        {
            "chunk_id": "c1",
            "source_file": "doc1.pdf",
            "page_number": 5,
            "text": "High quality content...",
            "vector_score": 0.95,
            "rerank_score": 0.88,
        },
        {
            "chunk_id": "c2",
            "source_file": "doc2.pdf",
            "page_number": 3,
            "text": "Relevant content...",
            "vector_score": 0.92,
            "rerank_score": 0.85,
        },
    ]

    # Case 2: Weak similarity, poor coverage
    case2_chunks = [
        {
            "chunk_id": "c3",
            "source_file": "doc3.pdf",
            "page_number": 10,
            "text": "Marginal content...",
            "vector_score": 0.45,
        },
    ]

    # Case 3: Mixed quality
    case3_chunks = [
        {
            "chunk_id": "c4",
            "source_file": "doc1.pdf",
            "page_number": 8,
            "text": "Good content...",
            "vector_score": 0.80,
            "rerank_score": 0.75,
        },
        {
            "chunk_id": "c5",
            "source_file": "doc2.pdf",
            "page_number": 12,
            "text": "Weak content...",
            "vector_score": 0.35,
        },
    ]

    cases = [
        ("Strong Context", case1_chunks),
        ("Weak Context", case2_chunks),
        ("Mixed Context", case3_chunks),
    ]

    print("\nComparing Different Context Scenarios:\n")

    for case_name, chunks in cases:
        result = await verifier.verify_context(
            query="Test query",
            retrieved_chunks=chunks,
        )

        print(f"{case_name}:")
        print(f"  Documents:        {result.coverage_metrics.retrieved_count}")
        print(f"  Avg Similarity:    {result.similarity_metrics.mean_similarity:.2f}")
        print(f"  Avg Rerank Score:  {result.reranking_metrics.mean_rerank_score:.2f}")

        scores = result.confidence_scores
        bar_sim = "█" * int(scores.similarity_confidence * 20)
        bar_rerank = "█" * int(scores.reranking_confidence * 20)
        bar_cover = "█" * int(scores.coverage_confidence * 20)

        print(f"  Similarity Conf:   {bar_sim:20} {scores.similarity_confidence:.0%}")
        print(f"  Reranking Conf:    {bar_rerank:20} {scores.reranking_confidence:.0%}")
        print(f"  Coverage Conf:     {bar_cover:20} {scores.coverage_confidence:.0%}")

        bar_overall = "█" * int(scores.overall_confidence * 20)
        print(f"  Overall Conf:      {bar_overall:20} {scores.overall_confidence:.0%}")

        status = "✓ VERIFIED" if result.verified else "✗ NOT VERIFIED"
        print(f"  Status:            {status}")
        print()


async def example_verification_edge_cases():
    """
    Example 3: Verification edge cases.

    Demonstrates:
    - Empty retrieval
    - Single document
    - Low quality matches
    - Mixed quality documents
    """
    from app.retrieval.context_verifier import ContextVerifier, should_answer

    print("\n" + "="*70)
    print("EXAMPLE 3: Verification Edge Cases")
    print("="*70)

    verifier = ContextVerifier()

    test_cases = [
        ("Empty Retrieval", []),
        (
            "Single Low-Quality Document",
            [
                {
                    "chunk_id": "doc1",
                    "source_file": "doc.pdf",
                    "page_number": 1,
                    "text": "Barely related content...",
                    "vector_score": 0.35,
                }
            ],
        ),
        (
            "Multiple Low-Quality Documents",
            [
                {
                    "chunk_id": "doc1",
                    "source_file": "a.pdf",
                    "page_number": 5,
                    "text": "Weak content...",
                    "vector_score": 0.40,
                },
                {
                    "chunk_id": "doc2",
                    "source_file": "b.pdf",
                    "page_number": 3,
                    "text": "Poor content...",
                    "vector_score": 0.38,
                },
            ],
        ),
        (
            "Single High-Quality Document",
            [
                {
                    "chunk_id": "doc1",
                    "source_file": "excellent.pdf",
                    "page_number": 25,
                    "text": "Highly relevant and detailed information about the topic.",
                    "vector_score": 0.95,
                    "rerank_score": 0.92,
                }
            ],
        ),
    ]

    print("\nEdge Case Analysis:\n")

    for case_name, chunks in test_cases:
        result = await verifier.verify_context(
            query="Test query",
            retrieved_chunks=chunks,
        )

        should_gen, message = should_answer(result)

        print(f"{case_name}:")
        print(f"  Docs Retrieved:    {result.coverage_metrics.retrieved_count}")
        print(f"  Confidence:        {result.confidence_scores.overall_confidence:.0%}")
        print(f"  Status:            {'✓ VERIFIED' if result.verified else '✗ NOT VERIFIED'}")
        print(f"  Answer:            {message}")
        print()


async def example_threshold_behavior():
    """
    Example 4: How threshold affects verification.

    Demonstrates:
    - Different threshold levels
    - Impact on verification decision
    - Trade-off between strictness and recall
    """
    from app.retrieval.context_verifier import ContextVerifier

    print("\n" + "="*70)
    print("EXAMPLE 4: Threshold Behavior")
    print("="*70)

    chunks = [
        {
            "chunk_id": "doc1",
            "source_file": "guide.pdf",
            "page_number": 10,
            "text": "Moderately relevant information...",
            "vector_score": 0.65,
            "rerank_score": 0.60,
        },
        {
            "chunk_id": "doc2",
            "source_file": "ref.pdf",
            "page_number": 5,
            "text": "Somewhat related content...",
            "vector_score": 0.58,
        },
    ]

    # Test different thresholds
    thresholds = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]

    print(f"\nTesting context with confidence ~{0.61:.0%} against different thresholds:\n")

    results = []
    for threshold in thresholds:
        verifier = ContextVerifier(overall_threshold=threshold)
        result = await verifier.verify_context(
            query="Test query",
            retrieved_chunks=chunks,
        )

        results.append((threshold, result))

        status = "PASS" if result.verified else "FAIL"
        conf_level = result.confidence_level.value.upper()

        print(
            f"  Threshold {threshold:.0%}: {status:4} "
            f"(conf: {result.confidence_scores.overall_confidence:.0%}, "
            f"level: {conf_level})"
        )

    print("\nThreshold Impact Analysis:")
    print("  - Lower thresholds: More permissive, higher recall")
    print("  - Higher thresholds: More strict, prevent hallucination")
    print("  - Recommended: 0.5 (medium) for balanced approach")


async def example_batch_verification():
    """
    Example 5: Batch context verification.

    Demonstrates:
    - Verifying multiple queries
    - Distribution analysis
    - Identifying problematic retrievals
    """
    from app.retrieval.context_verifier import ContextVerifier

    print("\n" + "="*70)
    print("EXAMPLE 5: Batch Context Verification")
    print("="*70)

    verifier = ContextVerifier(overall_threshold=0.5)

    # Simulate multiple queries with different context quality
    test_queries = [
        {
            "query": "What is photosynthesis?",
            "chunks": [
                {
                    "chunk_id": "bio_001",
                    "source_file": "biology.pdf",
                    "page_number": 45,
                    "text": "Photosynthesis converts light into chemical energy...",
                    "vector_score": 0.94,
                    "rerank_score": 0.91,
                },
                {
                    "chunk_id": "bio_002",
                    "source_file": "biology.pdf",
                    "page_number": 46,
                    "text": "The process occurs in plant chloroplasts...",
                    "vector_score": 0.89,
                    "rerank_score": 0.87,
                },
            ],
        },
        {
            "query": "Explain quantum computing",
            "chunks": [
                {
                    "chunk_id": "quantum_001",
                    "source_file": "physics.pdf",
                    "page_number": 120,
                    "text": "Quantum computers use qubits...",
                    "vector_score": 0.76,
                    "rerank_score": 0.72,
                },
            ],
        },
        {
            "query": "History of Rome",
            "chunks": [
                {
                    "chunk_id": "hist_001",
                    "source_file": "history.pdf",
                    "page_number": 30,
                    "text": "Slightly related information about ancient times...",
                    "vector_score": 0.42,
                },
            ],
        },
    ]

    print(f"\nVerifying {len(test_queries)} queries...\n")

    verified_count = 0
    confidence_scores = []

    for i, test in enumerate(test_queries, 1):
        result = await verifier.verify_context(
            query=test["query"],
            retrieved_chunks=test["chunks"],
        )

        confidence_scores.append(result.confidence_scores.overall_confidence)
        if result.verified:
            verified_count += 1

        status = "✓" if result.verified else "✗"
        print(
            f"[{i}] {status} {test['query'][:30]:30} "
            f"Conf: {result.confidence_scores.overall_confidence:.0%}"
        )

    print(f"\n--- Batch Summary ---")
    print(f"Total Queries:    {len(test_queries)}")
    print(f"Verified:         {verified_count} ({verified_count/len(test_queries)*100:.0f}%)")
    print(f"Not Verified:     {len(test_queries)-verified_count}")
    avg_conf = sum(confidence_scores) / len(confidence_scores)
    print(f"Average Confidence: {avg_conf:.0%}")


async def example_confidence_analysis():
    """
    Example 6: Detailed confidence analysis.

    Demonstrates:
    - Breaking down confidence components
    - Identifying bottlenecks
    - Understanding score contributions
    """
    from app.retrieval.context_verifier import ContextVerifier

    print("\n" + "="*70)
    print("EXAMPLE 6: Confidence Analysis")
    print("="*70)

    verifier = ContextVerifier()

    retrieved_chunks = [
        {
            "chunk_id": "doc1",
            "source_file": "primary_source.pdf",
            "page_number": 50,
            "text": "Highly relevant and detailed information about machine learning and its applications.",
            "vector_score": 0.88,
            "rerank_score": 0.85,
        },
        {
            "chunk_id": "doc2",
            "source_file": "secondary_source.pdf",
            "page_number": 25,
            "text": "Supporting information on related topics.",
            "vector_score": 0.72,
            "rerank_score": 0.68,
        },
        {
            "chunk_id": "doc3",
            "source_file": "reference.pdf",
            "page_number": 12,
            "text": "Background context and definitions.",
            "vector_score": 0.61,
        },
    ]

    result = await verifier.verify_context(
        query="Machine learning applications",
        retrieved_chunks=retrieved_chunks,
    )

    print(f"\nQuery: Machine learning applications")
    print(f"Retrieved: {len(retrieved_chunks)} documents from {result.coverage_metrics.unique_sources} sources\n")

    # Similarity analysis
    print("=== SIMILARITY ANALYSIS ===")
    sim = result.similarity_metrics
    print(f"Mean Similarity:     {sim.mean_similarity:.3f}")
    print(f"Max Similarity:      {sim.max_similarity:.3f}")
    print(f"Min Similarity:      {sim.min_similarity:.3f}")
    print(f"Std Dev:             {sim.std_dev:.3f}")
    print(f"90th Percentile:     {sim.percentile_90:.3f}")

    print(f"\nInterpretation:")
    if sim.mean_similarity >= 0.7:
        print("  ✓ Strong semantic similarity across retrieved documents")
    elif sim.mean_similarity >= 0.5:
        print("  ~ Moderate semantic similarity")
    else:
        print("  ✗ Weak semantic similarity")

    # Reranking analysis
    print("\n=== RERANKING ANALYSIS ===")
    rerank = result.reranking_metrics
    print(f"Has Rerank Scores:   {rerank.has_rerank_scores}")
    if rerank.has_rerank_scores:
        print(f"Mean Rerank Score:   {rerank.mean_rerank_score:.3f}")
        print(f"Max Rerank Score:    {rerank.max_rerank_score:.3f}")
        print(f"Min Rerank Score:    {rerank.min_rerank_score:.3f}")

        if rerank.mean_rerank_score >= 0.7:
            print("  ✓ Documents well-ranked by relevance")
        elif rerank.mean_rerank_score >= 0.5:
            print("  ~ Moderate ranking quality")
        else:
            print("  ✗ Poor ranking quality")

    # Coverage analysis
    print("\n=== COVERAGE ANALYSIS ===")
    coverage = result.coverage_metrics
    print(f"Retrieved:           {coverage.retrieved_count}")
    print(f"Coverage Ratio:      {coverage.coverage_ratio:.0%}")
    print(f"Unique Sources:      {coverage.unique_sources}")
    print(f"Avg Chunk Length:    {coverage.avg_chunk_length:.0f} chars")

    if coverage.retrieved_count >= 2 and coverage.unique_sources >= 2:
        print("  ✓ Good coverage from multiple sources")
    elif coverage.retrieved_count >= 2:
        print("  ~ Moderate coverage")
    else:
        print("  ✗ Limited coverage")

    # Overall confidence
    print("\n=== OVERALL CONFIDENCE ===")
    scores = result.confidence_scores
    print(f"Similarity:          {scores.similarity_confidence:.0%}")
    print(f"Reranking:           {scores.reranking_confidence:.0%}")
    print(f"Coverage:            {scores.coverage_confidence:.0%}")
    print(f"OVERALL:             {scores.overall_confidence:.0%}")

    print(f"\nStatus: {'✓ VERIFIED' if result.verified else '✗ NOT VERIFIED'}")
    print(f"Confidence Level: {result.confidence_level.value.upper()}")


async def example_llm_integration():
    """
    Example 7: Integration with LLM workflow.

    Demonstrates:
    - Checking context before LLM generation
    - Preventing hallucination
    - Error handling workflow
    """
    from app.retrieval.context_verifier import ContextVerifier, should_answer

    print("\n" + "="*70)
    print("EXAMPLE 7: LLM Workflow Integration")
    print("="*70)

    verifier = ContextVerifier(overall_threshold=0.5)

    # Scenario 1: Sufficient context
    print("\nScenario 1: Sufficient Context")
    print("-" * 40)

    good_chunks = [
        {
            "chunk_id": "doc1",
            "source_file": "guide.pdf",
            "page_number": 10,
            "text": "Detailed information about the topic...",
            "vector_score": 0.92,
            "rerank_score": 0.89,
        },
        {
            "chunk_id": "doc2",
            "source_file": "reference.pdf",
            "page_number": 5,
            "text": "Supporting information...",
            "vector_score": 0.85,
            "rerank_score": 0.82,
        },
    ]

    result1 = await verifier.verify_context(
        query="What is X?",
        retrieved_chunks=good_chunks,
    )

    can_answer, msg = should_answer(result1)
    print(f"Query: What is X?")
    print(f"Retrieved: {len(good_chunks)} documents")
    print(f"Confidence: {result1.confidence_scores.overall_confidence:.0%}")
    print(f"Decision: {msg}")

    if can_answer:
        print("\nLLM Generation:")
        print("  → Generating answer using context...")
        print("  → Output: <generated answer with citations>")

    # Scenario 2: Insufficient context
    print("\n\nScenario 2: Insufficient Context")
    print("-" * 40)

    poor_chunks = [
        {
            "chunk_id": "doc1",
            "source_file": "loosely_related.pdf",
            "page_number": 100,
            "text": "Barely related information...",
            "vector_score": 0.38,
        },
    ]

    result2 = await verifier.verify_context(
        query="What is Y?",
        retrieved_chunks=poor_chunks,
    )

    can_answer, msg = should_answer(result2)
    print(f"Query: What is Y?")
    print(f"Retrieved: {len(poor_chunks)} document(s)")
    print(f"Confidence: {result2.confidence_scores.overall_confidence:.0%}")
    print(f"Decision: {msg}")

    if not can_answer:
        print("\nLLM Generation:")
        print("  → Skipping LLM generation")
        print("  → Output: Context is missing.")


VERIFICATION_EXPLANATION = """
CONTEXT VERIFICATION SYSTEM
===========================

Overview
--------
Context verification ensures that retrieved documents are sufficient
before generating an answer. Prevents hallucination by returning
"Context is missing." when confidence is too low.

Problem This Solves
-------------------
1. Hallucination Prevention: LLM doesn't invent facts without context
2. Quality Assurance: Only answers based on good context
3. Transparency: Clear signal when context is insufficient
4. Reliability: Users know answers are grounded in documents

How It Works
-----------

Step 1: Compute Similarity Metrics
  Input: Retrieved chunks with vector scores
  Metrics:
    - Mean similarity: Average vector match score
    - Max/Min: Range of similarity
    - 90th percentile: Most documents score this well
    - Std dev: Consistency of scores

Step 2: Compute Reranking Metrics
  Input: Reranking scores (if available)
  Metrics:
    - Mean rerank score: Average relevance score
    - Max/Min: Range of rerank scores
    - Has scores: Whether reranking was applied

Step 3: Compute Coverage Metrics
  Input: Retrieval results
  Metrics:
    - Retrieved count: Number of documents
    - Coverage ratio: Percentage of available docs
    - Unique sources: Document diversity
    - Avg chunk length: Content depth

Step 4: Compute Confidence Scores
  Similarity Confidence (40% weight):
    - Normalize mean similarity [0.0-1.0]
    - High if mean > 0.7

  Reranking Confidence (30% weight):
    - Use mean rerank score if available
    - Default to 0.5 if not available

  Coverage Confidence (30% weight):
    - Points for doc count: 0.4 if >= 2 docs
    - Points for coverage ratio: up to 0.3
    - Points for multiple sources: 0.3 if >= 2

  Overall Confidence:
    = 0.4 * similarity_conf
    + 0.3 * reranking_conf
    + 0.3 * coverage_conf

Step 5: Make Decision
  If overall_confidence >= threshold:
    → Context Verified ✓
    → Proceed with answer generation
  Else:
    → Context Insufficient ✗
    → Return "Context is missing."

Confidence Levels
-----------------
0.0-0.3: INSUFFICIENT
  → Cannot rely on context
  → Return "Context is missing."
  → Examples: Single low-quality doc, no semantics

0.3-0.5: LOW
  → Weak context
  → Use only if necessary
  → Flag to user: "Limited context"

0.5-0.7: MEDIUM
  → Moderate context
  → Can proceed with caution
  → Default confidence level

0.7+: HIGH
  → Strong context
  → Safe to generate answer
  → High reliability

Configuration
-----------
similarity_threshold: 0.5
  Minimum average vector similarity score

reranking_threshold: 0.4
  Minimum average reranking score

coverage_threshold: 0.3
  Minimum coverage ratio (docs retrieved / available)

overall_threshold: 0.5
  Minimum overall confidence to proceed

min_retrieved_count: 2
  Minimum documents required

Example Workflow
---------------

Query: "What is machine learning?"

Step 1: Retrieve
  → Get 3 documents with scores:
    doc1: 0.92 similarity, 0.89 rerank
    doc2: 0.85 similarity, 0.82 rerank
    doc3: 0.78 similarity, 0.75 rerank

Step 2: Verify Context
  Similarity: mean=0.85 → confidence=0.85
  Reranking: mean=0.82 → confidence=0.82
  Coverage: 3 docs, 3 sources → confidence=0.70
  Overall: 0.40*0.85 + 0.30*0.82 + 0.30*0.70 = 0.79

Step 3: Check Threshold
  0.79 > 0.50 ✓ VERIFIED

Step 4: Generate Answer
  → Proceed with LLM
  → Generate answer from context

Alternative: Low Confidence
  Query: "Obscure technical detail"

  Step 1: Retrieve
    → Get 1 document with score 0.35 (poor match)

  Step 2: Verify
    Similarity: 0.35
    Reranking: N/A
    Coverage: 0.35
    Overall: ~0.35

  Step 3: Check
    0.35 < 0.50 ✗ NOT VERIFIED

  Step 4: Respond
    → Return: "Context is missing."
    → Do NOT hallucinate

Benefits
-------
1. Prevents Hallucination: LLM can't generate false info
2. Transparency: Clear why answer was/wasn't generated
3. Quality: Only answers based on good context
4. Safety: Prevents confident-sounding false claims
5. Reliability: Users trust the system's honesty

Integration Points
-----------------

Before LLM Generation:
  ✓ Verify context
  ✓ If verified: proceed with LLM
  ✗ If not verified: return "Context is missing."

With Retrieval:
  ✓ After reranking, verify
  ✗ If score too low, request new retrieval

With Citations:
  ✓ Use verification score in citations
  ✓ Higher verification = more trustworthy

API Usage
--------
POST /api/v1/verification/verify-context
  Request:
    {
      "query": "What is AI?",
      "retrieved_chunks": [...],
      "reranked_chunks": [...] (optional),
      "overall_threshold": 0.5
    }
  
  Response:
    {
      "verified": true/false,
      "confidence_level": "high",
      "confidence_scores": {
        "similarity_confidence": 0.92,
        "reranking_confidence": 0.89,
        "coverage_confidence": 0.75,
        "overall_confidence": 0.85
      },
      "similarity_metrics": {...},
      "reranking_metrics": {...},
      "coverage_metrics": {...},
      "reasoning": "...",
      "recommendations": [...]
    }

In Code:
  verifier = ContextVerifier(overall_threshold=0.5)
  result = await verifier.verify_context(query, chunks)
  
  if result.verified:
    answer = await llm.generate(query, chunks)
  else:
    answer = "Context is missing."

Tuning Thresholds
-----------------

Conservative (threshold = 0.7):
  ✓ Only answers with very strong context
  ✗ May reject valid queries
  ✓ Minimal hallucination risk

Balanced (threshold = 0.5):
  ✓ Good balance of quality and coverage
  ✓ Recommended for most applications

Permissive (threshold = 0.3):
  ✓ Attempts to answer more queries
  ✗ Higher hallucination risk
  ✗ Not recommended

Future Enhancements
------------------
1. Machine Learning-Based Scoring
   - Train on human-rated context quality

2. Query-Specific Thresholds
   - Different thresholds for different query types

3. Semantic Coherence Scoring
   - Measure how well documents relate to each other

4. Query Reformulation
   - Auto-suggest query changes if context insufficient

5. Confidence-Based Routing
   - Route to different models based on confidence
"""

print(VERIFICATION_EXPLANATION)


async def main():
    """Run all context verification examples."""
    print("\n" + "="*70)
    print("CONTEXT VERIFICATION EXAMPLES")
    print("="*70)

    await example_basic_context_verification()
    await example_multi_factor_scoring()
    await example_verification_edge_cases()
    await example_threshold_behavior()
    await example_batch_verification()
    await example_confidence_analysis()
    await example_llm_integration()

    print("\n" + "="*70)
    print("VERIFICATION EXPLANATION")
    print("="*70)
    print(VERIFICATION_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
