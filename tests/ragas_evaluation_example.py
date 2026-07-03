"""
RAGAS (Retrieval-Augmented Generation Assessment System) evaluation examples.

Demonstrates:
1. Faithfulness evaluation (answer grounded in context)
2. Answer relevancy evaluation (answer addresses query)
3. Context precision evaluation (retrieved context is relevant)
4. Context recall evaluation (all relevant context retrieved)
5. Complete RAG pipeline evaluation
6. Evaluation statistics and trends
7. Integration with retrieval pipeline
"""

import asyncio
import json
from typing import List, Dict, Any


async def example_faithfulness_evaluation():
    """
    Example 1: Faithfulness evaluation.

    Tests how well generated answers are grounded in retrieved context.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 1: Faithfulness Evaluation")
    print("="*70)

    query = "What are the benefits of remote work?"
    
    # Well-grounded answer
    faithful_answer = """
    Remote work offers several key benefits. First, it increases flexibility 
    for employees to work from their preferred location. Second, it reduces 
    office overhead costs. Third, it expands the talent pool for hiring by 
    allowing candidates from different geographic areas. Finally, it provides 
    environmental benefits from reduced commuting.
    """
    
    # Less grounded answer (some information not in context)
    unfaithful_answer = """
    Remote work increases productivity by 40%. It eliminates all commuting costs. 
    Remote workers are 5x more creative. It completely eliminates the need for 
    offices. All employees can work from anywhere anytime.
    """
    
    context = [
        """Remote Work Policy: Increases flexibility, reduces office costs, 
        expands hiring pool, provides environmental benefits.""",
        """Studies show remote workers have better work-life balance and 
        reduced stress from commuting.""",
    ]
    
    evaluator = RAGASEvaluator()
    
    # Test 1: Faithful answer
    print("\n--- Test 1: Faithful Answer ---")
    result1 = await evaluator.evaluate(
        query=query,
        answer=faithful_answer,
        context=context,
        query_id="faithful_test_1",
    )
    
    print(f"Faithfulness score: {result1.faithfulness.score:.2%}")
    print(f"Overall score: {result1.overall_score:.2%}")
    print(f"Explanation: {result1.faithfulness.explanation}")
    
    if result1.faithfulness.unfaithful_statements:
        print(f"⚠️  Unfaithful statements: {len(result1.faithfulness.unfaithful_statements)}")
        for stmt in result1.faithfulness.unfaithful_statements[:2]:
            print(f"   - {stmt}")
    
    # Test 2: Unfaithful answer
    print("\n--- Test 2: Less Faithful Answer ---")
    result2 = await evaluator.evaluate(
        query=query,
        answer=unfaithful_answer,
        context=context,
        query_id="unfaithful_test_1",
    )
    
    print(f"Faithfulness score: {result2.faithfulness.score:.2%}")
    print(f"Overall score: {result2.overall_score:.2%}")
    if result2.faithfulness.unfaithful_statements:
        print(f"⚠️  Unfaithful statements: {len(result2.faithfulness.unfaithful_statements)}")
        for stmt in result2.faithfulness.unfaithful_statements[:2]:
            print(f"   - {stmt}")
    
    print(f"\nComparison: Faithful ({result1.faithfulness.score:.0%}) > " 
          f"Unfaithful ({result2.faithfulness.score:.0%})")


async def example_answer_relevancy_evaluation():
    """
    Example 2: Answer relevancy evaluation.

    Tests how well answers address the user's query.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 2: Answer Relevancy Evaluation")
    print("="*70)

    query = "How do I set up a home office?"
    
    # Relevant answer
    relevant_answer = """
    To set up a home office, first find a quiet space away from distractions.
    Invest in a comfortable desk and ergonomic chair to prevent back pain.
    Ensure proper lighting, both natural and artificial. Install a reliable
    internet connection and necessary equipment. Create organization systems
    for files and supplies. Set up boundaries with family members about
    work hours and availability.
    """
    
    # Less relevant answer (mostly off-topic)
    irrelevant_answer = """
    Home automation systems are becoming increasingly popular. Smart speakers
    can control lighting and temperature. You can set up security cameras
    for monitoring. Many people enjoy watching movies at home. Gaming setups
    require powerful computers. Working from an office building provides
    social interaction with colleagues.
    """
    
    context = [
        "Setup guide: Quiet space, ergonomic furniture, good lighting, internet",
        "Office equipment recommendations: Monitor, keyboard, mouse",
    ]
    
    evaluator = RAGASEvaluator()
    
    print("\n--- Test 1: Relevant Answer ---")
    result1 = await evaluator.evaluate(
        query=query,
        answer=relevant_answer,
        context=context,
        query_id="relevant_test_1",
    )
    
    print(f"Answer relevancy score: {result1.answer_relevancy.score:.2%}")
    print(f"Relevant statements: {len(result1.answer_relevancy.relevant_statements)}")
    print(f"Overall score: {result1.overall_score:.2%}")
    
    print("\n--- Test 2: Less Relevant Answer ---")
    result2 = await evaluator.evaluate(
        query=query,
        answer=irrelevant_answer,
        context=context,
        query_id="irrelevant_test_1",
    )
    
    print(f"Answer relevancy score: {result2.answer_relevancy.score:.2%}")
    print(f"Irrelevant statements: {len(result2.answer_relevancy.irrelevant_statements)}")
    print(f"Overall score: {result2.overall_score:.2%}")


async def example_context_precision_evaluation():
    """
    Example 3: Context precision evaluation.

    Tests what fraction of retrieved context is relevant to the query.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 3: Context Precision Evaluation")
    print("="*70)

    query = "How do solar panels generate electricity?"
    
    answer = "Solar panels use photovoltaic cells to convert sunlight into electricity."
    
    # High precision context (all relevant)
    good_context = [
        "Photovoltaic cells absorb photons from sunlight",
        "Electrons are excited and create electrical current",
        "Inverters convert DC to AC electricity",
    ]
    
    # Lower precision context (mix of relevant and irrelevant)
    mixed_context = [
        "Solar panels use photovoltaic cells",
        "The weather is sunny today",
        "Electricity flows through wires",
        "Birds sometimes nest on roofs",
        "Solar panels are becoming more affordable",
        "Coffee is a popular beverage",
    ]
    
    evaluator = RAGASEvaluator()
    
    print("\n--- Test 1: Good Context (High Precision) ---")
    result1 = await evaluator.evaluate(
        query=query,
        answer=answer,
        context=good_context,
        query_id="precision_good_1",
    )
    
    print(f"Context precision: {result1.context_precision.precision:.2%}")
    print(f"Relevant items: {len(result1.context_precision.relevant_context_items)}/{len(good_context)}")
    print(f"Overall score: {result1.overall_score:.2%}")
    
    print("\n--- Test 2: Mixed Context (Lower Precision) ---")
    result2 = await evaluator.evaluate(
        query=query,
        answer=answer,
        context=mixed_context,
        query_id="precision_mixed_1",
    )
    
    print(f"Context precision: {result2.context_precision.precision:.2%}")
    print(f"Relevant items: {len(result2.context_precision.relevant_context_items)}/{len(mixed_context)}")
    print(f"Irrelevant items: {len(result2.context_precision.irrelevant_context_items)}")
    print(f"Overall score: {result2.overall_score:.2%}")


async def example_context_recall_evaluation():
    """
    Example 4: Context recall evaluation.

    Tests what fraction of relevant information is in retrieved context.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 4: Context Recall Evaluation")
    print("="*70)

    query = "What are the main causes of climate change?"
    
    answer = """
    Climate change is primarily caused by greenhouse gas emissions, deforestation,
    fossil fuel combustion, and industrial processes. The main greenhouse gases
    include carbon dioxide, methane, and nitrous oxide. Human activities account
    for most recent warming.
    """
    
    # Comprehensive context (high recall)
    comprehensive_context = [
        "Greenhouse gas emissions: CO2, methane, nitrous oxide",
        "Fossil fuel combustion releases carbon dioxide",
        "Deforestation reduces carbon sinks",
        "Industrial processes emit greenhouse gases",
        "Human activities account for 97% of climate change",
    ]
    
    # Limited context (lower recall)
    limited_context = [
        "Greenhouse gases trap heat in atmosphere",
        "Climate is changing due to human activity",
    ]
    
    evaluator = RAGASEvaluator()
    
    print("\n--- Test 1: Comprehensive Context (High Recall) ---")
    result1 = await evaluator.evaluate(
        query=query,
        answer=answer,
        context=comprehensive_context,
        query_id="recall_comprehensive_1",
    )
    
    print(f"Context recall: {result1.context_recall.recall:.2%}")
    print(f"Retrieved relevant items: {len(result1.context_recall.retrieved_relevant_items)}")
    print(f"Overall score: {result1.overall_score:.2%}")
    
    print("\n--- Test 2: Limited Context (Lower Recall) ---")
    result2 = await evaluator.evaluate(
        query=query,
        answer=answer,
        context=limited_context,
        query_id="recall_limited_1",
    )
    
    print(f"Context recall: {result2.context_recall.recall:.2%}")
    print(f"Retrieved relevant items: {len(result2.context_recall.retrieved_relevant_items)}")
    if result2.context_recall.missed_relevant_items:
        print(f"Potentially missed information: {len(result2.context_recall.missed_relevant_items)}")
    print(f"Overall score: {result2.overall_score:.2%}")


async def example_complete_rag_evaluation():
    """
    Example 5: Complete RAG pipeline evaluation.

    Evaluates all metrics together for a realistic scenario.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 5: Complete RAG Pipeline Evaluation")
    print("="*70)

    query = "What are the health benefits of exercise?"
    
    answer = """
    Regular exercise provides numerous health benefits. It strengthens the heart
    and improves cardiovascular health, reducing risk of heart disease. Exercise
    enhances mental health by reducing stress and anxiety. It helps maintain
    healthy weight through calorie burning and metabolism improvement. Physical
    activity strengthens bones and muscles, improving mobility and balance.
    Exercise also boosts immune system function and reduces chronic disease risk.
    """
    
    context = [
        "Cardiovascular benefits: Strengthens heart, improves circulation, reduces disease risk",
        "Mental health: Exercise reduces stress, anxiety, and depression symptoms",
        "Weight management: Burns calories, increases metabolism, helps maintain healthy weight",
        "Bone and muscle health: Strengthens bones, increases muscle mass, improves balance",
        "Immune function: Regular activity boosts immune response, reduces inflammation",
    ]
    
    evaluator = RAGASEvaluator()
    
    print(f"\nQuery: {query}")
    print(f"Context documents: {len(context)}")
    
    result = await evaluator.evaluate(
        query=query,
        answer=answer,
        context=context,
        query_id="complete_eval_1",
        metadata={"domain": "health", "evaluation_type": "complete"},
    )
    
    print(f"\n--- Evaluation Results ---")
    print(f"Faithfulness:     {result.faithfulness.score:.2%}")
    print(f"Answer Relevancy: {result.answer_relevancy.score:.2%}")
    print(f"Context Precision: {result.context_precision.precision:.2%}")
    print(f"Context Recall:   {result.context_recall.recall:.2%}")
    print(f"\n✓ Overall Score: {result.overall_score:.2%}")
    
    print(f"\n--- Breakdown ---")
    print(f"Faithfulness explanation: {result.faithfulness.explanation}")
    print(f"Relevancy explanation: {result.answer_relevancy.explanation}")


async def example_evaluation_statistics():
    """
    Example 6: Evaluation statistics and trends.

    Demonstrates aggregate statistics and performance tracking.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 6: Evaluation Statistics & Trends")
    print("="*70)

    evaluator = RAGASEvaluator()
    
    # Simulate multiple evaluations
    test_cases = [
        {
            "query": "What is machine learning?",
            "answer": "Machine learning is a subset of AI where systems learn from data.",
            "context": [
                "Machine learning enables systems to learn without explicit programming",
                "ML algorithms improve through exposure to data",
            ],
        },
        {
            "query": "How do neural networks work?",
            "answer": "Neural networks are inspired by biological neurons and process information.",
            "context": [
                "Neural networks consist of interconnected nodes",
                "Nodes process information through activation functions",
            ],
        },
    ]
    
    print(f"\nRunning {len(test_cases)} evaluations...")
    
    for i, case in enumerate(test_cases, 1):
        result = await evaluator.evaluate(
            query=case["query"],
            answer=case["answer"],
            context=case["context"],
            query_id=f"stats_test_{i}",
        )
        print(f"  [{i}] Overall: {result.overall_score:.2%}")
    
    print(f"\n--- Aggregate Statistics ---")
    stats = await evaluator.get_evaluation_stats()
    
    if stats["total_evaluations"] > 0:
        print(f"Total evaluations: {stats['total_evaluations']}")
        
        print(f"\nAverage scores:")
        for metric, score in stats["average_scores"].items():
            print(f"  {metric}: {score:.2%}")
        
        print(f"\nMin scores:")
        for metric, score in stats["min_scores"].items():
            print(f"  {metric}: {score:.2%}")
        
        print(f"\nMax scores:")
        for metric, score in stats["max_scores"].items():
            print(f"  {metric}: {score:.2%}")
        
        if stats["evaluation_trend"]:
            print(f"\nTrend (overall scores): {[f'{s:.2%}' for s in stats['evaluation_trend'][:5]]}")
    else:
        print("No evaluations found yet")


async def example_integration_with_retrieval():
    """
    Example 7: Integration with retrieval pipeline.

    Shows how to evaluate a complete RAG workflow.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 7: RAG Pipeline Evaluation Workflow")
    print("="*70)

    print("\n--- Typical RAG Workflow with Evaluation ---")
    
    print("\nStep 1: User submits query")
    query = "What is the capital of France?"
    print(f"  Query: '{query}'")
    
    print("\nStep 2: Retrieve relevant documents")
    context = [
        "Paris is the capital of France and largest city.",
        "Located on the Seine River in northern France.",
        "Home to over 2 million people in city proper.",
    ]
    print(f"  Retrieved {len(context)} documents")
    
    print("\nStep 3: Generate answer using LLM")
    answer = "Paris is the capital and largest city of France, located on the Seine River."
    print(f"  Answer: '{answer}'")
    
    print("\nStep 4: Evaluate RAG output")
    evaluator = RAGASEvaluator()
    result = await evaluator.evaluate(
        query=query,
        answer=answer,
        context=context,
        query_id="workflow_example_1",
        metadata={"retrieval_count": len(context), "model": "gpt-4"},
    )
    
    print(f"  Evaluation complete")
    print(f"  Faithfulness: {result.faithfulness.score:.2%}")
    print(f"  Answer Relevancy: {result.answer_relevancy.score:.2%}")
    print(f"  Context Precision: {result.context_precision.precision:.2%}")
    print(f"  Context Recall: {result.context_recall.recall:.2%}")
    
    print("\nStep 5: Analyze results")
    if result.overall_score > 0.8:
        print(f"  ✓ High quality response (score: {result.overall_score:.2%})")
    elif result.overall_score > 0.6:
        print(f"  ~ Moderate quality response (score: {result.overall_score:.2%})")
    else:
        print(f"  ✗ Low quality response (score: {result.overall_score:.2%})")
    
    print("\nStep 6: Return result with evaluation metadata")
    print(f"  Return answer + quality scores to user")


async def example_evaluation_edge_cases():
    """
    Example 8: Edge cases in evaluation.

    Demonstrates handling of special cases.
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    print("\n" + "="*70)
    print("EXAMPLE 8: Edge Cases & Special Scenarios")
    print("="*70)

    evaluator = RAGASEvaluator()
    
    # Test 1: Empty answer
    print("\n--- Test 1: Empty Answer ---")
    result1 = await evaluator.evaluate(
        query="What is AI?",
        answer="",
        context=["AI is artificial intelligence"],
        query_id="edge_empty_1",
    )
    print(f"Overall score: {result1.overall_score:.2%} (expected low)")
    
    # Test 2: Very long answer
    print("\n--- Test 2: Very Long Answer ---")
    long_answer = " ".join(["Artificial intelligence"] * 100)
    result2 = await evaluator.evaluate(
        query="What is AI?",
        answer=long_answer,
        context=["AI is artificial intelligence"],
        query_id="edge_long_1",
    )
    print(f"Overall score: {result2.overall_score:.2%}")
    
    # Test 3: Completely off-topic answer
    print("\n--- Test 3: Off-Topic Answer ---")
    result3 = await evaluator.evaluate(
        query="What is AI?",
        answer="Bananas are yellow fruit that grow in tropical regions.",
        context=["AI is artificial intelligence"],
        query_id="edge_offtopic_1",
    )
    print(f"Overall score: {result3.overall_score:.2%} (expected very low)")


RAGAS_EVALUATION_EXPLANATION = """
RAGAS EVALUATION SYSTEM
=======================

Overview
--------
RAGAS (Retrieval-Augmented Generation Assessment System) is a framework
for evaluating RAG pipeline quality through four key metrics.

Four Core Metrics
-----------------

1. FAITHFULNESS (How grounded is the answer in context?)
   - Score: 0.0 to 1.0
   - Measures: Ratio of answer statements supported by context
   - High score means: Answer doesn't hallucinate information
   - Low score means: Answer contains unsupported claims
   
   Calculation:
   - Split answer into sentences
   - Check each sentence against context
   - Score = (supported sentences) / (total sentences)
   
   Use case: Prevent hallucination, ensure accuracy

2. ANSWER RELEVANCY (How well does answer address query?)
   - Score: 0.0 to 1.0
   - Measures: Ratio of answer sentences addressing query
   - High score means: Answer directly addresses question
   - Low score means: Answer is tangential or off-topic
   
   Calculation:
   - Extract key terms from query
   - Check answer sentences for those terms
   - Score = (relevant sentences) / (total sentences)
   
   Use case: Ensure answer quality, reduce noise

3. CONTEXT PRECISION (What fraction of context is relevant?)
   - Score: 0.0 to 1.0
   - Measures: Ratio of retrieved context related to query
   - High score means: Retrieved documents are all relevant
   - Low score means: Many irrelevant documents retrieved
   
   Calculation:
   - Check each retrieved document against query
   - Score = (relevant documents) / (total documents)
   
   Use case: Evaluate retrieval quality, optimize ranking

4. CONTEXT RECALL (What fraction of relevant context was retrieved?)
   - Score: 0.0 to 1.0
   - Measures: Coverage of information needed for answer
   - High score means: All necessary info was retrieved
   - Low score means: Missing relevant information
   
   Calculation:
   - Extract key information from answer
   - Check if information is in retrieved context
   - Score = (found info) / (total info needed)
   
   Use case: Detect missing information, improve completeness

Weighted Overall Score
-----------------------

Calculation: 
  Overall = (0.30 × Faithfulness) + 
            (0.25 × Answer Relevancy) + 
            (0.225 × Context Precision) + 
            (0.225 × Context Recall)

Weights explanation:
  - Faithfulness (30%): Most critical - prevents hallucination
  - Answer Relevancy (25%): Important - ensures quality
  - Context Precision (22.5%): Supports retrieval evaluation
  - Context Recall (22.5%): Ensures completeness

Score Interpretation
--------------------

Overall Score Ranges:
  > 0.9: Excellent - Production ready
  0.8-0.9: Good - Minor improvements needed
  0.7-0.8: Fair - Needs attention
  0.6-0.7: Poor - Significant issues
  < 0.6: Critical - Major problems

Metric-Specific Interpretation:

Faithfulness:
  > 0.85: Highly grounded, trustworthy
  0.7-0.85: Generally grounded, minor hallucinations
  < 0.7: Significant unsupported claims

Answer Relevancy:
  > 0.85: Directly addresses query
  0.7-0.85: Mostly relevant, some tangential
  < 0.7: Off-topic or incomplete

Context Precision:
  > 0.85: Retrieved documents highly relevant
  0.7-0.85: Mix of relevant and noise
  < 0.7: Many irrelevant documents

Context Recall:
  > 0.85: All information retrieved
  0.7-0.85: Most information retrieved
  < 0.7: Missing important information

Typical Improvements
--------------------

Low Faithfulness:
  → Use context verification before generation
  → Implement confidence thresholds
  → Fine-tune LLM prompts for grounding
  → Use retrieval-augmented generation better

Low Answer Relevancy:
  → Improve prompt engineering
  → Add query refinement/expansion
  → Use query-specific generation instructions
  → Filter irrelevant retrieved content

Low Context Precision:
  → Improve retrieval ranking
  → Use re-ranking (Cohere, CrossEncoder)
  → Implement semantic search
  → Better query understanding

Low Context Recall:
  → Expand top_k in retrieval
  → Use query expansion
  → Improve similarity metrics
  → Consider hybrid retrieval (semantic + keyword)

Integration Points
------------------

1. During Retrieval:
   - Evaluate on sample queries to validate retrieval quality
   - Monitor context precision and recall
   - Adjust top_k, threshold, ranking

2. After Generation:
   - Evaluate on output before returning to user
   - Store results for monitoring
   - Alert on low scores

3. Batch Evaluation:
   - Test dataset of 50-100 queries
   - Calculate statistics
   - Identify systemic issues

4. Continuous Monitoring:
   - Evaluate every query (sampling for performance)
   - Track trends over time
   - Detect degradation

Storage Format
--------------

Each evaluation stored as JSON:

{
  "query_id": "query_123",
  "query": "What is AI?",
  "answer": "AI is artificial intelligence...",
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
  "metadata": {"model": "gpt-4", "retrieval_time": 0.5}
}

Evaluation Log:
- Individual results: ./data/evaluations/{query_id}.json
- Aggregated log: ./data/evaluations/evaluation_log.jsonl

API Endpoints
-------------

1. POST /evaluation/evaluate
   Request: Query, Answer, Context
   Response: EvaluationResult with all 4 metrics
   
2. GET /evaluation/stats
   Returns: Average, min, max scores across all evaluations
   
3. GET /evaluation/history
   Returns: Recent evaluations (paginated, default 10)

Best Practices
--------------

1. Evaluate on representative queries
   - Use real user queries
   - Include diverse query types
   - Test edge cases

2. Set acceptance thresholds
   - Faithfulness > 0.85 (no hallucination)
   - Answer Relevancy > 0.80 (direct answer)
   - Context Precision > 0.75 (relevant docs)
   - Context Recall > 0.80 (complete info)

3. Monitor continuously
   - Track scores over time
   - Alert on degradation
   - Identify patterns in failures

4. Use for optimization
   - Profile which metric is weak
   - Target improvements
   - Re-evaluate after changes

5. Establish baselines
   - Evaluate current system
   - Set improvement goals
   - Track progress

Limitations
-----------

- Heuristic-based (simple keyword matching)
- No true semantic understanding
- Sentence-based granularity
- May not catch subtle hallucinations
- Entity-level accuracy not evaluated

Future Enhancements
-------------------

- Use actual LLM for evaluation (GPT-4 as judge)
- Fine-tuned models for evaluation metrics
- Question-answer pair generation
- Semantic understanding improvements
- Support for different languages
- Domain-specific evaluation metrics
- Confidence calibration
"""

print(RAGAS_EVALUATION_EXPLANATION)


async def main():
    """Run all RAGAS evaluation examples."""
    print("\n" + "="*70)
    print("RAGAS EVALUATION SYSTEM EXAMPLES")
    print("="*70)

    await example_faithfulness_evaluation()
    await example_answer_relevancy_evaluation()
    await example_context_precision_evaluation()
    await example_context_recall_evaluation()
    await example_complete_rag_evaluation()
    await example_evaluation_statistics()
    await example_integration_with_retrieval()
    await example_evaluation_edge_cases()

    print("\n" + "="*70)
    print("EVALUATION SYSTEM EXPLANATION")
    print("="*70)
    print(RAGAS_EVALUATION_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
