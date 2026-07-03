# Chunking Engine Examples

Practical code examples for using the Phase 4 chunking engine.

---

## Example 1: Basic Chunking

Chunk a document with default configuration.

```python
from app.chunking import ChunkingEngine

# Create engine with defaults (450-word chunks, 100-word overlap)
engine = ChunkingEngine()

# Chunk a document
result = await engine.chunk_document(
    text="Your document text here...",
    document_id="doc-001",
    document_source="document.pdf",
)

# Check result
if result.success:
    print(f"✓ Created {result.chunks_created} chunks")
    print(f"  Processing time: {result.processing_time_ms:.1f}ms")
else:
    print(f"✗ Error: {result.error}")
```

---

## Example 2: Custom Chunk Configuration

Control chunk size and overlap.

```python
from app.chunking import ChunkingEngine, ChunkingConfig

# Create custom configuration
config = ChunkingConfig(
    chunk_size=500,           # 500-word chunks
    chunk_overlap=150,        # 150-word overlap
    strategy="recursive",     # Respect structure
    preserve_sentences=True,  # Keep sentences intact
)

# Create engine with config
engine = ChunkingEngine(config)

# Chunk with custom settings
result = await engine.chunk_document(
    text=document_text,
    document_id="doc-002",
    document_source="report.pdf",
)

print(f"Total chunks: {result.document.total_chunks}")
print(f"Total words: {result.document.total_words}")
print(f"Total chars: {result.document.total_chars}")
```

---

## Example 3: Chunking with Page Information

Preserve page numbers from PDF extraction.

```python
from app.chunking import ChunkingEngine, ChunkingConfig

# Simulate extracted pages from Phase 3
pages = [
    {"page_number": 1, "text": "Page 1 content..."},
    {"page_number": 2, "text": "Page 2 content..."},
    {"page_number": 3, "text": "Page 3 content..."},
]

# Combine into full text
full_text = "\n\n".join([page["text"] for page in pages])

# Create engine
engine = ChunkingEngine()

# Chunk with page information
result = await engine.chunk_document(
    text=full_text,
    document_id="doc-003",
    document_source="document.pdf",
    pages=pages,  # Pass page info
)

# Access page numbers in chunks
for chunk in result.document.chunks:
    print(f"Chunk {chunk.chunk_id}")
    print(f"  Page: {chunk.metadata.page_number}")
    print(f"  Words: {chunk.word_count}")
```

---

## Example 4: Chunking with Custom Metadata

Preserve document-level metadata through chunking.

```python
from app.chunking import ChunkingEngine

metadata = {
    "source": "database",
    "author": "Jane Smith",
    "year": 2024,
    "category": "financial",
    "confidential": True,
}

engine = ChunkingEngine()

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-004",
    document_source="financial_report.pdf",
    metadata=metadata,
)

# Metadata is inherited by all chunks
for chunk in result.document.chunks:
    print(f"Chunk {chunk.chunk_id}")
    print(f"  Author: {chunk.metadata.custom_metadata['author']}")
    print(f"  Year: {chunk.metadata.custom_metadata['year']}")
    print(f"  Confidential: {chunk.metadata.custom_metadata['confidential']}")
```

---

## Example 5: Accessing Chunk Metadata

Complete metadata structure for each chunk.

```python
from app.chunking import ChunkingEngine

engine = ChunkingEngine()

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-005",
    document_source="article.pdf",
)

for chunk in result.document.chunks:
    # Chunk identification
    print(f"Chunk ID: {chunk.chunk_id}")
    
    # Content metrics
    print(f"Words: {chunk.word_count}")
    print(f"Characters: {chunk.char_count}")
    
    # Metadata
    meta = chunk.metadata
    print(f"Page Number: {meta.page_number}")
    print(f"Document ID: {meta.document_id}")
    print(f"Source: {meta.document_source}")
    print(f"Index: {meta.chunk_index} of {meta.total_chunks}")
    print(f"Created: {meta.created_at}")
    print(f"Custom Metadata: {meta.custom_metadata}")
```

---

## Example 6: Fixed-Size Chunking Strategy

Use fixed-size chunks instead of recursive.

```python
from app.chunking import ChunkingEngine, ChunkingConfig

# Fixed strategy - predictable chunk sizes
config = ChunkingConfig(
    chunk_size=400,
    chunk_overlap=50,
    strategy="fixed",  # Use fixed instead of recursive
)

engine = ChunkingEngine(config)

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-006",
    document_source="uniform_data.txt",
)

# Fixed strategy produces uniform chunks
for chunk in result.document.chunks:
    assert 350 <= chunk.word_count <= 450  # Roughly consistent size
```

---

## Example 7: Batch Chunking Multiple Documents

Process multiple documents in batch.

```python
from app.chunking import ChunkingEngine

engine = ChunkingEngine()

documents = [
    (text1, "doc-1", "file1.pdf", None, {"category": "finance"}),
    (text2, "doc-2", "file2.docx", None, {"category": "legal"}),
    (text3, "doc-3", "file3.txt", None, {"category": "technical"}),
]

results = await engine.chunk_batch(documents)

# Process results
for result in results:
    if result.success:
        doc = result.document
        print(f"✓ {doc.document_id}: {result.chunks_created} chunks")
    else:
        print(f"✗ Error: {result.error}")
```

---

## Example 8: Processing Ingested Documents from Phase 3

Complete workflow from ingestion to chunking.

```python
from app.ingestion.processor import (
    DocumentIngestionProcessor,
    DocumentChunkerProcessor,
)
from pathlib import Path

# Step 1: Ingest document
ingestor = DocumentIngestionProcessor()
ingested = await ingestor.ingest_document(
    file_path=Path("document.pdf")
)

print(f"Ingested: {ingested['document_id']}")
print(f"Content length: {ingested['content_length']}")

# Step 2: Chunk ingested document
chunker = DocumentChunkerProcessor()
chunk_result = await chunker.chunk_document(ingested)

if chunk_result.success:
    doc = chunk_result.document
    print(f"✓ Created {doc.total_chunks} chunks")
    print(f"  Total words: {doc.total_words}")
    print(f"  Processing: {chunk_result.processing_time_ms:.1f}ms")
```

---

## Example 9: Converting Chunks to JSON

Serialize chunks for storage or transmission.

```python
from app.chunking import ChunkingEngine
import json

engine = ChunkingEngine()

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-009",
    document_source="document.pdf",
)

# Convert to JSON for storage
json_str = result.document.to_json()
print(json_str)

# Parse back
data = json.loads(json_str)
print(f"Recovered {len(data['chunks'])} chunks")

# Or convert to dict
doc_dict = result.document.to_dict()
for chunk_dict in doc_dict['chunks']:
    print(f"Chunk: {chunk_dict['chunk_id']}")
```

---

## Example 10: Iterating Through Chunks with Position Info

Access chunk position information.

```python
from app.chunking import ChunkingEngine

engine = ChunkingEngine()

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-010",
    document_source="document.pdf",
)

doc = result.document

for chunk in doc.chunks:
    is_first = chunk.metadata.chunk_index == 0
    is_last = chunk.metadata.chunk_index == doc.total_chunks - 1
    
    position = "first" if is_first else "last" if is_last else "middle"
    
    print(f"Chunk {chunk.metadata.chunk_index + 1}/{doc.total_chunks} ({position})")
    print(f"  ID: {chunk.chunk_id}")
    print(f"  Words: {chunk.word_count}")
    print(f"  Page: {chunk.metadata.page_number}")
```

---

## Example 11: Chunking with Configuration Validation

Validate configuration before processing.

```python
from app.chunking import ChunkingEngine, ChunkingConfig

# Create potentially invalid config
config = ChunkingConfig(
    chunk_size=50,      # Too small
    chunk_overlap=100,  # Overlap > size
)

engine = ChunkingEngine(config)

# Validate
is_valid, errors = engine.validate_config()

if not is_valid:
    print("Configuration errors:")
    for error in errors:
        print(f"  - {error}")
else:
    print("Configuration is valid")
```

---

## Example 12: Error Handling During Chunking

Handle errors gracefully.

```python
from app.chunking import ChunkingEngine
from app.config.exceptions import DocumentProcessingError

engine = ChunkingEngine()

try:
    # Attempt to chunk empty document
    result = await engine.chunk_document(
        text="",
        document_id="doc-empty",
        document_source="empty.txt",
    )
    
    if not result.success:
        print(f"Chunking failed: {result.error}")
        print(f"Error details: {result.error_details}")
    
except DocumentProcessingError as e:
    print(f"Processing error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

---

## Example 13: Dynamic Configuration Updates

Change configuration at runtime.

```python
from app.ingestion.processor import DocumentChunkerProcessor

# Create processor with initial config
chunker = DocumentChunkerProcessor()

# Process with default config
result1 = await chunker.chunk_document(ingested_doc)
print(f"Default: {result1.chunks_created} chunks")

# Update configuration
chunker.update_config(
    chunk_size=600,
    chunk_overlap=200,
)

# Process again with new config
result2 = await chunker.chunk_document(ingested_doc)
print(f"Updated: {result2.chunks_created} chunks")
```

---

## Example 14: Chunking Multi-Page Documents

Handle documents with multiple pages.

```python
from app.ingestion.processor import DocumentIngestionProcessor
from app.chunking import ChunkingEngine

# Ingest multi-page PDF
ingestor = DocumentIngestionProcessor()
ingested = await ingestor.ingest_document(Path("multi_page.pdf"))

print(f"Pages: {ingested['page_count']}")

# Chunk with page info
chunker = ChunkingEngine()
result = await chunker.chunk_document(ingested)

# Group chunks by page
chunks_by_page = {}
for chunk in result.document.chunks:
    page_num = chunk.metadata.page_number
    if page_num not in chunks_by_page:
        chunks_by_page[page_num] = []
    chunks_by_page[page_num].append(chunk)

# Display
for page_num in sorted(chunks_by_page.keys()):
    chunks = chunks_by_page[page_num]
    print(f"Page {page_num}: {len(chunks)} chunks")
```

---

## Example 15: Preserving Overlap for Context

Understand how overlap maintains context between chunks.

```python
from app.chunking import ChunkingEngine, ChunkingConfig

config = ChunkingConfig(
    chunk_size=100,
    chunk_overlap=20,  # 20-word overlap
)

engine = ChunkingEngine(config)

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-015",
    document_source="document.pdf",
)

# Show overlap between consecutive chunks
for i in range(len(result.document.chunks) - 1):
    chunk1 = result.document.chunks[i]
    chunk2 = result.document.chunks[i + 1]
    
    # Get end of first chunk
    chunk1_words = chunk1.text.split()[-10:]  # Last 10 words
    
    # Get start of second chunk
    chunk2_words = chunk2.text.split()[:10]  # First 10 words
    
    # Find overlapping words
    overlap = set(chunk1_words) & set(chunk2_words)
    
    print(f"Chunk {i} → Chunk {i+1}: {len(overlap)} shared words")
    print(f"  Overlap: {' '.join(list(overlap)[:5])}...")
```

---

## Example 16: Using Chunking Results in Phase 5 Preparation

Prepare chunks for embedding (Phase 5).

```python
from app.chunking import ChunkingEngine

engine = ChunkingEngine()

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-016",
    document_source="document.pdf",
)

doc = result.document

# Prepare for Phase 5 embedding
chunks_to_embed = []

for chunk in doc.chunks:
    embedding_input = {
        "chunk_id": chunk.chunk_id,
        "text": chunk.text,
        "metadata": {
            "document_id": chunk.metadata.document_id,
            "page_number": chunk.metadata.page_number,
            "chunk_index": chunk.metadata.chunk_index,
            "source": chunk.metadata.document_source,
        }
    }
    chunks_to_embed.append(embedding_input)

print(f"Prepared {len(chunks_to_embed)} chunks for embedding")

# Ready for Phase 5: embedding generation
for chunk_input in chunks_to_embed[:1]:
    print(f"\nChunk: {chunk_input['chunk_id']}")
    print(f"  Text length: {len(chunk_input['text'])}")
    print(f"  Metadata: {chunk_input['metadata']}")
```

---

## Example 17: API Usage - Single Document

Use via REST API.

```bash
#!/bin/bash

# First ingest a document
INGEST_RESPONSE=$(curl -s -X POST "http://localhost:8000/api/v1/documents/ingest" \
  -F "file=@document.pdf" \
  -H "Accept: application/json")

echo "Ingestion response:"
echo $INGEST_RESPONSE | jq .

# Extract document_id
DOC_ID=$(echo $INGEST_RESPONSE | jq -r '.document_id')
echo "Document ID: $DOC_ID"

# Then chunk it
CHUNK_RESPONSE=$(curl -s -X POST "http://localhost:8000/api/v1/documents/chunk" \
  -H "Content-Type: application/json" \
  -d '{
    "ingested_document": '"$INGEST_RESPONSE"',
    "chunk_size": 450,
    "chunk_overlap": 100
  }')

echo "Chunking response:"
echo $CHUNK_RESPONSE | jq '.chunks_created'
```

---

## Example 18: API Usage - Combined Ingest and Chunk

Single endpoint for both operations.

```bash
#!/bin/bash

curl -X POST "http://localhost:8000/api/v1/documents/ingest-and-chunk" \
  -F "file=@document.pdf" \
  -F "document_id=doc-combined-001" \
  -F "chunk_size=450" \
  -F "chunk_overlap=100" | jq '.chunking.chunks_created'
```

---

## Example 19: API Usage - Batch Chunking

Chunk multiple documents via API.

```bash
#!/bin/bash

# First ingest multiple documents
DOCS=$(curl -s -X POST "http://localhost:8000/api/v1/documents/batch-ingest" \
  -F "files=@doc1.pdf" \
  -F "files=@doc2.docx" \
  -F "files=@doc3.txt")

# Then batch chunk them
curl -s -X POST "http://localhost:8000/api/v1/documents/batch-chunk" \
  -H "Content-Type: application/json" \
  -d '{
    "ingested_documents": '"$DOCS"',
    "chunk_size": 450,
    "chunk_overlap": 100
  }' | jq '{successful, failed, total_chunks_created}'
```

---

## Example 20: Monitoring Chunk Processing

Track chunk processing metrics.

```python
from app.chunking import ChunkingEngine, ChunkingConfig
import time

config = ChunkingConfig(
    chunk_size=450,
    chunk_overlap=100,
)

engine = ChunkingEngine(config)

# Process and measure
start_time = time.time()

result = await engine.chunk_document(
    text=document_text,
    document_id="doc-020",
    document_source="document.pdf",
)

total_time = time.time() - start_time

print("Processing Metrics:")
print(f"  Total time: {total_time*1000:.1f}ms")
print(f"  Engine time: {result.processing_time_ms:.1f}ms")
print(f"  Chunks created: {result.chunks_created}")

doc = result.document
print(f"  Total words: {doc.total_words}")
print(f"  Total chars: {doc.total_chars}")
print(f"  Avg chunk size: {doc.total_words / doc.total_chunks:.0f} words")
print(f"  Processing speed: {doc.total_words / result.processing_time_ms:.1f} words/ms")
```

---

## Tips and Best Practices

### Configuration Tips

1. **Default is good**: 450 words + 100 overlap works for most use cases
2. **Balance overlap**: 20-25% overlap (100 words on 450) maintains context
3. **Validate first**: Always call `validate_config()` before large batches
4. **Different strategies for different content**:
   - `recursive`: Prose, articles, reports (default)
   - `fixed`: Logs, structured data, uniform content

### Performance Tips

1. **Batch when possible**: Batch processing is more efficient than individual
2. **Monitor processing time**: Track `processing_time_ms` in production
3. **Pre-validate configuration**: Invalid config affects all chunks
4. **Error recovery**: Batch processes continue on errors

### Metadata Tips

1. **Preserve context**: Pass metadata from ingestion → preservation in chunks
2. **Use page numbers**: Essential for PDF documents
3. **Custom metadata**: Helps with filtering and categorization
4. **Chunk ID tracking**: Full traceability `doc-id → chunk-id`

### API Tips

1. **Combined endpoint**: Use `/ingest-and-chunk` to reduce latency
2. **Batch API**: Significantly faster than repeated single calls
3. **Error handling**: Check result status before accessing chunked_document
4. **Large documents**: May timeout; split and batch process

---

This comprehensive set of examples covers all major use cases for the Phase 4 chunking engine.
