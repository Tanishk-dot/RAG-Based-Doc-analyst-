# Phase 6 Vector Storage Examples

Practical examples for storing, retrieving, and managing embeddings with ChromaDB.

## Table of Contents

1. [Basic Storage Operations](#basic-storage-operations)
2. [Retrieval Operations](#retrieval-operations)
3. [Metadata Filtering](#metadata-filtering)
4. [Batch Operations](#batch-operations)
5. [Collection Management](#collection-management)
6. [Full Pipeline Examples](#full-pipeline-examples)
7. [Error Handling](#error-handling)
8. [Performance Optimization](#performance-optimization)

---

## Basic Storage Operations

### Example 1: Store Single Document Embeddings

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor
from app.embedding import Embedding

async def store_document():
    # Initialize processor
    processor = VectorStorageProcessor(db_path="./data/chroma")
    
    # Simulated embedding result from Phase 5
    embeddings = [
        Embedding(
            chunk_id="doc001-chunk-0001",
            text="Introduction to machine learning fundamentals.",
            vector=[0.1234] * 1024,  # BGE Large 1024D vector
            model="BAAI/bge-large-en-v1.5",
            dimension=1024,
        ),
        Embedding(
            chunk_id="doc001-chunk-0002",
            text="Supervised learning algorithms and their applications.",
            vector=[0.5678] * 1024,
            model="BAAI/bge-large-en-v1.5",
            dimension=1024,
        ),
    ]
    
    # Create embedding result object
    from unittest.mock import MagicMock
    doc_result = MagicMock()
    doc_result.document_id = "doc001"
    doc_result.document_source = "ml_fundamentals.pdf"
    doc_result.total_chunks = 2
    doc_result.embeddings = embeddings
    
    # Store embeddings
    result = await processor.store_document_embeddings(
        doc_result,
        section="Chapter 1: Fundamentals"
    )
    
    print(f"Storage Result:")
    print(f"  Success: {result.success}")
    print(f"  Stored: {result.stored_count}")
    print(f"  Failed: {result.failed_count}")
    print(f"  Time: {result.storage_time_ms:.2f}ms")
    
    return result

# Run example
if __name__ == "__main__":
    result = asyncio.run(store_document())
```

### Example 2: Store with Direct Storage API

```python
import asyncio
from app.retrieval import ChromaDBStorage, VectorMetadata

async def store_directly():
    storage = ChromaDBStorage(
        db_path="./data/chroma",
        collection_name="research_papers"
    )
    
    # Prepare embeddings with metadata
    embeddings_to_store = [
        {
            "chunk_id": "paper-001-chunk-0001",
            "text": "Abstract: This paper introduces a novel approach...",
            "vector": [0.234, 0.567, ...] * 1024,  # 1024D vector
            "metadata": VectorMetadata(
                chunk_id="paper-001-chunk-0001",
                document_id="paper-001",
                source_file="research_paper.pdf",
                page_number=1,
                section="Abstract",
                chunk_index=0,
                total_chunks=25,
            ).to_dict(),
            "model": "BAAI/bge-large-en-v1.5",
        }
    ]
    
    result = await storage.store_embeddings(embeddings_to_store)
    
    if result.success:
        print(f"✓ Successfully stored {result.stored_count} embeddings")
    else:
        print(f"✗ Storage failed: {result.error}")
    
    return result

asyncio.run(store_directly())
```

---

## Retrieval Operations

### Example 3: Semantic Similarity Search

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor

async def search_similar():
    processor = VectorStorageProcessor()
    
    # Query vector (from user query processing)
    query_text = "machine learning fundamentals"
    query_vector = [0.1234] * 1024  # This would come from Phase 5 embedding
    
    # Retrieve top-k similar vectors
    result = await processor.retrieve_similar(
        query_vector=query_vector,
        top_k=5,
        collection_name="research_papers"
    )
    
    if result.success:
        print(f"Found {result.retrieved_count} similar chunks:")
        print("-" * 80)
        
        for i, vector in enumerate(result.vectors, 1):
            print(f"\n{i}. {vector.chunk_id}")
            print(f"   Document: {vector.metadata.document_id}")
            print(f"   Page: {vector.metadata.page_number}")
            print(f"   Section: {vector.metadata.section}")
            print(f"   Similarity: {vector.similarity_score:.4f}")
            print(f"   Text: {vector.text[:100]}...")
        
        print(f"\nRetrieval time: {result.retrieval_time_ms:.2f}ms")
    else:
        print(f"Search failed: {result.error}")
    
    return result

asyncio.run(search_similar())
```

### Example 4: Retrieve by Chunk ID

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor

async def get_specific_chunk():
    processor = VectorStorageProcessor()
    
    # Get exact chunk
    result = await processor.retrieve_by_id(
        chunk_id="paper-001-chunk-0005",
        collection_name="research_papers"
    )
    
    if result.success and result.vectors:
        vector = result.vectors[0]
        print(f"Chunk Found: {vector.chunk_id}")
        print(f"Document: {vector.metadata.document_id}")
        print(f"Page: {vector.metadata.page_number}")
        print(f"Section: {vector.metadata.section}")
        print(f"Text: {vector.text}")
    else:
        print("Chunk not found")
    
    return result

asyncio.run(get_specific_chunk())
```

### Example 5: Retrieve All Chunks for Document

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor

async def get_all_document_chunks():
    processor = VectorStorageProcessor()
    
    # Get all chunks for a document
    result = await processor.retrieve_by_document(
        document_id="paper-001",
        collection_name="research_papers"
    )
    
    print(f"Retrieved {result.retrieved_count} chunks for document paper-001")
    print(f"Retrieval time: {result.retrieval_time_ms:.2f}ms")
    
    # Group by section
    sections = {}
    for vector in result.vectors:
        section = vector.metadata.section or "Unknown"
        if section not in sections:
            sections[section] = []
        sections[section].append(vector)
    
    print("\nChunks by section:")
    for section, chunks in sections.items():
        print(f"\n{section}: {len(chunks)} chunks")
        for chunk in chunks[:3]:  # Show first 3
            print(f"  - {chunk.chunk_id}")
    
    return result

asyncio.run(get_all_document_chunks())
```

---

## Metadata Filtering

### Example 6: Filter by Page Number

```python
import asyncio
from app.retrieval import ChromaDBStorage

async def filter_by_page():
    storage = ChromaDBStorage()
    
    # Search with page filter
    query_vector = [0.1234] * 1024
    
    result = await storage.retrieve_similar(
        query_vector=query_vector,
        top_k=10,
        filters={"page_number": {"$gte": 10}}  # Pages 10+
    )
    
    if result.success:
        print(f"Found {result.retrieved_count} chunks from pages 10+")
        for vector in result.vectors:
            print(f"  Page {vector.metadata.page_number}: {vector.chunk_id}")
    
    return result

asyncio.run(filter_by_page())
```

### Example 7: Filter by Section

```python
import asyncio
from app.retrieval import ChromaDBStorage

async def filter_by_section():
    storage = ChromaDBStorage()
    
    # Search only in "Methods" section
    query_vector = [0.1234] * 1024
    
    result = await storage.retrieve_similar(
        query_vector=query_vector,
        top_k=5,
        filters={"section": {"$eq": "Methods"}}
    )
    
    print(f"Found {result.retrieved_count} chunks in Methods section")
    return result

asyncio.run(filter_by_section())
```

### Example 8: Complex Filtering

```python
import asyncio
from app.retrieval import ChromaDBStorage

async def complex_filter():
    storage = ChromaDBStorage()
    
    # Combine multiple filters
    query_vector = [0.1234] * 1024
    
    # Methods section, pages 15-50, specific document
    filters = {
        "$and": [
            {"section": {"$eq": "Methods"}},
            {"page_number": {"$gte": 15, "$lte": 50}},
            {"document_id": {"$eq": "paper-001"}}
        ]
    }
    
    result = await storage.retrieve_similar(
        query_vector=query_vector,
        top_k=10,
        filters=filters
    )
    
    print(f"Found {result.retrieved_count} filtered results")
    return result

asyncio.run(complex_filter())
```

---

## Batch Operations

### Example 9: Store Multiple Documents

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor

async def store_multiple_documents():
    processor = VectorStorageProcessor()
    
    documents = [
        {
            "id": "paper-001",
            "source": "research_paper.pdf",
            "embeddings": [...]  # From Phase 5
        },
        {
            "id": "paper-002",
            "source": "technical_report.pdf",
            "embeddings": [...]  # From Phase 5
        },
        {
            "id": "paper-003",
            "source": "thesis.pdf",
            "embeddings": [...]  # From Phase 5
        }
    ]
    
    results = []
    for doc in documents:
        from unittest.mock import MagicMock
        doc_result = MagicMock()
        doc_result.document_id = doc["id"]
        doc_result.document_source = doc["source"]
        doc_result.total_chunks = len(doc["embeddings"])
        doc_result.embeddings = doc["embeddings"]
        
        result = await processor.store_document_embeddings(doc_result)
        results.append(result)
        
        print(f"{doc['id']}: {result.stored_count} vectors stored")
    
    total_stored = sum(r.stored_count for r in results)
    print(f"\nTotal: {total_stored} vectors across {len(results)} documents")
    
    return results

asyncio.run(store_multiple_documents())
```

### Example 10: Batch Search

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor

async def batch_search():
    processor = VectorStorageProcessor()
    
    # Multiple queries
    queries = [
        ("machine learning", [0.123] * 1024),
        ("deep neural networks", [0.234] * 1024),
        ("transfer learning", [0.345] * 1024),
    ]
    
    results = []
    for query_text, query_vector in queries:
        result = await processor.retrieve_similar(
            query_vector=query_vector,
            top_k=3
        )
        results.append({
            "query": query_text,
            "count": result.retrieved_count,
            "vectors": result.vectors
        })
    
    for result in results:
        print(f"\nQuery: '{result['query']}'")
        print(f"Results: {result['count']}")
        for vector in result["vectors"]:
            print(f"  - {vector.chunk_id}: {vector.text[:50]}...")

asyncio.run(batch_search())
```

---

## Collection Management

### Example 11: Get Collection Statistics

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor

async def get_stats():
    processor = VectorStorageProcessor()
    
    stats = await processor.get_stats(collection_name="research_papers")
    
    print(f"Collection: {stats.name}")
    print(f"Documents: {stats.document_count}")
    print(f"Chunks: {stats.chunk_count}")
    print(f"Vectors: {stats.vector_count}")
    print(f"Dimension: {stats.dimension}")
    print(f"Created: {stats.created_at}")
    print(f"Updated: {stats.updated_at}")
    
    return stats

asyncio.run(get_stats())
```

### Example 12: List All Collections

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor

async def list_collections():
    processor = VectorStorageProcessor()
    
    collections = await processor.list_collections()
    
    print(f"Available collections ({len(collections)}):")
    for collection in collections:
        stats = await processor.get_stats(collection)
        print(f"  {collection}: {stats.vector_count} vectors")
    
    return collections

asyncio.run(list_collections())
```

---

## Full Pipeline Examples

### Example 13: Complete Document Processing Pipeline

```python
import asyncio
from app.ingestion.processor import (
    DocumentIngestionProcessor,
    DocumentChunkerProcessor,
    DocumentEmbeddingProcessor,
    VectorStorageProcessor,
)
from app.config import get_settings

async def full_pipeline():
    """Complete Phase 3-6 pipeline."""
    settings = get_settings()
    
    # Phase 3: Ingest document
    print("Phase 3: Ingesting document...")
    ingestion = DocumentIngestionProcessor()
    from pathlib import Path
    doc = await ingestion.ingest_document(Path("research.pdf"))
    print(f"✓ Extracted {len(doc['pages'])} pages")
    
    # Phase 4: Chunk document
    print("\nPhase 4: Chunking document...")
    chunker = DocumentChunkerProcessor()
    chunked_result = await chunker.chunk_document(
        document_id=doc["document_id"],
        content="\n".join([p["text"] for p in doc["pages"]]),
        metadata=doc["metadata"]
    )
    print(f"✓ Created {chunked_result.total_chunks} chunks")
    
    # Phase 5: Generate embeddings
    print("\nPhase 5: Generating embeddings...")
    embedder = DocumentEmbeddingProcessor()
    embedding_result = await embedder.embed_chunked_document(
        chunked_result.document,
        progress_callback=lambda p: print(f"  {p.percentage:.1f}% ({p.processed}/{p.total})")
    )
    print(f"✓ Generated {embedding_result.successful} embeddings")
    
    # Phase 6: Store in ChromaDB
    print("\nPhase 6: Storing in ChromaDB...")
    storage = VectorStorageProcessor()
    storage_result = await storage.store_document_embeddings(
        embedding_result,
        section="Full Document"
    )
    print(f"✓ Stored {storage_result.stored_count} vectors in {storage_result.storage_time_ms:.2f}ms")
    
    # Retrieve sample
    print("\nRetrieving sample...")
    sample = await storage.retrieve_by_document(doc["document_id"])
    print(f"✓ Retrieved {sample.retrieved_count} chunks")
    
    return {
        "document": doc,
        "chunks": chunked_result,
        "embeddings": embedding_result,
        "storage": storage_result,
        "retrieval": sample
    }

asyncio.run(full_pipeline())
```

### Example 14: RAG Query Pipeline

```python
import asyncio
from app.embedding import EmbeddingGenerator
from app.ingestion.processor import VectorStorageProcessor

async def rag_query(user_query: str):
    """Complete RAG query: embed query and retrieve similar chunks."""
    
    # Initialize processors
    embedder_config = MagicMock()
    embedder = EmbeddingGenerator(embedder_config)
    storage = VectorStorageProcessor()
    
    print(f"User Query: {user_query}")
    print("-" * 80)
    
    # Step 1: Embed query
    print("\n1. Embedding query...")
    query_embedding = await embedder.embed_single(
        chunk_id="query",
        text=user_query
    )
    print(f"✓ Query embedded to 1024D vector")
    
    # Step 2: Search similar
    print("\n2. Searching for similar chunks...")
    results = await storage.retrieve_similar(
        query_vector=query_embedding.vector,
        top_k=5,
        collection_name="research_papers"
    )
    print(f"✓ Found {results.retrieved_count} similar chunks")
    
    # Step 3: Display results
    print("\n3. Retrieval Results:")
    print("-" * 80)
    for i, vector in enumerate(results.vectors, 1):
        print(f"\n{i}. {vector.chunk_id} (Similarity: {vector.similarity_score:.4f})")
        print(f"   Source: {vector.metadata.source_file} (Page {vector.metadata.page_number})")
        print(f"   Section: {vector.metadata.section}")
        print(f"   Content: {vector.text[:150]}...")
    
    return results

# Example usage
asyncio.run(rag_query("What are the main applications of machine learning?"))
```

---

## Error Handling

### Example 15: Comprehensive Error Handling

```python
import asyncio
from app.ingestion.processor import VectorStorageProcessor
from app.config.exceptions import DocumentProcessingError

async def safe_store_with_errors():
    """Store with comprehensive error handling."""
    
    try:
        processor = VectorStorageProcessor()
        
        # Simulate problematic embeddings
        embeddings = [...]  # Your embeddings
        
        result = await processor.storage.store_embeddings(embeddings)
        
        if result.success:
            print(f"✓ Stored {result.stored_count} vectors")
            if result.failed_count > 0:
                print(f"⚠ {result.failed_count} vectors failed")
                print(f"Failed IDs: {result.failed_chunk_ids}")
        else:
            print(f"✗ Storage failed: {result.error}")
            if hasattr(result, 'error_details'):
                print(f"Details: {result.error_details}")
    
    except DocumentProcessingError as e:
        print(f"✗ Document processing error: {e}")
    except ConnectionError as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()

asyncio.run(safe_store_with_errors())
```

### Example 16: Retry with Exponential Backoff

```python
import asyncio
import random
from app.ingestion.processor import VectorStorageProcessor

async def store_with_retry(embeddings, max_retries=3):
    """Store with exponential backoff retry."""
    
    processor = VectorStorageProcessor()
    
    for attempt in range(max_retries):
        try:
            result = await processor.storage.store_embeddings(embeddings)
            
            if result.success:
                print(f"✓ Success on attempt {attempt + 1}")
                return result
            else:
                print(f"✗ Attempt {attempt + 1} failed: {result.error}")
        
        except Exception as e:
            print(f"✗ Attempt {attempt + 1} error: {e}")
        
        if attempt < max_retries - 1:
            # Exponential backoff: 1s, 2s, 4s
            wait_time = 2 ** attempt
            print(f"Retrying in {wait_time}s...")
            await asyncio.sleep(wait_time)
    
    print("✗ All retries exhausted")
    return None

# Usage
asyncio.run(store_with_retry([...], max_retries=3))
```

---

## Performance Optimization

### Example 17: Optimize Batch Size

```python
import asyncio
import time
from app.ingestion.processor import VectorStorageProcessor

async def find_optimal_batch_size():
    """Test different batch sizes for performance."""
    
    processor = VectorStorageProcessor()
    
    batch_sizes = [10, 25, 50, 100]
    
    print(f"{'Batch Size':<15} {'Time (ms)':<15} {'Throughput':<15}")
    print("-" * 45)
    
    for batch_size in batch_sizes:
        # Create test batch
        embeddings = [
            {
                "chunk_id": f"test-{i}",
                "text": "Sample text",
                "vector": [0.1] * 1024,
                "metadata": {...},
                "model": "BAAI/bge-large-en-v1.5"
            }
            for i in range(batch_size)
        ]
        
        # Time storage
        start = time.time()
        result = await processor.storage.store_embeddings(embeddings)
        elapsed = (time.time() - start) * 1000
        
        throughput = batch_size / (elapsed / 1000)
        print(f"{batch_size:<15} {elapsed:<15.2f} {throughput:<15.1f} emb/s")

asyncio.run(find_optimal_batch_size())
```

### Example 18: Monitor Retrieval Performance

```python
import asyncio
import statistics
from app.ingestion.processor import VectorStorageProcessor

async def benchmark_retrieval():
    """Benchmark retrieval performance."""
    
    processor = VectorStorageProcessor()
    
    # Multiple queries
    queries = [[0.1 + i*0.001] * 1024 for i in range(10)]
    times = []
    
    print("Benchmarking retrieval performance...")
    print("-" * 50)
    
    for i, query in enumerate(queries):
        result = await processor.retrieve_similar(query, top_k=5)
        times.append(result.retrieval_time_ms)
        print(f"Query {i+1}: {result.retrieval_time_ms:.2f}ms ({result.retrieved_count} results)")
    
    print("\nStatistics:")
    print(f"  Min: {min(times):.2f}ms")
    print(f"  Max: {max(times):.2f}ms")
    print(f"  Mean: {statistics.mean(times):.2f}ms")
    print(f"  Median: {statistics.median(times):.2f}ms")

asyncio.run(benchmark_retrieval())
```

---

## Summary

These examples demonstrate:
- ✅ Basic CRUD operations on vectors
- ✅ Metadata filtering and search
- ✅ Batch processing
- ✅ Collection management
- ✅ Complete pipelines (Phases 3-6)
- ✅ RAG query workflows
- ✅ Error handling and retry strategies
- ✅ Performance monitoring

For more details, see [STORAGE_ENGINE.md](STORAGE_ENGINE.md)
