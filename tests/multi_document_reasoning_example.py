"""
Multi-document reasoning examples.

Demonstrates:
1. Document comparison (extract and compare facts)
2. Multi-document summarization (aggregate info)
3. Contradiction detection (find conflicts)
4. Complex multi-document scenarios
5. Reasoning with metrics
6. Handling edge cases
7. Integration with retrieval pipeline
"""

import asyncio
import json
from typing import List, Dict, Any


async def example_basic_comparison():
    """
    Example 1: Basic document comparison.

    Demonstrates:
    - Comparing two documents on same topic
    - Finding agreements
    - Finding disagreements
    - Confidence scoring
    """
    from app.reasoning.multi_document_reasoner import (
        MultiDocumentReasoner,
        Document,
    )

    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Document Comparison")
    print("="*70)

    # Two documents on the same topic (remote work policies)
    documents = [
        Document(
            doc_id="doc1",
            source_file="company_a_policy.pdf",
            page_number=5,
            text="""
            Remote Work Policy - Company A:
            Employees may work remotely 3 days per week. 
            Core hours are 10 AM to 3 PM.
            Must maintain home office security standards.
            Eligible positions: Engineers, PMs, Designers.
            """,
            metadata={"department": "HR", "date": "2024-01-15"},
        ),
        Document(
            doc_id="doc2",
            source_file="company_b_policy.pdf",
            page_number=3,
            text="""
            Remote Work Guidelines - Company B:
            Employees may work remotely 2 days per week.
            Core hours are 9 AM to 4 PM.
            Home office must meet security requirements.
            All positions eligible for remote work consideration.
            """,
            metadata={"department": "HR", "date": "2024-01-10"},
        ),
    ]

    reasoner = MultiDocumentReasoner()

    print("\nQuery: Compare remote work policies")
    print(f"Comparing {len(documents)} documents...\n")

    result = await reasoner.compare_documents(
        query="remote work policy",
        documents=documents,
    )

    if result.success:
        print(f"✓ Comparison successful")
        print(f"  Confidence: {result.confidence_score:.0%}")
        print(f"  Comparison points: {len(result.comparison_points)}")

        print(f"\n--- Agreements ---")
        for agreement in result.agreements:
            print(f"  • {agreement}")

        print(f"\n--- Disagreements ---")
        for disagreement in result.disagreements:
            print(f"  • {disagreement}")

        if result.comparison_points:
            print(f"\n--- Comparison Details ---")
            for i, point in enumerate(result.comparison_points[:3], 1):
                print(f"  [{i}] {point.concept}")
                print(f"      Consensus: {'Yes' if point.consensus else 'No'}")
                if point.differences:
                    for diff in point.differences:
                        print(f"      - {diff}")
    else:
        print(f"✗ Comparison failed: {result.error}")


async def example_multi_document_summarization():
    """
    Example 2: Multi-document summarization.

    Demonstrates:
    - Aggregating information from 3+ documents
    - Finding common topics
    - Tracking consensus levels
    - Document coverage analysis
    """
    from app.reasoning.multi_document_reasoner import (
        MultiDocumentReasoner,
        Document,
    )

    print("\n" + "="*70)
    print("EXAMPLE 2: Multi-Document Summarization")
    print("="*70)

    # Three documents on AI/ML from different sources
    documents = [
        Document(
            doc_id="doc1",
            source_file="ai_intro.pdf",
            page_number=1,
            text="""
            Artificial Intelligence Overview:
            AI is the simulation of human intelligence in computer systems.
            AI can perform tasks like learning, reasoning, and self-correction.
            Applications include computer vision, natural language processing, robotics.
            """,
            metadata={"source": "Academic", "year": 2023},
        ),
        Document(
            doc_id="doc2",
            source_file="ml_fundamentals.pdf",
            page_number=10,
            text="""
            Machine Learning Basics:
            Machine learning is a subset of artificial intelligence.
            ML systems learn from data without being explicitly programmed.
            Common approaches: supervised learning, unsupervised learning, reinforcement learning.
            """,
            metadata={"source": "Technical", "year": 2024},
        ),
        Document(
            doc_id="doc3",
            source_file="ai_applications.pdf",
            page_number=5,
            text="""
            Real-World AI Applications:
            Computer vision powers image recognition systems.
            Natural language processing enables chatbots and translation.
            Robotics uses AI for autonomous navigation and task planning.
            """,
            metadata={"source": "Industry", "year": 2024},
        ),
    ]

    reasoner = MultiDocumentReasoner()

    print(f"\nSummarizing {len(documents)} documents on AI/ML...\n")

    result = await reasoner.summarize_documents(
        query="artificial intelligence and machine learning",
        documents=documents,
    )

    if result.success:
        print(f"✓ Summarization successful")
        print(f"  Topics identified: {len(result.summarized_info)}")
        print(f"  Consensus average: {result.consensus_average:.0%}")

        print(f"\n--- Overall Summary ---")
        print(f"  {result.overall_summary}")

        print(f"\n--- Topic Breakdowns ---")
        for i, info in enumerate(result.summarized_info[:3], 1):
            print(f"\n  [{i}] Topic: {info.topic}")
            print(f"      Statement: {info.aggregated_statement[:80]}...")
            print(f"      Consensus: {info.consensus_level:.0%}")
            print(f"      Supporting facts: {len(info.supporting_facts)}")

        print(f"\n--- Document Coverage ---")
        for doc_name, count in sorted(
            result.doc_coverage.items(), key=lambda x: x[1], reverse=True
        ):
            print(f"  {doc_name}: {count} topics")
    else:
        print(f"✗ Summarization failed: {result.error}")


async def example_contradiction_detection():
    """
    Example 3: Contradiction detection.

    Demonstrates:
    - Detecting factual contradictions
    - Numerical discrepancies
    - Logical contradictions
    - Confidence scoring
    - Consistency metrics
    """
    from app.reasoning.multi_document_reasoner import (
        MultiDocumentReasoner,
        Document,
    )

    print("\n" + "="*70)
    print("EXAMPLE 3: Contradiction Detection")
    print("="*70)

    # Documents with potential contradictions
    documents = [
        Document(
            doc_id="doc1",
            source_file="report_2024_q1.pdf",
            page_number=5,
            text="""
            Q1 2024 Performance Report:
            Total revenue: $50 million
            Employee count: 500
            Market share: 15%
            Company founded in 1995.
            """,
            metadata={"type": "Financial Report"},
        ),
        Document(
            doc_id="doc2",
            source_file="annual_report_2023.pdf",
            page_number=1,
            text="""
            2023 Annual Report:
            Total revenue: $48 million
            Employee count: 475
            Market share: 14%
            Company was founded in 1990.
            """,
            metadata={"type": "Annual Report"},
        ),
    ]

    reasoner = MultiDocumentReasoner()

    print(f"\nAnalyzing {len(documents)} documents for contradictions...\n")

    result = await reasoner.detect_contradictions(
        query="company performance and history",
        documents=documents,
    )

    if result.success:
        print(f"✓ Contradiction detection complete")
        print(f"  Contradictions found: {result.contradiction_count}")
        print(f"  High-confidence: {result.high_confidence_count}")
        print(f"  Consistency score: {result.consistency_score:.0%}")

        if result.contradictions:
            print(f"\n--- Detected Contradictions ---")
            for i, contradiction in enumerate(result.contradictions[:5], 1):
                print(f"\n  [{i}] {contradiction.concept}")
                print(f"      Category: {contradiction.category}")
                print(f"      Confidence: {contradiction.confidence:.0%}")
                print(f"      Doc 1: {contradiction.statement1[:60]}...")
                print(f"      Doc 2: {contradiction.statement2[:60]}...")
        else:
            print(f"\n  No high-confidence contradictions detected")
    else:
        print(f"✗ Detection failed: {result.error}")


async def example_comparison_with_multiple_dimensions():
    """
    Example 4: Complex comparison across multiple dimensions.

    Demonstrates:
    - Comparing across 3+ documents
    - Multiple comparison dimensions
    - Nuanced agreements/disagreements
    - Confidence weighting
    """
    from app.reasoning.multi_document_reasoner import (
        MultiDocumentReasoner,
        Document,
    )

    print("\n" + "="*70)
    print("EXAMPLE 4: Multi-Dimensional Comparison")
    print("="*70)

    # Compare three product reviews
    documents = [
        Document(
            doc_id="review1",
            source_file="tech_review_site_a.html",
            page_number=0,
            text="""
            Product Review - Tech Site A:
            Price: $999
            Battery life: 20 hours
            Performance: Excellent for gaming
            Build quality: Premium materials
            Recommendation: Highly recommended
            """,
            metadata={"source": "TechSiteA", "date": "2024-06-15"},
        ),
        Document(
            doc_id="review2",
            source_file="consumer_review_site_b.html",
            page_number=0,
            text="""
            User Review - Consumer Site B:
            Price: $999
            Battery life: 18 hours
            Performance: Good for daily tasks, some lag in heavy apps
            Build quality: Good plastic construction
            Recommendation: Worth considering
            """,
            metadata={"source": "ConsumerSiteB", "date": "2024-06-18"},
        ),
        Document(
            doc_id="review3",
            source_file="expert_analysis_site_c.html",
            page_number=0,
            text="""
            Expert Analysis - Tech Site C:
            Price: $999
            Battery life: 19 hours in testing
            Performance: Best-in-class processor
            Build quality: Premium materials with excellent durability
            Recommendation: Top pick for professionals
            """,
            metadata={"source": "ExpertSiteC", "date": "2024-06-20"},
        ),
    ]

    reasoner = MultiDocumentReasoner()

    print(f"\nComparing {len(documents)} product reviews...\n")

    result = await reasoner.compare_documents(
        query="product quality price battery performance review",
        documents=documents,
    )

    if result.success:
        print(f"✓ Comparison complete")
        print(f"  Overall confidence: {result.confidence_score:.0%}")

        print(f"\n--- Strong Agreements (All Reviewers Agree) ---")
        if result.agreements:
            for agreement in result.agreements:
                print(f"  ✓ {agreement}")
        else:
            print(f"  No complete agreements across all reviewers")

        print(f"\n--- Points of Disagreement ---")
        if result.disagreements:
            for disagreement in result.disagreements:
                print(f"  • {disagreement}")
        else:
            print(f"  Good consensus across reviews")

        print(f"\n--- Detailed Comparison Points ---")
        for i, point in enumerate(result.comparison_points[:5], 1):
            print(f"\n  [{i}] {point.concept}")
            print(f"      Consensus: {point.consensus}")
            print(f"      Similar? {point.similarities[0]:.0% if point.similarities else 'N/A'}")
    else:
        print(f"✗ Comparison failed: {result.error}")


async def example_detecting_consensus_vs_outliers():
    """
    Example 5: Detecting consensus and outlier perspectives.

    Demonstrates:
    - Finding majority opinion
    - Identifying outlier documents
    - Consensus scoring
    - Perspective analysis
    """
    from app.reasoning.multi_document_reasoner import (
        MultiDocumentReasoner,
        Document,
    )

    print("\n" + "="*70)
    print("EXAMPLE 5: Consensus vs Outlier Detection")
    print("="*70)

    # Multiple documents where one is an outlier
    documents = [
        Document(
            doc_id="doc1",
            source_file="mainstream_article_1.pdf",
            page_number=1,
            text="""
            Climate Change Analysis - Study 1:
            Global temperatures rising due to human activities.
            Evidence from ice cores, sea levels, atmospheric CO2.
            International consensus: climate change is real and accelerating.
            """,
            metadata={"type": "Scientific Study"},
        ),
        Document(
            doc_id="doc2",
            source_file="mainstream_article_2.pdf",
            page_number=5,
            text="""
            Climate Trends - Research Summary:
            Anthropogenic climate change confirmed by multiple datasets.
            CO2 levels increased 50% since industrial revolution.
            Consensus among climate scientists: 97%+ agreement.
            """,
            metadata={"type": "Research Summary"},
        ),
        Document(
            doc_id="doc3",
            source_file="outlier_opinion.pdf",
            page_number=1,
            text="""
            Alternative Climate Perspective:
            Natural cycles explain recent temperature variations.
            CO2 follows temperature changes, not vice versa.
            Solar activity primary driver of climate.
            """,
            metadata={"type": "Opinion Piece"},
        ),
    ]

    reasoner = MultiDocumentReasoner()

    print(f"\nAnalyzing {len(documents)} documents on climate change...\n")

    result = await reasoner.summarize_documents(
        query="climate change evidence temperature",
        documents=documents,
    )

    if result.success:
        print(f"✓ Analysis complete")
        print(f"  Average consensus: {result.consensus_average:.0%}")

        print(f"\n--- Summarized Information ---")
        for info in result.summarized_info[:2]:
            print(f"\n  Topic: {info.topic}")
            print(f"  Consensus level: {info.consensus_level:.0%}")
            if info.unique_perspectives:
                print(f"  Unique perspectives: {len(info.unique_perspectives)}")

        print(f"\n--- Analysis ---")
        if result.consensus_average > 0.7:
            print(f"  Strong consensus across documents")
        elif result.consensus_average > 0.5:
            print(f"  Moderate consensus, some divergent views")
        else:
            print(f"  Significant disagreement among sources")
    else:
        print(f"✗ Analysis failed: {result.error}")


async def example_edge_cases():
    """
    Example 6: Handling edge cases.

    Demonstrates:
    - Too few documents
    - Empty documents
    - Very similar documents
    - No comparable information
    """
    from app.reasoning.multi_document_reasoner import (
        MultiDocumentReasoner,
        Document,
    )

    print("\n" + "="*70)
    print("EXAMPLE 6: Edge Cases")
    print("="*70)

    reasoner = MultiDocumentReasoner()

    # Test 1: Single document (should fail)
    print("\n--- Test 1: Single Document ---")
    result = await reasoner.compare_documents(
        query="test",
        documents=[
            Document(
                doc_id="single",
                source_file="doc.pdf",
                page_number=1,
                text="Some content",
            )
        ],
    )
    print(f"  Result: {'Success' if result.success else 'Failed (expected)'}")
    if not result.success:
        print(f"  Error: {result.error}")

    # Test 2: Empty document list (should fail)
    print("\n--- Test 2: Empty Document List ---")
    result = await reasoner.compare_documents(query="test", documents=[])
    print(f"  Result: {'Success' if result.success else 'Failed (expected)'}")
    if not result.success:
        print(f"  Error: {result.error}")

    # Test 3: Very similar documents
    print("\n--- Test 3: Nearly Identical Documents ---")
    identical_docs = [
        Document(
            doc_id="doc1",
            source_file="version_1.pdf",
            page_number=1,
            text="The quick brown fox jumps over the lazy dog",
        ),
        Document(
            doc_id="doc2",
            source_file="version_2.pdf",
            page_number=1,
            text="The quick brown fox jumps over the lazy dog",
        ),
    ]

    result = await reasoner.compare_documents(
        query="quick fox dog",
        documents=identical_docs,
    )
    print(f"  Comparison confidence: {result.confidence_score:.0%}")
    print(f"  Agreements: {len(result.agreements)}")
    print(f"  Disagreements: {len(result.disagreements)}")


async def example_reasoning_with_retrieval():
    """
    Example 7: Integration with retrieval pipeline.

    Demonstrates:
    - Using reasoning on retrieved documents
    - End-to-end workflow
    - Combining retrieval + reasoning
    """
    from app.reasoning.multi_document_reasoner import (
        MultiDocumentReasoner,
        Document,
    )

    print("\n" + "="*70)
    print("EXAMPLE 7: Retrieval + Reasoning Workflow")
    print("="*70)

    print("\n--- Workflow Simulation ---")
    print("Step 1: User query submitted")
    query = "What are the benefits vs drawbacks of remote work?"

    print(f"  Query: {query}")

    print("\nStep 2: Retrieve relevant documents")
    # Simulated retrieval results
    retrieved_docs = [
        Document(
            doc_id="retrieved_1",
            source_file="hr_policy.pdf",
            page_number=10,
            text="""
            Remote Work Benefits:
            Increased flexibility for employees.
            Reduced office overhead costs.
            Wider talent pool for hiring.
            Environmental benefits from less commuting.
            """,
            metadata={"retrieved_score": 0.92},
        ),
        Document(
            doc_id="retrieved_2",
            source_file="management_guide.pdf",
            page_number=25,
            text="""
            Remote Work Challenges:
            Communication can be difficult.
            Team cohesion requires extra effort.
            Home office setup costs.
            Potential for overworking/burnout.
            """,
            metadata={"retrieved_score": 0.88},
        ),
    ]

    print(f"  Retrieved {len(retrieved_docs)} documents")

    print("\nStep 3: Apply reasoning to compare perspectives")
    reasoner = MultiDocumentReasoner()

    result = await reasoner.compare_documents(
        query=query,
        documents=retrieved_docs,
    )

    if result.success:
        print(f"  Comparison confidence: {result.confidence_score:.0%}")

        print("\nStep 4: Extract key insights")
        print(f"  Benefits (agreements): {len(result.agreements)}")
        for agreement in result.agreements[:2]:
            print(f"    • {agreement}")

        print(f"\n  Challenges (disagreements): {len(result.disagreements)}")
        for disagreement in result.disagreements[:2]:
            print(f"    • {disagreement}")

        print("\nStep 5: Generate response to user")
        print(f"  Insight: Different documents emphasize different aspects")
        print(f"  Confidence in balanced analysis: {result.confidence_score:.0%}")
    else:
        print(f"  Reasoning failed: {result.error}")


MULTI_DOC_REASONING_EXPLANATION = """
MULTI-DOCUMENT REASONING SYSTEM
================================

Overview
--------
Multi-document reasoning allows the system to make inferences,
comparisons, and detect patterns across multiple documents.
Essential for comprehensive, well-grounded answers.

Problems This Solves
-------------------
1. Incomplete Information: Single doc may lack full context
2. Contradictions: Need to detect and reconcile conflicts
3. Consensus: Identify agreement vs outlier perspectives
4. Comparison: Extract and compare similar information
5. Aggregation: Combine insights from multiple sources

How It Works
-----------

Type 1: Document Comparison
  Step 1: Extract comparable facts from each document
    - Key entities (people, places, things)
    - Relationships between entities
    - Statements about entities

  Step 2: Find similar facts using semantic similarity
    - CrossEncoder scoring
    - Keyword overlap fallback
    - Threshold-based matching

  Step 3: Compare similar facts
    - Identify agreements (high similarity)
    - Identify disagreements (contradictions)
    - Extract differences

  Step 4: Score confidence
    - Weight similarity scores
    - Consider consensus level
    - Aggregate confidence

Type 2: Multi-Document Summarization
  Step 1: Extract facts from each document
    - Topic extraction
    - Key statements identification
    - Context preservation

  Step 2: Group facts by topic
    - Semantic clustering
    - Concept extraction
    - Topic linking

  Step 3: Aggregate information
    - Combine related facts
    - Calculate consensus
    - Identify unique perspectives

  Step 4: Generate summary
    - Synthesize aggregated info
    - Track source coverage
    - Measure overall consensus

Type 3: Contradiction Detection
  Step 1: Extract facts from each document
  
  Step 2: Compare fact pairs pairwise
    - All-to-all comparison
    - Semantic similarity check
    - Negation detection
  
  Step 3: Identify contradictions
    - Factual: Direct conflicts
    - Numerical: Different numbers
    - Temporal: Time inconsistencies
    - Logical: Impossible combinations
  
  Step 4: Confidence scoring
    - Similarity-based confidence
    - Negation pattern confidence
    - Numerical discrepancy confidence

API Endpoints
-----------

1. POST /api/v1/reasoning/compare
   Request:
     {
       "query": "remote work policy",
       "documents": [
         {
           "doc_id": "doc1",
           "source_file": "policy_a.pdf",
           "text": "...",
           "page_number": 5
         },
         ...
       ]
     }
   
   Response:
     {
       "success": true,
       "query": "...",
       "comparison_points": [
         {
           "concept": "...",
           "facts": [...],
           "similarities": [0.92],
           "consensus": true
         }
       ],
       "agreements": ["..."],
       "disagreements": ["..."],
       "confidence_score": 0.85,
       "reasoning_time_ms": 245
     }

2. POST /api/v1/reasoning/summarize
   Request:
     {
       "query": "climate change",
       "documents": [...]
     }
   
   Response:
     {
       "success": true,
       "query": "...",
       "summarized_info": [
         {
           "topic": "...",
           "aggregated_statement": "...",
           "supporting_facts": [...],
           "consensus_level": 0.85
         }
       ],
       "overall_summary": "...",
       "consensus_average": 0.82,
       "doc_coverage": {"doc_a.pdf": 3, "doc_b.pdf": 2}
     }

3. POST /api/v1/reasoning/detect-contradictions
   Request:
     {
       "query": "company performance",
       "documents": [...]
     }
   
   Response:
     {
       "success": true,
       "contradictions": [
         {
           "concept": "founding year",
           "statement1": "Founded in 1995",
           "statement2": "Founded in 1990",
           "doc1": "report_a.pdf",
           "doc2": "report_b.pdf",
           "confidence": 0.85,
           "category": "factual"
         }
       ],
       "contradiction_count": 2,
       "high_confidence_count": 1,
       "consistency_score": 0.92
     }

Supported Reasoning Types
------------------------

1. Comparison
   - Fact extraction
   - Semantic matching
   - Agreement identification
   - Difference extraction
   - Confidence scoring

2. Summarization
   - Multi-source aggregation
   - Topic grouping
   - Consensus measurement
   - Perspective tracking
   - Coverage analysis

3. Contradiction Detection
   - Factual conflicts
   - Numerical discrepancies
   - Temporal inconsistencies
   - Logical contradictions
   - Confidence weighting

Confidence Scoring
------------------

Comparison Confidence:
  - Average similarity of compared facts [0-1]
  - Higher = more similar documents
  - Reflects agreement level

Summarization Consensus:
  - Proportion of docs covering topic [0-1]
  - 1.0 = all docs mention topic
  - 0.5 = half the docs mention it

Contradiction Confidence:
  - Likelihood of real contradiction [0-1]
  - Based on similarity + negation patterns
  - High (>0.7) = high certainty of conflict

Edge Cases
----------

Handling:
  - Too few documents (need 2+): Return error
  - Empty documents: Skip in analysis
  - No comparable facts: Return empty results
  - Identical documents: High agreement
  - Completely different docs: No comparisons

Best Practices
--------------

1. Pre-filtering
   - Use metadata filters to get relevant docs
   - Related documents produce better comparisons

2. Query Context
   - Provide clear query for semantic matching
   - Query terms guide fact extraction

3. Confidence Thresholds
   - Use confidence_score to validate results
   - <0.5: low confidence, needs review
   - >0.8: high confidence, reliable

4. Result Interpretation
   - Combine comparison + contradiction results
   - Use consensus levels for strength
   - Consider contradiction confidence

5. Pipeline Integration
   - Run after retrieval to analyze results
   - Detect conflicting search results
   - Identify consensus before LLM generation

Future Enhancements
------------------

1. NLP-Based Fact Extraction
   - Use NER for entity extraction
   - Dependency parsing for relationships
   - More accurate fact identification

2. Advanced Similarity
   - Contextual embeddings (BERT)
   - Domain-specific models
   - Better semantic understanding

3. Temporal Reasoning
   - Timeline construction
   - Event sequencing
   - Temporal contradictions

4. Numerical Reasoning
   - Unit conversion
   - Aggregation (sum, avg, etc.)
   - Numerical consistency checking

5. Causal Reasoning
   - Cause-effect relationship identification
   - Causal contradiction detection
   - Dependency chain analysis

6. Explanation Generation
   - Detailed reasoning traces
   - Citation of supporting evidence
   - Counterargument identification

Typical Workflow
----------------

1. User Query:
   "Compare productivity impacts of remote vs office work"

2. Retrieval:
   - Get documents on remote work productivity
   - Get documents on office productivity
   - Filter to most relevant 4-5 docs

3. Reasoning:
   - Compare documents (find agreements/disagreements)
   - Summarize findings (aggregate insights)
   - Detect contradictions (find conflicts)

4. Generation:
   - LLM synthesizes reasoning results
   - Grounds response in document comparisons
   - Cites contradictory sources when relevant

5. Response:
   "Research shows mixed results. Documents agree on:
   [agreements]. However, they disagree on: [disagreements].
   The primary contradiction concerns [contradiction]."
"""

print(MULTI_DOC_REASONING_EXPLANATION)


async def main():
    """Run all multi-document reasoning examples."""
    print("\n" + "="*70)
    print("MULTI-DOCUMENT REASONING EXAMPLES")
    print("="*70)

    await example_basic_comparison()
    await example_multi_document_summarization()
    await example_contradiction_detection()
    await example_comparison_with_multiple_dimensions()
    await example_detecting_consensus_vs_outliers()
    await example_edge_cases()
    await example_reasoning_with_retrieval()

    print("\n" + "="*70)
    print("REASONING EXPLANATION")
    print("="*70)
    print(MULTI_DOC_REASONING_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
