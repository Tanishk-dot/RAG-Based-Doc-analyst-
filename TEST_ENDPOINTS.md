# Core Endpoints - Quick Start Testing Guide

Complete guide for testing the 5 core FastAPI endpoints.

## Setup

### Prerequisites
- FastAPI application running: `python -m uvicorn app.main:app --reload`
- Base URL: `http://localhost:8000`

### Sample Test Files

Create test files for upload testing:

**test_doc.txt**:
```
Machine Learning is a subset of artificial intelligence that enables systems 
to learn and improve from experience without being explicitly programmed.

Common machine learning approaches include:
1. Supervised Learning - Learning from labeled data
2. Unsupervised Learning - Finding patterns in unlabeled data
3. Reinforcement Learning - Learning through trial and error

Machine learning powers many modern applications including:
- Recommendation systems
- Image recognition
- Natural language processing
- Autonomous vehicles
```

## Testing Workflow

### 1. Upload a Document

**Using cURL**:
```bash
curl -X POST http://localhost:8000/api/v1/upload \
  -F "file=@test_doc.txt" \
  -F "collection_name=test_docs"
```

**Expected Response**:
```json
{
  "success": true,
  "document_id": "doc_a1b2c3d4e5f6",
  "file_name": "test_doc.txt",
  "chunks_created": 3,
  "total_tokens": 245,
  "processing_time_ms": 1500,
  "chunks": [
    {
      "chunk_id": "chunk_001",
      "text": "Machine Learning is a subset...",
      "page_number": null,
      "section": null
    }
  ],
  "message": "Successfully uploaded and processed test_doc.txt"
}
```

**Save the document_id for next steps!**

**Using Python**:
```python
import requests

files = {"file": open("test_doc.txt", "rb")}
params = {"collection_name": "test_docs"}

response = requests.post(
    "http://localhost:8000/api/v1/upload",
    files=files,
    params=params
)

result = response.json()
print(f"Document ID: {result['document_id']}")
doc_id = result['document_id']
```

### 2. Query the Document

**Using cURL**:
```bash
curl -X POST http://localhost:8000/api/v1/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is machine learning?",
    "top_k": 5,
    "similarity_threshold": 0.3
  }'
```

**Expected Response**:
```json
{
  "success": true,
  "query": "What is machine learning?",
  "results": [
    {
      "chunk_id": "chunk_001",
      "text": "Machine Learning is a subset of artificial intelligence...",
      "score": 0.92,
      "source": "test_doc.txt",
      "page_number": null,
      "metadata": null
    }
  ],
  "total_results": 1,
  "retrieval_time_ms": 45.2
}
```

**Using Python**:
```python
import requests

query_data = {
    "query": "What is machine learning?",
    "top_k": 5,
    "similarity_threshold": 0.3
}

response = requests.post(
    "http://localhost:8000/api/v1/query",
    json=query_data
)

results = response.json()
print(f"Found {results['total_results']} results")
for item in results['results']:
    print(f"Score: {item['score']:.2%}")
    print(f"Text: {item['text'][:80]}...\n")
```

### 3. List Documents

**Using cURL**:
```bash
curl http://localhost:8000/api/v1/documents?page=1&page_size=10
```

**Expected Response**:
```json
{
  "success": true,
  "documents": [
    {
      "document_id": "doc_a1b2c3d4e5f6",
      "file_name": "test_doc.txt",
      "file_size": 450,
      "file_type": "txt",
      "chunks_count": 3,
      "uploaded_at": "2024-01-15T10:30:00",
      "collection_name": "test_docs",
      "metadata": null,
      "status": "active"
    }
  ],
  "total_count": 1,
  "filtered_count": 1,
  "page": 1,
  "page_size": 10
}
```

**Using Python**:
```python
import requests

response = requests.get(
    "http://localhost:8000/api/v1/documents",
    params={"page": 1, "page_size": 10}
)

data = response.json()
print(f"Total documents: {data['total_count']}")
for doc in data['documents']:
    print(f"- {doc['file_name']} ({doc['chunks_count']} chunks)")
```

### 4. Get Metrics

**Using cURL**:
```bash
curl http://localhost:8000/api/v1/metrics
```

**Expected Response**:
```json
{
  "success": true,
  "timestamp": "2024-01-15T10:35:00",
  "total_documents": 1,
  "total_chunks": 3,
  "total_tokens": 245,
  "collections": [
    {
      "collection_name": "test_docs",
      "document_count": 1,
      "chunk_count": 3,
      "total_tokens": 245,
      "avg_chunk_size": 81.67,
      "disk_size_mb": 0.5,
      "last_updated": "2024-01-15T10:30:00"
    }
  ],
  "avg_query_time_ms": 45.0,
  "avg_upload_time_ms": 1500.0,
  "total_queries": 0,
  "total_uploads": 1,
  "disk_usage_mb": 0.5,
  "embeddings_cached": 3,
  "avg_retrieval_score": 0.92,
  "total_evaluations": 0
}
```

**Using Python**:
```python
import requests

response = requests.get("http://localhost:8000/api/v1/metrics")
metrics = response.json()

print(f"Total documents: {metrics['total_documents']}")
print(f"Total chunks: {metrics['total_chunks']}")
print(f"Disk usage: {metrics['disk_usage_mb']:.1f} MB")
print(f"Avg query time: {metrics['avg_query_time_ms']:.1f} ms")
```

### 5. Delete Document

**Using cURL** (replace doc_id with actual ID):
```bash
curl -X DELETE "http://localhost:8000/api/v1/documents/doc_a1b2c3d4e5f6"
```

**Expected Response**:
```json
{
  "success": true,
  "document_id": "doc_a1b2c3d4e5f6",
  "file_name": "test_doc.txt",
  "chunks_deleted": 3,
  "deletion_time_ms": 120.5,
  "message": "Successfully deleted document doc_a1b2c3d4e5f6"
}
```

**Using Python**:
```python
import requests

response = requests.delete(
    "http://localhost:8000/api/v1/documents/doc_a1b2c3d4e5f6"
)

result = response.json()
if result['success']:
    print(f"Deleted: {result['file_name']}")
    print(f"Chunks removed: {result['chunks_deleted']}")
```

## Complete Test Script

**test_endpoints.py**:
```python
#!/usr/bin/env python3
"""Test all core endpoints"""

import requests
import json
import time

BASE_URL = "http://localhost:8000/api/v1"

def test_upload():
    """Test document upload"""
    print("\n=== TESTING UPLOAD ===")
    
    with open("test_doc.txt", "rb") as f:
        response = requests.post(
            f"{BASE_URL}/upload",
            files={"file": f},
            params={"collection_name": "test_docs"}
        )
    
    result = response.json()
    print(json.dumps(result, indent=2))
    
    if result['success']:
        print("✓ Upload successful")
        return result['document_id']
    else:
        print("✗ Upload failed")
        return None

def test_query():
    """Test document query"""
    print("\n=== TESTING QUERY ===")
    
    query_data = {
        "query": "What is machine learning?",
        "top_k": 5,
        "similarity_threshold": 0.3
    }
    
    response = requests.post(
        f"{BASE_URL}/query",
        json=query_data
    )
    
    result = response.json()
    print(json.dumps(result, indent=2))
    
    if result['success'] and result['total_results'] > 0:
        print("✓ Query successful")
    else:
        print("✗ Query failed or no results")

def test_documents():
    """Test document listing"""
    print("\n=== TESTING DOCUMENTS LIST ===")
    
    response = requests.get(
        f"{BASE_URL}/documents",
        params={"page": 1, "page_size": 10}
    )
    
    result = response.json()
    print(json.dumps(result, indent=2))
    
    if result['success']:
        print(f"✓ List successful - {result['total_count']} documents")
    else:
        print("✗ List failed")

def test_metrics():
    """Test metrics endpoint"""
    print("\n=== TESTING METRICS ===")
    
    response = requests.get(f"{BASE_URL}/metrics")
    result = response.json()
    
    print(json.dumps(result, indent=2))
    
    if result['success']:
        print("✓ Metrics successful")
        print(f"  - Documents: {result['total_documents']}")
        print(f"  - Chunks: {result['total_chunks']}")
        print(f"  - Disk usage: {result['disk_usage_mb']:.1f} MB")
    else:
        print("✗ Metrics failed")

def test_delete(doc_id):
    """Test document deletion"""
    print("\n=== TESTING DELETE ===")
    
    response = requests.delete(
        f"{BASE_URL}/documents/{doc_id}"
    )
    
    result = response.json()
    print(json.dumps(result, indent=2))
    
    if result['success']:
        print("✓ Delete successful")
    else:
        print("✗ Delete failed")

if __name__ == "__main__":
    print("Starting endpoint tests...")
    
    # Test upload
    doc_id = test_upload()
    
    if doc_id:
        # Wait for processing
        time.sleep(1)
        
        # Test query
        test_query()
        
        # Test list
        test_documents()
        
        # Test metrics
        test_metrics()
        
        # Test delete
        test_delete(doc_id)
        
        # Verify deletion
        time.sleep(1)
        test_documents()
    
    print("\n=== TESTS COMPLETE ===")
```

Run tests:
```bash
python test_endpoints.py
```

## Common Issues

### Issue: "No file provided"
**Solution**: Ensure file path is correct and file exists

### Issue: Query returns no results
**Solution**: 
- Check document was uploaded successfully
- Lower similarity_threshold
- Verify collection_name matches upload

### Issue: "Document ID not found"
**Solution**: 
- Verify document_id from upload response
- Check it matches a document in list
- Ensure proper collection_name

### Issue: "File type not supported"
**Solution**: Use supported types: .pdf, .docx, .doc, .txt

## Performance Benchmarks

Expected performance on typical system:

| Operation | Time |
|-----------|------|
| Upload 1MB PDF | 2-5 seconds |
| Query retrieval | 50-150 ms |
| List 100 docs | 100-300 ms |
| Delete document | 100-500 ms |
| Get metrics | 200-500 ms |

## Troubleshooting

### Check endpoint availability:
```bash
curl http://localhost:8000/api/v1/metrics
```

### View API documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Check logs:
```bash
# Watch application logs during test
tail -f logs/app.log
```

### Test with Postman

1. Import Postman collection (create manually or use OpenAPI import)
2. Set base URL to `http://localhost:8000`
3. Add endpoints and test

## Next Steps

After basic testing:
1. Test with PDF/DOCX files
2. Test with multiple documents
3. Test pagination
4. Test error cases
5. Performance testing with larger files
6. Load testing with concurrent requests
