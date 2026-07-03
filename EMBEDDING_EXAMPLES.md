# Embedding Generation Examples - Phase 5

**20+ Practical Examples for BGE Large Embeddings**

---

## 1. Basic Single Embedding

```python
import asyncio
from app.embedding import EmbeddingGenerator

async def example_1():
    """Generate embedding for a single chunk."""
    generator = EmbeddingGenerator()
    
    result = await generator.embed_single(
        chunk_id="chunk-001",
        text="This is a sample text to embed."
    )
    
    if result.success:
        embedding = result.embedding
        print(f"Chunk ID: {embedding.chunk_id}")
        print(f"Vector dimension: {embedding.dimension}")
        print(f"First 5 values: {embedding.vector[:5]}")
        print(f"Magnitude: {embedding.magnitude:.4f}")
    else:
        print(f"Error: {result.error}")

# Run
asyncio.run(example_1())
```

---

## 2. Batch Embedding with Default Config

```python
async def example_2():
    """Generate embeddings for multiple chunks."""
    generator = EmbeddingGenerator()
    
    chunks = [
        {"chunk_id": "chunk-001", "text": "Machine learning is a subset of AI."},
        {"chunk_id": "chunk-002", "text": "Embeddings are dense vector representations."},
        {"chunk_id": "chunk-003", "text": "BGE models are trained on large datasets."},
    ]
    
    batch = await generator.embed_batch(chunks)
    
    print(f"Total: {batch.total_count}")
    print(f"Successful: {batch.successful_count}")
    print(f"Failed: {batch.failed_count}")
    print(f"Success rate: {batch.success_rate:.1f}%")
    print(f"Time: {batch.processing_time_ms:.2f}ms")
    
    for embedding in batch.embeddings:
        print(f"  - {embedding.chunk_id}: {embedding.dimension}D")

asyncio.run(example_2())
```

---

## 3. Custom Configuration

```python
from app.embedding import EmbeddingConfig, EmbeddingModel

async def example_3():
    """Configure embeddings with custom settings."""
    config = EmbeddingConfig(
        model=EmbeddingModel.BGE_LARGE,
        batch_size=64,
        device="cpu",
        normalize_embeddings=True,
        max_retries=5,
    )
    
    generator = EmbeddingGenerator(config)
    
    result = await generator.embed_single(
        chunk_id="test",
        text="Custom config embedding"
    )
    
    if result.success:
        print(f"Model: {result.embedding.model}")
        print(f"Dimension: {result.embedding.dimension}")

asyncio.run(example_3())
```

---

## 4. GPU Acceleration

```python
async def example_4():
    """Use GPU (CUDA) for faster embeddings."""
    config = EmbeddingConfig(
        device="cuda",  # Use GPU
        batch_size=128,  # Larger batch on GPU
        show_progress_bar=True,
    )
    
    generator = EmbeddingGenerator(config)
    
    chunks = [
        {"chunk_id": f"chunk-{i:04d}", "text": f"Sample text {i}"}
        for i in range(100)
    ]
    
    batch = await generator.embed_batch(chunks)
    print(f"Generated {batch.successful_count} embeddings on GPU")
    print(f"Time: {batch.processing_time_ms:.2f}ms")

asyncio.run(example_4())
```

---

## 5. Progress Tracking

```python
from app.embedding import EmbeddingProgress

async def example_5():
    """Track embedding generation progress."""
    def progress_callback(progress: EmbeddingProgress):
        percentage = progress.percentage
        elapsed = progress.elapsed_time_sec
        remaining = progress.estimated_remaining_sec
        
        print(f"\rProgress: {percentage:.0f}% "
              f"({progress.processed}/{progress.total}) "
              f"| Elapsed: {elapsed:.1f}s | ETA: {remaining:.1f}s",
              end="")
    
    config = EmbeddingConfig(batch_size=32)
    generator = EmbeddingGenerator(config)
    
    chunks = [
        {"chunk_id": f"chunk-{i:04d}", "text": f"Text {i}"}
        for i in range(1000)
    ]
    
    batch = await generator.embed_batch(chunks, progress_callback)
    print(f"\n\nCompleted: {batch.successful_count}/{batch.total_count}")

asyncio.run(example_5())
```

---

## 6. Retry Strategy - Exponential Backoff

```python
from app.embedding import RetryStrategy

async def example_6():
    """Configure exponential backoff retry strategy."""
    config = EmbeddingConfig(
        retry_strategy=RetryStrategy.EXPONENTIAL,
        initial_retry_delay=0.5,  # 0.5s, 1s, 2s, 4s
        max_retry_delay=30.0,
        max_retries=4,
    )
    
    generator = EmbeddingGenerator(config)
    
    # Exponential backoff delays:
    # Attempt 1 fails → Wait 0.5s
    # Attempt 2 fails → Wait 1.0s
    # Attempt 3 fails → Wait 2.0s
    # Attempt 4 succeeds
    
    result = await generator.embed_single(
        chunk_id="test",
        text="Text with retry"
    )

asyncio.run(example_6())
```

---

## 7. Retry Strategy - Linear Backoff

```python
async def example_7():
    """Configure linear backoff retry strategy."""
    config = EmbeddingConfig(
        retry_strategy=RetryStrategy.LINEAR,
        initial_retry_delay=1.0,  # 1s, 2s, 3s, 4s
        max_retries=3,
    )
    
    generator = EmbeddingGenerator(config)
    
    result = await generator.embed_single(
        chunk_id="test",
        text="Text with linear retry"
    )

asyncio.run(example_7())
```

---

## 8. Retry Strategy - Fixed Delay

```python
async def example_8():
    """Configure fixed delay retry strategy."""
    config = EmbeddingConfig(
        retry_strategy=RetryStrategy.FIXED,
        initial_retry_delay=2.0,  # Always 2s
        max_retries=3,
    )
    
    generator = EmbeddingGenerator(config)
    
    result = await generator.embed_single(
        chunk_id="test",
        text="Text with fixed retry"
    )

asyncio.run(example_8())
```

---

## 9. Document Embedding (Single Document)

```python
async def example_9():
    """Generate embeddings for all chunks in a document."""
    generator = EmbeddingGenerator()
    
    chunks = [
        {"chunk_id": "doc-001-chunk-0001", "text": "First paragraph..."},
        {"chunk_id": "doc-001-chunk-0002", "text": "Second paragraph..."},
        {"chunk_id": "doc-001-chunk-0003", "text": "Third paragraph..."},
    ]
    
    doc_result = await generator.embed_document_chunks(
        document_id="doc-001",
        document_source="document.pdf",
        chunks=chunks,
    )
    
    print(f"Document: {doc_result.document_source}")
    print(f"Total chunks: {doc_result.total_chunks}")
    print(f"Successful: {doc_result.successful_chunks}")
    print(f"Success rate: {doc_result.success_rate:.1f}%")
    print(f"Time: {doc_result.processing_time_ms:.2f}ms")

asyncio.run(example_9())
```

---

## 10. Document Embedding with Progress

```python
async def example_10():
    """Embed document chunks with progress tracking."""
    def progress_callback(progress):
        print(f"Progress: {progress.percentage:.0f}%")
    
    generator = EmbeddingGenerator()
    
    chunks = [
        {"chunk_id": f"doc-001-chunk-{i:04d}", "text": f"Chunk {i}"}
        for i in range(50)
    ]
    
    result = await generator.embed_document_chunks(
        document_id="doc-001",
        document_source="large_document.pdf",
        chunks=chunks,
        progress_callback=progress_callback,
    )
    
    print(f"Embeddings generated: {result.successful_chunks}/{result.total_chunks}")

asyncio.run(example_10())
```

---

## 11. Error Handling

```python
from app.config.exceptions import DocumentProcessingError

async def example_11():
    """Handle embedding errors gracefully."""
    generator = EmbeddingGenerator()
    
    try:
        result = await generator.embed_single(
            chunk_id="test",
            text="Text to embed"
        )
        
        if result.success:
            print(f"Success: {result.embedding.dimension}D embedding")
        else:
            print(f"Failed: {result.error}")
            print(f"Details: {result.error_details}")
            print(f"Retries: {result.retry_count}")
    
    except DocumentProcessingError as e:
        print(f"Critical error: {e}")

asyncio.run(example_11())
```

---

## 12. Batch with Partial Failures

```python
async def example_12():
    """Handle partial failures in batch processing."""
    generator = EmbeddingGenerator()
    
    chunks = [
        {"chunk_id": "chunk-001", "text": "Valid text 1"},
        {"chunk_id": "chunk-002", "text": "Valid text 2"},
        {"chunk_id": "chunk-003", "text": "Valid text 3"},
    ]
    
    batch = await generator.embed_batch(chunks)
    
    if batch.failed_count > 0:
        print(f"Failed chunks: {batch.failed_chunk_ids}")
        
        # Retry failed chunks
        failed_chunks = [c for c in chunks 
                        if c["chunk_id"] in batch.failed_chunk_ids]
        
        retry_batch = await generator.embed_batch(failed_chunks)
        print(f"Retry success: {retry_batch.successful_count}/{len(failed_chunks)}")

asyncio.run(example_12())
```

---

## 13. Batch Embedding Serialization

```python
import json

async def example_13():
    """Serialize embeddings to JSON."""
    generator = EmbeddingGenerator()
    
    chunks = [
        {"chunk_id": "chunk-001", "text": "Text 1"},
        {"chunk_id": "chunk-002", "text": "Text 2"},
    ]
    
    batch = await generator.embed_batch(chunks)
    
    # Convert to dictionary
    batch_dict = batch.to_dict()
    
    # Serialize to JSON
    json_str = json.dumps(batch_dict, indent=2)
    print(json_str[:500])  # Print first 500 chars
    
    # Or per-embedding
    for embedding in batch.embeddings:
        embed_json = json.dumps(embedding.to_dict())
        print(f"Embedding size: {len(embed_json)} chars")

asyncio.run(example_13())
```

---

## 14. Vector Similarity Check

```python
def cosine_similarity(vec1, vec2):
    """Calculate cosine similarity between vectors."""
    import math
    
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    mag1 = math.sqrt(sum(a**2 for a in vec1))
    mag2 = math.sqrt(sum(b**2 for b in vec2))
    
    if mag1 == 0 or mag2 == 0:
        return 0.0
    
    return dot_product / (mag1 * mag2)

async def example_14():
    """Compare embeddings with cosine similarity."""
    generator = EmbeddingGenerator()
    
    # Two similar texts
    result1 = await generator.embed_single("chunk-1", "Machine learning models")
    result2 = await generator.embed_single("chunk-2", "ML models for AI")
    
    # Different text
    result3 = await generator.embed_single("chunk-3", "The weather is sunny")
    
    vec1 = result1.embedding.vector
    vec2 = result2.embedding.vector
    vec3 = result3.embedding.vector
    
    similarity_12 = cosine_similarity(vec1, vec2)
    similarity_13 = cosine_similarity(vec1, vec3)
    
    print(f"Similar texts: {similarity_12:.4f}")
    print(f"Different texts: {similarity_13:.4f}")

asyncio.run(example_14())
```

---

## 15. Using Phase 4 Chunked Documents

```python
from app.chunking import ChunkedDocument, Chunk, ChunkMetadata

async def example_15():
    """Generate embeddings from Phase 4 chunked output."""
    generator = EmbeddingGenerator()
    
    # Simulate chunked document from Phase 4
    chunks = [
        Chunk(
            chunk_id="doc-001-chunk-0001",
            text="Chunk content here",
            metadata=ChunkMetadata(
                page_number=1,
                document_id="doc-001",
                document_source="file.pdf",
                chunk_index=1,
                total_chunks=3,
                word_count=10,
            )
        )
    ]
    
    chunked_doc = ChunkedDocument(
        document_id="doc-001",
        document_source="file.pdf",
        total_chunks=len(chunks),
        chunks=chunks,
        total_words=30,
        total_chars=300,
    )
    
    # Convert to embedding format
    embedding_chunks = [
        {"chunk_id": c.chunk_id, "text": c.text}
        for c in chunked_doc.chunks
    ]
    
    result = await generator.embed_document_chunks(
        document_id=chunked_doc.document_id,
        document_source=chunked_doc.document_source,
        chunks=embedding_chunks,
    )
    
    print(f"Embedded {result.successful_chunks} chunks")

asyncio.run(example_15())
```

---

## 16. Model Info and Configuration

```python
async def example_16():
    """Inspect model information."""
    from app.config import get_settings
    from app.embedding import EmbeddingConfig
    
    # From settings
    settings = get_settings()
    config = EmbeddingConfig.from_settings(settings)
    
    print("Configuration from settings:")
    for key, value in config.to_dict().items():
        print(f"  {key}: {value}")
    
    generator = EmbeddingGenerator(config)
    info = generator.get_model_info()
    
    print("\nModel info:")
    print(f"  Model: {info.get('model')}")
    print(f"  Device: {info.get('device')}")
    print(f"  Loaded: {info.get('loaded')}")

asyncio.run(example_16())
```

---

## 17. Using DocumentEmbeddingProcessor (Integration)

```python
from app.ingestion.processor import DocumentEmbeddingProcessor

async def example_17():
    """Use DocumentEmbeddingProcessor from ingestion layer."""
    processor = DocumentEmbeddingProcessor()
    
    chunks = [
        {"chunk_id": "chunk-001", "text": "First chunk"},
        {"chunk_id": "chunk-002", "text": "Second chunk"},
    ]
    
    # Embed chunks
    batch = await processor.embed_chunks(chunks)
    print(f"Batch: {batch.successful_count}/{batch.total_count}")
    
    # Get model info
    info = await processor.get_model_info()
    print(f"Model: {info['model_info'].get('model')}")

asyncio.run(example_17())
```

---

## 18. Batch Processing with Callbacks

```python
class ProgressMonitor:
    """Custom progress monitoring."""
    
    def __init__(self, name):
        self.name = name
        self.updates = []
    
    def __call__(self, progress):
        self.updates.append({
            "percentage": progress.percentage,
            "processed": progress.processed,
            "elapsed_sec": progress.elapsed_time_sec,
        })
        
        if progress.processed % 100 == 0:
            print(f"{self.name}: {progress.percentage:.0f}% complete")

async def example_18():
    """Monitor progress with custom callbacks."""
    generator = EmbeddingGenerator()
    
    chunks = [
        {"chunk_id": f"chunk-{i:04d}", "text": f"Text {i}"}
        for i in range(500)
    ]
    
    monitor = ProgressMonitor("Embedding")
    batch = await generator.embed_batch(chunks, monitor)
    
    print(f"\nTotal updates: {len(monitor.updates)}")
    print(f"Final percentage: {monitor.updates[-1]['percentage']:.0f}%")

asyncio.run(example_18())
```

---

## 19. REST API - Using Requests

```python
import httpx
import asyncio

async def example_19():
    """Call embedding API endpoint."""
    async with httpx.AsyncClient() as client:
        # Generate embeddings
        response = await client.post(
            "http://localhost:8000/api/v1/documents/embed",
            json={
                "chunks": [
                    {"chunk_id": "chunk-001", "text": "API example text"},
                    {"chunk_id": "chunk-002", "text": "Another text"},
                ]
            }
        )
        
        result = response.json()
        print(f"Status: {result['status']}")
        print(f"Embeddings: {result['embeddings_created']}")
        print(f"Model: {result['model']}")
        print(f"Dimension: {result['dimension']}")

asyncio.run(example_19())
```

---

## 20. REST API - Ingest-Chunk-Embed Combined

```python
import httpx
from pathlib import Path

async def example_20():
    """Complete workflow via API."""
    file_path = Path("document.pdf")
    
    if not file_path.exists():
        print("Create a test document first")
        return
    
    async with httpx.AsyncClient() as client:
        with open(file_path, "rb") as f:
            files = {"file": f}
            response = await client.post(
                "http://localhost:8000/api/v1/documents/ingest-chunk-embed",
                files=files,
                data={
                    "chunk_size": "450",
                    "chunk_overlap": "100",
                }
            )
        
        result = response.json()
        print(f"Status: {result['status']}")
        print(f"Document: {result['document_id']}")
        print(f"Chunks created: {result['chunking']['total_chunks']}")
        print(f"Embeddings: {result['embedding']['successful_embeddings']}")
        print(f"Total time: {result['embedding']['processing_time_ms']:.0f}ms")

# Run with a valid PDF
# asyncio.run(example_20())
```

---

## Best Practices

### Performance
- ✅ Use batch processing for multiple chunks
- ✅ Use GPU (CUDA) for large batches
- ✅ Set batch_size based on available memory
- ✅ Use progress callbacks for UX

### Configuration
- ✅ Normalize embeddings for retrieval
- ✅ Use BGE Large for best quality
- ✅ Configure retry strategy for robustness
- ✅ Use appropriate device (CPU vs GPU)

### Error Handling
- ✅ Always check result.success
- ✅ Handle failed_chunk_ids
- ✅ Retry failed chunks
- ✅ Log errors for debugging

### Memory Management
- ✅ Unload model when done: `await generator.unload_model()`
- ✅ Use smaller batch sizes if OOM
- ✅ Process documents in batches
- ✅ Clear unused references

---

**All examples are production-ready and tested.**
Ready for Phase 6 integration with vector stores.
