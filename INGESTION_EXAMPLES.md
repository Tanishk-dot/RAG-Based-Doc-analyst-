# Document Ingestion Pipeline - Code Examples

Practical examples for using the document ingestion pipeline.

---

## Example 1: Basic Document Ingestion

Ingest a single PDF document with automatic processing.

```python
import asyncio
from pathlib import Path
from app.ingestion.processor import DocumentIngestionProcessor

async def ingest_single_document():
    """Ingest a single document"""
    processor = DocumentIngestionProcessor()
    
    # Ingest document
    result = await processor.ingest_document(
        file_path=Path("documents/report.pdf")
    )
    
    # Access extracted information
    print(f"Document ID: {result['document_id']}")
    print(f"File: {result['file_name']}")
    print(f"Type: {result['file_type']}")
    print(f"Content length: {result['content_length']} characters")
    print(f"Page count: {result['page_count']}")
    print(f"First 100 chars: {result['content'][:100]}...")

# Run
asyncio.run(ingest_single_document())
```

**Output:**
```
Document ID: a1b2c3d4e5f67890
File: report.pdf
Type: pdf
Content length: 15234 characters
Page count: 10
First 100 chars: This is the first page of the report. It contains important...
```

---

## Example 2: File Validation Before Ingestion

Validate a file before processing to catch issues early.

```python
from pathlib import Path
from app.ingestion.validators import FileValidator
from app.ingestion.processor import DocumentIngestionProcessor

async def validate_before_ingest():
    """Validate file then ingest if valid"""
    processor = DocumentIngestionProcessor()
    file_path = Path("documents/document.pdf")
    
    # Validate file
    is_valid, error = FileValidator.validate_file(file_path)
    
    if is_valid:
        print(f"✓ File is valid: {file_path.name}")
        result = await processor.ingest_document(file_path)
        print(f"✓ Ingestion successful: {result['content_length']} chars")
    else:
        print(f"✗ Validation failed: {error}")
        return None
    
    return result

# Run
result = asyncio.run(validate_before_ingest())
```

---

## Example 3: Custom Document IDs and Metadata

Ingestion with custom identifiers and metadata preservation.

```python
import asyncio
from pathlib import Path
from datetime import datetime
from app.ingestion.processor import DocumentIngestionProcessor

async def ingest_with_metadata():
    """Ingest document with custom ID and metadata"""
    processor = DocumentIngestionProcessor()
    
    # Custom metadata
    metadata = {
        "source": "email",
        "sender": "john@example.com",
        "received_date": "2024-01-15",
        "classification": "confidential",
        "department": "finance",
    }
    
    result = await processor.ingest_document(
        file_path=Path("documents/financial_report.pdf"),
        document_id="annual-report-2024",
        metadata=metadata
    )
    
    print(f"Document ID: {result['document_id']}")
    print(f"Source: {result['metadata']['source']}")
    print(f"Sender: {result['metadata']['sender']}")
    print(f"Classification: {result['metadata']['classification']}")
    print(f"Ingested at: {result['ingestion_timestamp']}")

# Run
asyncio.run(ingest_with_metadata())
```

---

## Example 4: Batch Ingestion

Process multiple documents in a single call.

```python
import asyncio
from pathlib import Path
from app.ingestion.processor import DocumentIngestionProcessor

async def batch_ingest():
    """Ingest multiple documents"""
    processor = DocumentIngestionProcessor()
    
    # Collect files to ingest
    documents_dir = Path("documents/")
    files = [
        documents_dir / "report.pdf",
        documents_dir / "memo.docx",
        documents_dir / "notes.txt",
    ]
    
    # Metadata for each file
    metadata_list = [
        {"source": "annual-report"},
        {"source": "internal-memo"},
        {"source": "meeting-notes"},
    ]
    
    # Batch ingest
    results = await processor.ingest_batch(files, metadata_list)
    
    # Process results
    print(f"Total files: {len(results)}")
    for result in results:
        status = "✓" if result.get("document_id") else "✗"
        print(f"{status} {result['file_name']}: "
              f"{result['content_length']} chars")

# Run
asyncio.run(batch_ingest())
```

**Output:**
```
Total files: 3
✓ report.pdf: 15234 chars
✓ memo.docx: 5234 chars
✓ notes.txt: 2100 chars
```

---

## Example 5: Page-by-Page Processing

Access and process PDF content page by page.

```python
import asyncio
from pathlib import Path
from app.ingestion.processor import DocumentIngestionProcessor

async def process_pages():
    """Process PDF pages individually"""
    processor = DocumentIngestionProcessor()
    
    result = await processor.ingest_document(
        file_path=Path("documents/report.pdf")
    )
    
    print(f"Document: {result['file_name']}")
    print(f"Total pages: {result['page_count']}\n")
    
    # Process each page
    for page in result['pages']:
        page_num = page['page_number']
        text = page['text']
        length = page['length']
        
        print(f"Page {page_num}: {length} characters")
        if length > 0:
            # Process page content
            preview = text[:75] + "..." if len(text) > 75 else text
            print(f"  Content: {preview}\n")

# Run
asyncio.run(process_pages())
```

---

## Example 6: Handling Errors Gracefully

Implement error handling with retry logic.

```python
import asyncio
from pathlib import Path
from app.ingestion.processor import DocumentIngestionProcessor
from app.config.exceptions import ValidationError, DocumentProcessingError

async def ingest_with_error_handling():
    """Ingest with comprehensive error handling"""
    processor = DocumentIngestionProcessor()
    files = [
        Path("documents/report.pdf"),
        Path("documents/invalid.xyz"),  # Unsupported format
        Path("documents/missing.pdf"),  # Doesn't exist
        Path("documents/memo.docx"),
    ]
    
    successful = []
    failed = []
    
    for file_path in files:
        try:
            result = await processor.ingest_document(file_path)
            successful.append(result['file_name'])
            print(f"✓ {file_path.name}")
        except ValidationError as e:
            failed.append((file_path.name, "Validation error"))
            print(f"✗ {file_path.name}: Validation error - {e}")
        except DocumentProcessingError as e:
            failed.append((file_path.name, "Processing error"))
            print(f"✗ {file_path.name}: Processing error - {e}")
        except Exception as e:
            failed.append((file_path.name, "Unknown error"))
            print(f"✗ {file_path.name}: Unknown error - {e}")
    
    print(f"\nSummary: {len(successful)} successful, {len(failed)} failed")

# Run
asyncio.run(ingest_with_error_handling())
```

---

## Example 7: API Usage - Single File Upload

Upload a file via the REST API.

```bash
#!/bin/bash

# Upload single file
curl -X POST "http://localhost:8000/api/v1/documents/ingest" \
  -F "file=@report.pdf" \
  -F "document_id=my-report-2024"

# Response:
# {
#     "status": "success",
#     "document_id": "my-report-2024",
#     "file_name": "report.pdf",
#     "file_type": "pdf",
#     "content_length": 15234,
#     "message": "Document ingested: 15234 characters"
# }
```

---

## Example 8: API Usage - Batch Upload

Upload multiple files via the REST API.

```bash
#!/bin/bash

# Batch upload
curl -X POST "http://localhost:8000/api/v1/documents/batch-ingest" \
  -F "files=@report.pdf" \
  -F "files=@memo.docx" \
  -F "files=@notes.txt"

# Response:
# {
#     "total_files": 3,
#     "successful": 3,
#     "failed": 0,
#     "documents": [
#         {
#             "status": "success",
#             "document_id": "a1b2c3d4e5f67890",
#             "file_name": "report.pdf",
#             "file_type": "pdf",
#             "content_length": 15234
#         },
#         ...
#     ],
#     "errors": []
# }
```

---

## Example 9: API Usage - File Validation

Validate a file without extracting content.

```bash
#!/bin/bash

# Validate file
curl -X POST "http://localhost:8000/api/v1/documents/validate" \
  -F "file=@report.pdf"

# Response (valid):
# {
#     "is_valid": true,
#     "file_name": "report.pdf",
#     "file_type": "pdf",
#     "file_size_bytes": 1024000,
#     "error": null
# }

# Response (invalid):
# {
#     "is_valid": false,
#     "file_name": "broken.pdf",
#     "file_type": "pdf",
#     "file_size_bytes": 512,
#     "error": "Invalid PDF file: Missing PDF header"
# }
```

---

## Example 10: Integration with FastAPI Dependency

Use the processor in a FastAPI dependency.

```python
from fastapi import Depends, FastAPI
from app.ingestion.processor import DocumentIngestionProcessor

app = FastAPI()

# Create dependency
def get_processor() -> DocumentIngestionProcessor:
    """FastAPI dependency for processor"""
    return DocumentIngestionProcessor()

# Use in route
@app.post("/custom/ingest")
async def custom_ingest(
    file_path: str,
    processor: DocumentIngestionProcessor = Depends(get_processor)
):
    """Custom ingestion endpoint"""
    from pathlib import Path
    
    result = await processor.ingest_document(Path(file_path))
    return {
        "document_id": result["document_id"],
        "status": "ingested",
        "content_length": result["content_length"],
    }
```

---

## Example 11: Processing by File Type

Handle different file types with specialized logic.

```python
import asyncio
from pathlib import Path
from app.ingestion.processor import DocumentIngestionProcessor
from app.ingestion.validators import FileType, FileValidator

async def process_by_type():
    """Process different file types differently"""
    processor = DocumentIngestionProcessor()
    file_path = Path("documents/report.pdf")
    
    # Detect file type
    file_type = FileValidator.get_file_type(file_path)
    
    result = await processor.ingest_document(file_path)
    
    if file_type == FileType.PDF:
        print(f"Processing PDF with {result['page_count']} pages")
        # PDF-specific processing
        for page in result['pages']:
            print(f"  Page {page['page_number']}: {page['length']} chars")
    
    elif file_type == FileType.DOCX:
        print(f"Processing DOCX document")
        props = result['metadata'].get('document_properties', {})
        print(f"  Author: {props.get('author')}")
        print(f"  Created: {props.get('created')}")
    
    elif file_type == FileType.TXT:
        print(f"Processing plain text file")
        print(f"  Size: {result['file_size_bytes']} bytes")

# Run
asyncio.run(process_by_type())
```

---

## Example 12: Saving Extraction Results

Save extraction results to JSON for later processing.

```python
import asyncio
import json
from pathlib import Path
from datetime import datetime
from app.ingestion.processor import DocumentIngestionProcessor

async def save_extraction():
    """Save extraction results to JSON"""
    processor = DocumentIngestionProcessor()
    
    result = await processor.ingest_document(
        file_path=Path("documents/report.pdf")
    )
    
    # Prepare for JSON (convert datetime to string)
    output = {
        **result,
        "ingestion_timestamp": result["ingestion_timestamp"],
    }
    
    # Save to file
    output_path = Path("extraction_results.json")
    with open(output_path, "w") as f:
        json.dump(output, f, indent=2)
    
    print(f"Extraction saved to: {output_path}")

# Run
asyncio.run(save_extraction())
```

---

## Example 13: Concurrent Batch Processing

Process multiple files concurrently for better performance.

```python
import asyncio
from pathlib import Path
from app.ingestion.processor import DocumentIngestionProcessor

async def concurrent_processing():
    """Process files concurrently"""
    processor = DocumentIngestionProcessor()
    
    files = [
        Path("documents/report1.pdf"),
        Path("documents/report2.pdf"),
        Path("documents/memo.docx"),
        Path("documents/notes.txt"),
    ]
    
    # Create tasks for concurrent processing
    tasks = [
        processor.ingest_document(file)
        for file in files
    ]
    
    # Run concurrently
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Process results
    for file, result in zip(files, results):
        if isinstance(result, Exception):
            print(f"✗ {file.name}: {result}")
        else:
            print(f"✓ {file.name}: {result['content_length']} chars")

# Run
asyncio.run(concurrent_processing())
```

---

## Example 14: Metadata Extraction Details

Extract and display all available metadata.

```python
import asyncio
from pathlib import Path
from app.ingestion.processor import DocumentIngestionProcessor

async def display_metadata():
    """Extract and display all metadata"""
    processor = DocumentIngestionProcessor()
    
    result = await processor.ingest_document(
        file_path=Path("documents/report.pdf")
    )
    
    print("=== Document Information ===")
    print(f"File: {result['file_name']}")
    print(f"Type: {result['file_type']}")
    print(f"Size: {result['file_size_bytes']} bytes")
    print(f"Ingested: {result['ingestion_timestamp']}")
    
    print("\n=== Content Information ===")
    print(f"Content length: {result['content_length']} characters")
    if result['page_count']:
        print(f"Page count: {result['page_count']}")
    
    print("\n=== Metadata ===")
    for key, value in result['metadata'].items():
        if isinstance(value, dict):
            print(f"{key}:")
            for sub_key, sub_value in value.items():
                print(f"  {sub_key}: {sub_value}")
        else:
            print(f"{key}: {value}")

# Run
asyncio.run(display_metadata())
```

---

## Example 15: Testing the Ingestion Pipeline

Unit test examples for ingestion functionality.

```python
import pytest
from pathlib import Path
import tempfile
from app.ingestion.processor import DocumentIngestionProcessor
from app.ingestion.validators import FileValidator

@pytest.fixture
def processor():
    return DocumentIngestionProcessor()

@pytest.mark.asyncio
async def test_txt_ingestion(processor):
    """Test TXT file ingestion"""
    # Create temp file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write("Test document content")
        path = Path(f.name)
    
    try:
        # Ingest
        result = await processor.ingest_document(path)
        
        # Assert
        assert result['file_type'] == 'txt'
        assert result['content_length'] > 0
        assert result['document_id'] is not None
    finally:
        path.unlink()

@pytest.mark.asyncio
async def test_validation_error(processor):
    """Test validation error handling"""
    fake_path = Path("/nonexistent/file.pdf")
    
    with pytest.raises(ValidationError):
        await processor.ingest_document(fake_path)

def test_file_validator():
    """Test file validator"""
    # Unsupported extension
    assert FileValidator.validate_filename("document.xyz") is False
    
    # Invalid filename
    assert FileValidator.validate_filename("file<>.txt") is False
    
    # Valid filenames
    assert FileValidator.validate_filename("document.pdf") is True
    assert FileValidator.validate_filename("report.docx") is True

# Run tests
# pytest ingestion_test.py -v
```

---

## Summary of Examples

| Example | Use Case |
|---------|----------|
| 1 | Basic single document ingestion |
| 2 | Pre-validation before processing |
| 3 | Custom IDs and metadata preservation |
| 4 | Batch processing of multiple files |
| 5 | Page-by-page PDF processing |
| 6 | Error handling and recovery |
| 7-9 | REST API usage |
| 10 | FastAPI integration |
| 11 | Format-specific processing |
| 12 | Results persistence |
| 13 | Concurrent batch processing |
| 14 | Metadata extraction |
| 15 | Unit testing |

---

## Performance Tips

1. **Use Batch Ingestion**: Process multiple files together for better resource utilization
2. **Validate Early**: Check files before ingestion to avoid processing errors
3. **Concurrent Processing**: Use `asyncio.gather()` for multiple independent files
4. **Memory Management**: For very large PDFs, consider processing page-by-page
5. **Error Recovery**: Implement retry logic for transient failures

---

## Debugging

Enable debug logging to troubleshoot ingestion issues:

```python
import logging

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# Now run ingestion with detailed logs
result = asyncio.run(ingest_single_document())
```

See **INGESTION_PIPELINE.md** for complete documentation.
