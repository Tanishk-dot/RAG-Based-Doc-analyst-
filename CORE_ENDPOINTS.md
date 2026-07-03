# FastAPI Core Endpoints Documentation

Complete API documentation for the 5 core FastAPI endpoints.

## Quick Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/v1/upload` | Upload and process documents |
| POST | `/api/v1/query` | Query stored documents |
| GET | `/api/v1/documents` | List all documents |
| DELETE | `/api/v1/documents/{id}` | Delete a document |
| GET | `/api/v1/metrics` | Get system metrics |

---

## Endpoint Details

### 1. POST /api/v1/upload

Upload and process a document for storage and indexing.

**Purpose**: Upload PDF, DOCX, or TXT files; automatically chunk and embed them.

**Request**:
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@document.pdf" \
  -F "collection_name=my_collection"
```

**Parameters**:
- `file` (File, required): Document file to upload
- `collection_name` (str, optional): Collection name (default: "documents")

**Supported File Types**:
- `.pdf` - PDF documents
- `.docx` - Word documents
- `.doc` - Legacy Word documents
- `.txt` - Plain text files

**Response** (200 OK):
```json
{
  "success": true,
  "document_id": "doc_a1b2c3d4e5f6",
  "file_name": "document.pdf",
  "chunks_created": 42,
  "total_tokens": 8500,
  "processing_time_ms": 3250.5,
  "chunks": [
    {
      "chunk_id": "chunk_001",
      "text": "This is the beginning of the document...",
      "page_number": 1,
      "section": "Introduction"
    },
    {
      "chunk_id": "chunk_002",
      "text": "The next section continues...",
      "page_number": 2,
      "section": "Chapter 1"
    }
  ],
  "message": "Successfully uploaded and processed document.pdf"
}
```

**Response Fields**:
- `success` (bool): Whether upload was successful
- `document_id` (str): Unique document identifier
- `file_name` (str): Original file name
- `chunks_created` (int): Number of chunks created
- `total_tokens` (int): Total tokens in document
- `processing_time_ms` (float): Processing time in milliseconds
- `chunks` (list): First 5 chunks with metadata
- `message` (str): Status message
- `error` (str, optional): Error message if failed

**Error Response** (400/500):
```json
{
  "success": false,
  "document_id": "",
  "file_name": "invalid.exe",
  "chunks_created": 0,
  "total_tokens": 0,
  "processing_time_ms": 50,
  "error": "File type .exe not supported. Use: .pdf, .docx, .doc, .txt"
}
```

**Examples**:

Basic upload to default collection:
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@research.pdf"
```

Upload to specific collection:
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@manual.docx" \
  -F "collection_name=technical_docs"
```

Python example:
```python
import requests

files = {"file": open("document.pdf", "rb")}
params = {"collection_name": "documents"}

response = requests.post(
    "http://localhost:8000/api/v1/upload",
    files=files,
    params=params
)

result = response.json()
print(f"Document ID: {result['document_id']}")
print(f"Chunks created: {result['chunks_created']}")
```

---

### 2. POST /api/v1/query

Query stored documents using semantic search.

**Purpose**: Search for relevant information across indexed documents.

**Request**:
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "top_k": 5,
    "similarity_threshold": 0.5,
    "use_reranking": false,
    "collection_name": "documents"
  }'
```

**Request Body** (application/json):
```json
{
  "query": "Your search query",
  "top_k": 5,
  "similarity_threshold": 0.5,
  "use_reranking": false,
  "collection_name": "documents"
}
```

**Request Fields**:
- `query` (str, required): Search query text
- `top_k` (int, default: 5): Number of results to return (1-100)
- `similarity_threshold` (float, default: 0.5): Minimum relevance score (0-1)
- `use_reranking` (bool, default: false): Enable result reranking
- `collection_name` (str, optional): Specific collection to search

**Response** (200 OK):
```json
{
  "success": true,
  "query": "What is machine learning?",
  "results": [
    {
      "chunk_id": "chunk_001",
      "text": "Machine learning is a subset of artificial intelligence...",
      "score": 0.92,
      "source": "ai_fundamentals.pdf",
      "page_number": 3,
      "metadata": {
        "section": "Introduction to ML",
        "date": "2024-01-15"
      }
    },
    {
      "chunk_id": "chunk_042",
      "text": "Common machine learning algorithms include...",
      "score": 0.87,
      "source": "ml_algorithms.pdf",
      "page_number": 1,
      "metadata": {
        "section": "Chapter 2"
      }
    }
  ],
  "total_results": 2,
  "retrieval_time_ms": 125.5
}
```

**Response Fields**:
- `success` (bool): Whether query was successful
- `query` (str): Original query text
- `results` (list): Retrieved chunks ranked by relevance
  - `chunk_id` (str): Chunk identifier
  - `text` (str): Chunk content
  - `score` (float): Relevance score (0-1)
  - `source` (str): Source document name
  - `page_number` (int, optional): Page number
  - `metadata` (dict, optional): Additional metadata
- `total_results` (int): Number of results returned
- `retrieval_time_ms` (float): Query time in milliseconds
- `error` (str, optional): Error message if failed

**Error Response** (400/500):
```json
{
  "success": false,
  "query": "",
  "results": [],
  "total_results": 0,
  "retrieval_time_ms": 0,
  "error": "Query cannot be empty"
}
```

**Examples**:

Basic query:
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "How does it work?"}'
```

Query with filters:
```bash
curl -X POST "http://localhost:8000/api/v1/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "payment processing",
    "top_k": 10,
    "similarity_threshold": 0.7,
    "collection_name": "finance_docs"
  }'
```

Python example:
```python
import requests

query_data = {
    "query": "What are best practices?",
    "top_k": 5,
    "similarity_threshold": 0.6
}

response = requests.post(
    "http://localhost:8000/api/v1/query",
    json=query_data
)

results = response.json()
for item in results["results"]:
    print(f"Score: {item['score']:.2%} - {item['source']}")
    print(f"Text: {item['text'][:100]}...\n")
```

---

### 3. GET /api/v1/documents

List all stored documents with pagination.

**Purpose**: Retrieve list of documents in the system.

**Request**:
```bash
curl "http://localhost:8000/api/v1/documents?page=1&page_size=10&collection_name=documents"
```

**Query Parameters**:
- `page` (int, default: 1): Page number for pagination (≥1)
- `page_size` (int, default: 10): Items per page (1-100)
- `collection_name` (str, optional): Filter by specific collection
- `status` (str, optional): Filter by status (active, archived, processing)

**Response** (200 OK):
```json
{
  "success": true,
  "documents": [
    {
      "document_id": "doc_a1b2c3d4e5f6",
      "file_name": "research_paper.pdf",
      "file_size": 2500000,
      "file_type": "pdf",
      "chunks_count": 42,
      "uploaded_at": "2024-01-15T10:30:00",
      "collection_name": "documents",
      "metadata": {
        "author": "John Doe",
        "subject": "Machine Learning"
      },
      "status": "active"
    },
    {
      "document_id": "doc_g7h8i9j0k1l2",
      "file_name": "manual.docx",
      "file_size": 1200000,
      "file_type": "docx",
      "chunks_count": 28,
      "uploaded_at": "2024-01-14T14:20:00",
      "collection_name": "documents",
      "metadata": null,
      "status": "active"
    }
  ],
  "total_count": 25,
  "filtered_count": 2,
  "page": 1,
  "page_size": 10
}
```

**Response Fields**:
- `success` (bool): Whether operation was successful
- `documents` (list): Array of document objects
  - `document_id` (str): Unique identifier
  - `file_name` (str): Original file name
  - `file_size` (int): File size in bytes
  - `file_type` (str): File type (pdf, docx, txt)
  - `chunks_count` (int): Number of chunks
  - `uploaded_at` (datetime): Upload timestamp
  - `collection_name` (str): Collection name
  - `metadata` (dict, optional): Document metadata
  - `status` (str): Document status
- `total_count` (int): Total documents in system
- `filtered_count` (int): Documents in response
- `page` (int): Current page number
- `page_size` (int): Items per page
- `error` (str, optional): Error message if failed

**Examples**:

Get first page:
```bash
curl "http://localhost:8000/api/v1/documents"
```

Get specific page with custom size:
```bash
curl "http://localhost:8000/api/v1/documents?page=2&page_size=20"
```

Filter by collection:
```bash
curl "http://localhost:8000/api/v1/documents?collection_name=tech_docs&status=active"
```

Python example:
```python
import requests

response = requests.get(
    "http://localhost:8000/api/v1/documents",
    params={"page": 1, "page_size": 20}
)

data = response.json()
print(f"Total documents: {data['total_count']}")
for doc in data['documents']:
    print(f"- {doc['file_name']} ({doc['chunks_count']} chunks)")
```

---

### 4. DELETE /api/v1/documents/{document_id}

Delete a document and all its chunks.

**Purpose**: Remove documents from the system.

**Request**:
```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/doc_a1b2c3d4e5f6?collection_name=documents"
```

**Path Parameters**:
- `document_id` (str, required): Document ID to delete

**Query Parameters**:
- `collection_name` (str, optional): Collection name (default: "documents")

**Response** (200 OK):
```json
{
  "success": true,
  "document_id": "doc_a1b2c3d4e5f6",
  "file_name": "research_paper.pdf",
  "chunks_deleted": 42,
  "deletion_time_ms": 250.3,
  "message": "Successfully deleted document doc_a1b2c3d4e5f6"
}
```

**Response Fields**:
- `success` (bool): Whether deletion was successful
- `document_id` (str): Deleted document ID
- `file_name` (str): Deleted file name
- `chunks_deleted` (int): Number of chunks deleted
- `deletion_time_ms` (float): Deletion time in milliseconds
- `message` (str): Status message
- `error` (str, optional): Error message if failed

**Error Response** (400/500):
```json
{
  "success": false,
  "document_id": "",
  "file_name": "",
  "chunks_deleted": 0,
  "deletion_time_ms": 0,
  "message": "Deletion failed",
  "error": "Document ID cannot be empty"
}
```

**Examples**:

Delete from default collection:
```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/doc_a1b2c3d4e5f6"
```

Delete from specific collection:
```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/doc_xyz?collection_name=tech_docs"
```

Python example:
```python
import requests

response = requests.delete(
    "http://localhost:8000/api/v1/documents/doc_a1b2c3d4e5f6"
)

result = response.json()
if result['success']:
    print(f"Deleted: {result['file_name']}")
    print(f"Chunks removed: {result['chunks_deleted']}")
else:
    print(f"Error: {result['error']}")
```

---

### 5. GET /api/v1/metrics

Get system and performance metrics.

**Purpose**: Monitor system health and performance.

**Request**:
```bash
curl "http://localhost:8000/api/v1/metrics"
```

**Query Parameters**: None

**Response** (200 OK):
```json
{
  "success": true,
  "timestamp": "2024-01-15T10:30:00",
  "total_documents": 25,
  "total_chunks": 1250,
  "total_tokens": 250000,
  "collections": [
    {
      "collection_name": "documents",
      "document_count": 15,
      "chunk_count": 750,
      "total_tokens": 150000,
      "avg_chunk_size": 200,
      "disk_size_mb": 125.5,
      "last_updated": "2024-01-15T10:30:00"
    },
    {
      "collection_name": "tech_docs",
      "document_count": 10,
      "chunk_count": 500,
      "total_tokens": 100000,
      "avg_chunk_size": 200,
      "disk_size_mb": 85.2,
      "last_updated": "2024-01-15T10:25:00"
    }
  ],
  "avg_query_time_ms": 45.0,
  "avg_upload_time_ms": 2500.0,
  "total_queries": 0,
  "total_uploads": 25,
  "disk_usage_mb": 210.7,
  "embeddings_cached": 1250,
  "avg_retrieval_score": 0.82,
  "total_evaluations": 150
}
```

**Response Fields**:
- `success` (bool): Whether operation was successful
- `timestamp` (datetime): Metrics timestamp
- **System Metrics**:
  - `total_documents` (int): Documents in system
  - `total_chunks` (int): Total chunks indexed
  - `total_tokens` (int): Tokens in all documents
- **Collections**:
  - `collection_name` (str): Collection name
  - `document_count` (int): Documents in collection
  - `chunk_count` (int): Chunks in collection
  - `total_tokens` (int): Tokens in collection
  - `avg_chunk_size` (float): Average chunk size
  - `disk_size_mb` (float): Disk usage
  - `last_updated` (datetime): Last update time
- **Performance Metrics**:
  - `avg_query_time_ms` (float): Average query time
  - `avg_upload_time_ms` (float): Average upload time
  - `total_queries` (int): Total queries processed
  - `total_uploads` (int): Total uploads
- **Storage Metrics**:
  - `disk_usage_mb` (float): Total disk usage
  - `embeddings_cached` (int): Cached embeddings
- **Quality Metrics**:
  - `avg_retrieval_score` (float): Average relevance score
  - `total_evaluations` (int): Total evaluations run
- `error` (str, optional): Error message if failed

**Examples**:

Get metrics:
```bash
curl "http://localhost:8000/api/v1/metrics"
```

Python example:
```python
import requests
from datetime import datetime

response = requests.get("http://localhost:8000/api/v1/metrics")
metrics = response.json()

print(f"Timestamp: {metrics['timestamp']}")
print(f"Documents: {metrics['total_documents']}")
print(f"Chunks: {metrics['total_chunks']}")
print(f"Disk Usage: {metrics['disk_usage_mb']:.1f} MB")
print(f"Avg Query Time: {metrics['avg_query_time_ms']:.1f} ms")
print(f"Collections: {len(metrics['collections'])}")

for col in metrics['collections']:
    print(f"  - {col['collection_name']}: {col['document_count']} docs")
```

---

## Integration Guide

### With Existing Endpoints

The core endpoints integrate seamlessly with existing RAG endpoints:

```
/upload       → /ingestion/ingest (processes documents)
              → /retrieval/* (stores in collections)

/query        → /retrieval/semantic or /retrieval/hybrid
              → /reranking/* (optional)

/documents    → Reads from ChromaDB collections

/documents/{id} → Deletes from ChromaDB

/metrics      → Aggregates from evaluator + storage
```

### Authentication (Optional)

To add authentication, add header to requests:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://localhost:8000/api/v1/documents"
```

### Rate Limiting

Recommended limits:
- `/upload`: 100 requests/hour (file size bound)
- `/query`: 1000 requests/hour
- `/documents`: 500 requests/hour
- `/metrics`: 100 requests/hour (cached 1 minute)

---

## Error Handling

All endpoints return consistent error format:

```json
{
  "success": false,
  "error": "Error description",
  "details": {}
}
```

**Common Error Codes**:
- 400: Invalid request (missing params, wrong type)
- 404: Resource not found
- 413: Payload too large (file upload)
- 500: Internal server error

---

## Performance Tips

1. **Batching**: Group operations when possible
2. **Collections**: Organize documents into logical collections
3. **Page Size**: Use appropriate page_size for list operations
4. **Caching**: Reuse query results when possible
5. **Monitoring**: Check `/metrics` regularly

---

## Testing

### Unit Tests

```python
# tests/test_core_endpoints.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_upload():
    with open("sample.pdf", "rb") as f:
        response = client.post(
            "/api/v1/upload",
            files={"file": f}
        )
    assert response.status_code == 200
    assert response.json()["success"]

def test_query():
    response = client.post(
        "/api/v1/query",
        json={"query": "test query"}
    )
    assert response.status_code == 200

def test_documents_list():
    response = client.get("/api/v1/documents")
    assert response.status_code == 200
    assert "documents" in response.json()

def test_delete():
    response = client.delete("/api/v1/documents/doc_test")
    assert response.status_code == 200
```

### Integration Tests

```python
async def test_full_workflow():
    # 1. Upload
    upload_response = client.post("/api/v1/upload", files={"file": f})
    doc_id = upload_response.json()["document_id"]
    
    # 2. Query
    query_response = client.post(
        "/api/v1/query",
        json={"query": "test"}
    )
    assert len(query_response.json()["results"]) > 0
    
    # 3. List
    list_response = client.get("/api/v1/documents")
    assert len(list_response.json()["documents"]) > 0
    
    # 4. Delete
    delete_response = client.delete(f"/api/v1/documents/{doc_id}")
    assert delete_response.json()["success"]
```

---

## Deployment Checklist

- [ ] Models defined in `app/models/endpoints.py`
- [ ] Endpoints added to `app/api/routes.py`
- [ ] Imports updated
- [ ] Error handling tested
- [ ] Performance validated
- [ ] Documentation updated
- [ ] Tests written
- [ ] Rate limiting configured
- [ ] Monitoring setup
- [ ] Deployment ready
