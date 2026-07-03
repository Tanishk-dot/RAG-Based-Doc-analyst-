"""
Generate sample evaluation data for dashboard testing.

Usage:
  python generate_dashboard_data.py [num_samples]

This script creates realistic evaluation data for testing the dashboard.
"""

import asyncio
import json
from pathlib import Path
from datetime import datetime, timedelta
import random
import sys


async def generate_sample_evaluations(num_samples: int = 20):
    """
    Generate sample evaluation data.

    Args:
        num_samples: Number of evaluation samples to generate
    """
    from app.evaluation.ragas_evaluator import RAGASEvaluator

    evaluator = RAGASEvaluator(storage_path="./data/evaluations")

    # Sample queries and answers
    samples = [
        {
            "query": "What is machine learning?",
            "answer": "Machine learning is a subset of artificial intelligence that enables systems to learn from data without explicit programming. It uses algorithms to analyze patterns and make predictions.",
            "context": [
                "Machine learning is a field of AI that focuses on enabling computers to learn from data.",
                "ML algorithms improve their performance as they are exposed to more data.",
                "Common ML approaches include supervised learning, unsupervised learning, and reinforcement learning.",
            ],
        },
        {
            "query": "How do neural networks work?",
            "answer": "Neural networks are inspired by biological neurons and process information through interconnected nodes. Each node applies an activation function to weighted inputs, and the network learns by adjusting weights during training.",
            "context": [
                "Neural networks consist of layers of interconnected nodes or 'neurons'.",
                "Each neuron receives inputs, applies weights and bias, then applies an activation function.",
                "Training adjusts weights to minimize error through backpropagation.",
            ],
        },
        {
            "query": "What are the benefits of cloud computing?",
            "answer": "Cloud computing provides scalability, cost efficiency, accessibility, and flexibility. Organizations can scale resources on-demand, reduce infrastructure costs, access services from anywhere, and choose from various deployment models.",
            "context": [
                "Cloud computing allows organizations to scale computing resources on-demand.",
                "It reduces capital expenditure by eliminating need for physical servers.",
                "Services are accessible from anywhere with internet connection.",
                "Multiple deployment models: public, private, hybrid cloud.",
            ],
        },
        {
            "query": "Explain blockchain technology",
            "answer": "Blockchain is a distributed ledger technology that records transactions in cryptographically linked blocks. Each block contains data, a hash, and the previous block's hash, ensuring immutability and transparency across a decentralized network.",
            "context": [
                "Blockchain is a distributed database that maintains a continuously growing list of records.",
                "Each block contains transaction data and a cryptographic hash of the previous block.",
                "Consensus mechanisms ensure agreement on the ledger state.",
                "Decentralization makes blockchain resistant to censorship and single points of failure.",
            ],
        },
        {
            "query": "What is natural language processing?",
            "answer": "Natural language processing (NLP) is a field of AI that focuses on enabling computers to understand and process human language. It involves techniques like tokenization, sentiment analysis, and machine translation.",
            "context": [
                "NLP is a subfield of artificial intelligence focused on language understanding.",
                "Key tasks include text classification, sentiment analysis, and machine translation.",
                "Modern NLP uses deep learning models like transformers and BERT.",
            ],
        },
    ]

    storage_path = Path("./data/evaluations")
    storage_path.mkdir(parents=True, exist_ok=True)

    print(f"Generating {num_samples} sample evaluations...")

    for i in range(num_samples):
        # Select random sample
        sample = random.choice(samples)

        # Add some noise to create variation
        noise_level = random.uniform(0.0, 0.2)

        # Slightly modify answer occasionally
        if random.random() < noise_level:
            sample["answer"] = sample["answer"][:80] + "..."

        # Generate metadata with realistic values
        metadata = {
            "retrieval_latency_ms": random.randint(20, 200),
            "retrieved_chunks": random.randint(3, 8),
            "confidence_score": random.uniform(0.6, 0.95),
            "citation_count": random.randint(1, 5),
            "model": random.choice(["gpt-4", "gpt-3.5-turbo"]),
            "reranking": random.choice([True, False]),
        }

        # Create query_id
        query_id = f"sample_{i+1:03d}"

        # Evaluate
        try:
            result = await evaluator.evaluate(
                query=sample["query"],
                answer=sample["answer"],
                context=sample["context"],
                query_id=query_id,
                metadata=metadata,
            )

            print(f"  [{i+1}/{num_samples}] {query_id}: {result.overall_score:.2%}")

        except Exception as e:
            print(f"  [{i+1}/{num_samples}] {query_id}: ERROR - {e}")

    print(f"\n✓ Generated {num_samples} evaluations in ./data/evaluations/")
    print(f"  Run: streamlit run dashboard.py")


if __name__ == "__main__":
    num_samples = int(sys.argv[1]) if len(sys.argv) > 1 else 20

    print("="*70)
    print("GENERATING SAMPLE EVALUATION DATA FOR DASHBOARD")
    print("="*70)

    asyncio.run(generate_sample_evaluations(num_samples))

    print("\n" + "="*70)
    print("NEXT STEPS:")
    print("  1. streamlit run dashboard.py")
    print("  2. Open http://localhost:8501")
    print("  3. View generated evaluation data")
    print("="*70)
