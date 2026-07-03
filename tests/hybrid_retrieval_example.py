"""
Example usage of hybrid retrieval combining BM25 and vector search.

Demonstrates configurable weighting for merged top-k results ranked by relevance.
"""

import asyncio
from app.retrieval.retriever import UnifiedRetriever, RetrievalMode


async def example_hybrid_retrieval():
    """
    Example: Hybrid retrieval with configurable weights.
    
    Combines:
    - Vector search (semantic similarity) 60% weight
    - BM25 search (keyword matching) 40% weight
    
    Returns merged top-10 results ranked by combined relevance score.
    """
    
    # Initialize retriever
    retriever = UnifiedRetriever()
    
    # Example query and embedding (1024D for BGE Large)
    query = "machine learning algorithms"
    query_vector = [0.1] * 1024  # Placeholder - would be actual embedding
    
    # ============ Example 1: Default Weighting (60% vector, 40% keyword) ============
    result = await retriever.retrieve_hybrid(
        query=query,
        query_vector=query_vector,
        top_k=10,
        vector_weight=0.6,      # Vector similarity importance
        keyword_weight=0.4,      # Keyword matching importance
    )
    
    print("=== Hybrid Retrieval (Default: 60% Vector, 40% Keyword) ===")
    print(f"Success: {result.success}")
    print(f"Retrieved: {result.retrieved_count} chunks")
    print(f"Vector results: {result.vector_count}, Keyword results: {result.keyword_count}")
    print(f"Time: {result.retrieval_time_ms:.2f}ms\n")
    
    for chunk in result.chunks:
        print(f"Rank {chunk.rank}: {chunk.chunk_id}")
        print(f"  Vector Score: {chunk.vector_score:.4f}")
        print(f"  Keyword Score: {chunk.keyword_score:.4f}")
        print(f"  Final Score: {chunk.final_score:.4f}")
        print(f"  Text: {chunk.text[:80]}...\n")
    
    # ============ Example 2: Vector-Heavy Weighting (80% vector, 20% keyword) ============
    result_vector_heavy = await retriever.retrieve_hybrid(
        query=query,
        query_vector=query_vector,
        top_k=10,
        vector_weight=0.8,      # Prioritize semantic similarity
        keyword_weight=0.2,      # Less importance to keyword matching
    )
    
    print("\n=== Hybrid Retrieval (Vector-Heavy: 80% Vector, 20% Keyword) ===")
    print(f"Retrieved: {result_vector_heavy.retrieved_count} chunks")
    print(f"Note: Same documents may rank differently with different weights\n")
    
    # ============ Example 3: Keyword-Heavy Weighting (30% vector, 70% keyword) ============
    result_keyword_heavy = await retriever.retrieve_hybrid(
        query=query,
        query_vector=query_vector,
        top_k=10,
        vector_weight=0.3,      # Less importance to semantic similarity
        keyword_weight=0.7,      # Prioritize exact keyword matching
    )
    
    print("\n=== Hybrid Retrieval (Keyword-Heavy: 30% Vector, 70% Keyword) ===")
    print(f"Retrieved: {result_keyword_heavy.retrieved_count} chunks")
    print(f"Note: BM25 exact matches now ranked higher\n")
    
    # ============ Example 4: With Similarity Thresholds ============
    result_with_threshold = await retriever.retrieve_hybrid(
        query=query,
        query_vector=query_vector,
        top_k=10,
        vector_weight=0.6,
        keyword_weight=0.4,
        vector_threshold=0.5,    # Only vector results > 0.5 similarity
        keyword_threshold=0.0,   # No keyword threshold
    )
    
    print("\n=== Hybrid Retrieval with Vector Threshold (0.5) ===")
    print(f"Retrieved: {result_with_threshold.retrieved_count} chunks")
    print(f"Note: Low-confidence vector results filtered out\n")


async def example_unified_retrieval():
    """
    Example: Using unified retrieve() method for all retrieval modes.
    """
    
    retriever = UnifiedRetriever()
    
    query = "neural networks"
    query_vector = [0.1] * 1024
    
    # Hybrid mode (combines both)
    hybrid_result = await retriever.retrieve(
        query=query,
        query_vector=query_vector,
        top_k=5,
        mode=RetrievalMode.HYBRID,
        vector_weight=0.6,
        keyword_weight=0.4,
        similarity_threshold=0.0,
    )
    
    print("=== Unified Retrieve: Hybrid Mode ===")
    print(f"Mode: {hybrid_result.mode}")
    print(f"Results: {hybrid_result.retrieved_count}\n")
    
    # Vector-only mode
    vector_result = await retriever.retrieve(
        query_vector=query_vector,
        top_k=5,
        mode=RetrievalMode.VECTOR_ONLY,
        similarity_threshold=0.3,
    )
    
    print("=== Unified Retrieve: Vector-Only Mode ===")
    print(f"Mode: {vector_result.mode}")
    print(f"Results: {vector_result.retrieved_count}\n")
    
    # Keyword-only mode
    keyword_result = await retriever.retrieve(
        query=query,
        top_k=5,
        mode=RetrievalMode.KEYWORD_ONLY,
    )
    
    print("=== Unified Retrieve: Keyword-Only Mode ===")
    print(f"Mode: {keyword_result.mode}")
    print(f"Results: {keyword_result.retrieved_count}\n")


# ============ Score Fusion Algorithm Explanation ============
"""
SCORE FUSION ALGORITHM:

1. Parallel Retrieval:
   - Vector search returns top-k vectors with cosine similarity scores
   - BM25 search returns top-k chunks with BM25 ranking scores

2. Score Normalization:
   - Vector scores: normalized to 0-1 range (divide by max)
   - Keyword scores: normalized to 0-1 range (divide by max)

3. Weight Normalization:
   - Total weight = vector_weight + keyword_weight
   - Normalized vector_weight = vector_weight / total_weight
   - Normalized keyword_weight = keyword_weight / total_weight
   - Ensures weights sum to 1.0 for consistency

4. Score Fusion:
   For each chunk:
   - If in both results:
     final_score = (vector_score × vector_weight) + (keyword_score × keyword_weight)
   - If in vector only:
     final_score = vector_score × vector_weight
   - If in keyword only:
     final_score = keyword_score × keyword_weight

5. Top-K Selection:
   - Sort all chunks by final_score (descending)
   - Take top-k chunks
   - Assign ranks 1 to k

CONFIGURABLE PARAMETERS:

- vector_weight (0.0-1.0): Importance of vector similarity
  * Higher = prioritize semantic meaning
  * Lower = rely more on keyword matching
  
- keyword_weight (0.0-1.0): Importance of keyword matching
  * Higher = prioritize exact keyword matches
  * Lower = rely more on semantic similarity

- top_k: Maximum merged results (before threshold filtering)

- vector_threshold: Minimum vector similarity score (0.0 = no filter)
  
- keyword_threshold: Minimum BM25 score (0.0 = no filter)

PRACTICAL EXAMPLES:

Default (0.6 / 0.4):
- General-purpose retrieval
- Balanced semantic and keyword relevance

Semantic Heavy (0.8 / 0.2):
- Find conceptually similar content
- Useful for "find documents like this"

Keyword Heavy (0.3 / 0.7):
- Prioritize exact term matches
- Useful for specific entity/terminology search

With Thresholds:
- Filter low-confidence results
- Improve result quality at cost of fewer results
"""


if __name__ == "__main__":
    # Run examples
    asyncio.run(example_hybrid_retrieval())
    asyncio.run(example_unified_retrieval())
