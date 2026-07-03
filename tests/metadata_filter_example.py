"""
Metadata filtering examples.

Demonstrates:
1. Basic document type filtering (HR, Finance)
2. Date range filtering
3. Author filtering
4. Department filtering
5. Combined multi-criteria filtering
6. Custom field filtering
7. No matching results handling
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any


async def example_basic_document_type_filtering():
    """
    Example 1: Basic document type filtering.

    Filter documents by type: HR, Finance, Legal, etc.
    Demonstrates:
    - Single document type filter
    - Multiple document types (OR logic)
    - Document type statistics
    """
    from app.retrieval.metadata_filter import MetadataFilter, MetadataFilterCriteria

    print("\n" + "="*70)
    print("EXAMPLE 1: Document Type Filtering")
    print("="*70)

    # Sample documents with metadata
    documents = [
        {
            "chunk_id": "doc1",
            "text": "HR Policy on Remote Work: Employees may work remotely...",
            "source_file": "hr_policies.pdf",
            "page_number": 5,
            "metadata": {
                "document_type": "HR",
                "author": "Jane Smith",
                "department": "Human Resources",
            },
        },
        {
            "chunk_id": "doc2",
            "text": "Q3 Financial Report: Total revenue increased by 15%...",
            "source_file": "finance_report.pdf",
            "page_number": 1,
            "metadata": {
                "document_type": "Finance",
                "author": "John Doe",
                "department": "Finance",
            },
        },
        {
            "chunk_id": "doc3",
            "text": "Employee Benefits Guide: Healthcare coverage includes...",
            "source_file": "benefits_guide.pdf",
            "page_number": 10,
            "metadata": {
                "document_type": "HR",
                "author": "Jane Smith",
                "department": "Human Resources",
            },
        },
        {
            "chunk_id": "doc4",
            "text": "Q3 Budget Analysis: Department spending vs allocation...",
            "source_file": "budget_analysis.pdf",
            "page_number": 15,
            "metadata": {
                "document_type": "Finance",
                "author": "John Doe",
                "department": "Finance",
            },
        },
    ]

    filter_obj = MetadataFilter()

    # Test 1: HR documents only
    print("\n--- Filter: HR Documents Only ---")
    criteria = MetadataFilterCriteria(document_type="HR")
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Original: {stats['original_count']} documents")
    print(f"After filtering: {stats['filtered_count']} documents")
    print(f"Filter ratio: {stats['filter_ratio']:.0%}")
    print(f"Documents:")
    for doc in filtered:
        print(f"  • {doc['source_file']} - {doc['text'][:50]}...")

    # Test 2: Finance documents only
    print("\n--- Filter: Finance Documents Only ---")
    criteria = MetadataFilterCriteria(document_type="Finance")
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Original: {stats['original_count']} documents")
    print(f"After filtering: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['source_file']}")

    # Test 3: Multiple document types (HR or Finance)
    print("\n--- Filter: HR OR Finance ---")
    criteria = MetadataFilterCriteria(document_types=["HR", "Finance"])
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"After filtering: {stats['filtered_count']} documents (all)")
    print("Result: All documents match (HR or Finance)")


async def example_date_range_filtering():
    """
    Example 2: Date range filtering.

    Filter documents by date ranges (ISO 8601 format).
    Demonstrates:
    - Start date only
    - End date only
    - Date range (start + end)
    - No matching dates
    """
    from app.retrieval.metadata_filter import MetadataFilter, MetadataFilterCriteria, DateRange

    print("\n" + "="*70)
    print("EXAMPLE 2: Date Range Filtering")
    print("="*70)

    # Documents with various dates
    documents = [
        {
            "chunk_id": "doc1",
            "text": "January report...",
            "metadata": {"document_date": "2024-01-15"},
        },
        {
            "chunk_id": "doc2",
            "text": "March report...",
            "metadata": {"document_date": "2024-03-20"},
        },
        {
            "chunk_id": "doc3",
            "text": "June report...",
            "metadata": {"document_date": "2024-06-10"},
        },
        {
            "chunk_id": "doc4",
            "text": "September report...",
            "metadata": {"document_date": "2024-09-05"},
        },
    ]

    filter_obj = MetadataFilter()

    # Test 1: After specific date
    print("\n--- Filter: Documents after 2024-03-01 ---")
    criteria = MetadataFilterCriteria(
        date_range=DateRange(start_date="2024-03-01")
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['metadata']['document_date']}")

    # Test 2: Before specific date
    print("\n--- Filter: Documents before 2024-07-01 ---")
    criteria = MetadataFilterCriteria(
        date_range=DateRange(end_date="2024-07-01")
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['metadata']['document_date']}")

    # Test 3: Date range
    print("\n--- Filter: Q2 Documents (2024-04-01 to 2024-06-30) ---")
    criteria = MetadataFilterCriteria(
        date_range=DateRange(
            start_date="2024-04-01",
            end_date="2024-06-30",
        )
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['metadata']['document_date']}")

    # Test 4: No matches
    print("\n--- Filter: Future documents (2025+) ---")
    criteria = MetadataFilterCriteria(
        date_range=DateRange(start_date="2025-01-01")
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents (no match)")


async def example_author_filtering():
    """
    Example 3: Author filtering.

    Filter documents by author.
    Demonstrates:
    - Single author
    - Multiple authors (OR)
    - Cross-document author search
    """
    from app.retrieval.metadata_filter import MetadataFilter, MetadataFilterCriteria

    print("\n" + "="*70)
    print("EXAMPLE 3: Author Filtering")
    print("="*70)

    documents = [
        {
            "chunk_id": "doc1",
            "text": "Document about AI...",
            "metadata": {"author": "Alice Johnson"},
        },
        {
            "chunk_id": "doc2",
            "text": "Document about ML...",
            "metadata": {"author": "Bob Smith"},
        },
        {
            "chunk_id": "doc3",
            "text": "Another AI document...",
            "metadata": {"author": "Alice Johnson"},
        },
        {
            "chunk_id": "doc4",
            "text": "Document about LLMs...",
            "metadata": {"author": "Charlie Brown"},
        },
    ]

    filter_obj = MetadataFilter()

    # Test 1: Single author
    print("\n--- Filter: Documents by Alice Johnson ---")
    criteria = MetadataFilterCriteria(author="Alice Johnson")
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['text'][:40]}... ({doc['metadata']['author']})")

    # Test 2: Multiple authors
    print("\n--- Filter: Documents by Alice OR Bob ---")
    criteria = MetadataFilterCriteria(authors=["Alice Johnson", "Bob Smith"])
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['metadata']['author']}")


async def example_department_filtering():
    """
    Example 4: Department filtering.

    Filter documents by department.
    Demonstrates:
    - Single department
    - Multiple departments
    - Department-based access control
    """
    from app.retrieval.metadata_filter import MetadataFilter, MetadataFilterCriteria

    print("\n" + "="*70)
    print("EXAMPLE 4: Department Filtering")
    print("="*70)

    documents = [
        {
            "chunk_id": "doc1",
            "text": "Engineering team policies...",
            "metadata": {"department": "Engineering"},
        },
        {
            "chunk_id": "doc2",
            "text": "HR handbook...",
            "metadata": {"department": "Human Resources"},
        },
        {
            "chunk_id": "doc3",
            "text": "Engineering project specs...",
            "metadata": {"department": "Engineering"},
        },
        {
            "chunk_id": "doc4",
            "text": "Sales strategy...",
            "metadata": {"department": "Sales"},
        },
        {
            "chunk_id": "doc5",
            "text": "Sales territory map...",
            "metadata": {"department": "Sales"},
        },
    ]

    filter_obj = MetadataFilter()

    # Test 1: Single department
    print("\n--- Filter: Engineering Department Documents ---")
    criteria = MetadataFilterCriteria(department="Engineering")
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['text'][:40]}...")

    # Test 2: Multiple departments
    print("\n--- Filter: Engineering OR Sales Documents ---")
    criteria = MetadataFilterCriteria(departments=["Engineering", "Sales"])
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['metadata']['department']}")


async def example_combined_filtering():
    """
    Example 5: Combined multi-criteria filtering.

    Apply multiple filters simultaneously (AND logic).
    Demonstrates:
    - Document type + department
    - Document type + date range
    - Document type + author + department
    - Progressive filtering
    """
    from app.retrieval.metadata_filter import MetadataFilter, MetadataFilterCriteria, DateRange

    print("\n" + "="*70)
    print("EXAMPLE 5: Combined Multi-Criteria Filtering")
    print("="*70)

    documents = [
        {
            "chunk_id": "doc1",
            "text": "HR Policy on Remote Work",
            "metadata": {
                "document_type": "HR",
                "department": "Human Resources",
                "author": "Jane Smith",
                "document_date": "2024-01-15",
            },
        },
        {
            "chunk_id": "doc2",
            "text": "HR Benefits Guide",
            "metadata": {
                "document_type": "HR",
                "department": "Human Resources",
                "author": "Jane Smith",
                "document_date": "2024-02-20",
            },
        },
        {
            "chunk_id": "doc3",
            "text": "Q1 Finance Report",
            "metadata": {
                "document_type": "Finance",
                "department": "Finance",
                "author": "John Doe",
                "document_date": "2024-02-15",
            },
        },
        {
            "chunk_id": "doc4",
            "text": "Q2 Finance Report",
            "metadata": {
                "document_type": "Finance",
                "department": "Finance",
                "author": "John Doe",
                "document_date": "2024-05-15",
            },
        },
    ]

    filter_obj = MetadataFilter()

    # Test 1: Document type + department
    print("\n--- Filter: HR documents in Human Resources department ---")
    criteria = MetadataFilterCriteria(
        document_type="HR",
        department="Human Resources",
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(
            f"  • {doc['metadata']['document_type']} / "
            f"{doc['metadata']['department']}"
        )

    # Test 2: Document type + date range
    print("\n--- Filter: Finance documents from Q1 (2024-01 to 2024-03) ---")
    criteria = MetadataFilterCriteria(
        document_type="Finance",
        date_range=DateRange(
            start_date="2024-01-01",
            end_date="2024-03-31",
        ),
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['metadata']['document_date']}")

    # Test 3: Document type + author + date range
    print("\n--- Filter: HR documents by Jane Smith before 2024-02-01 ---")
    criteria = MetadataFilterCriteria(
        document_type="HR",
        author="Jane Smith",
        date_range=DateRange(end_date="2024-02-01"),
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(
            f"  • {doc['metadata']['document_date']} - "
            f"{doc['text'][:30]}..."
        )

    # Test 4: No matching results
    print("\n--- Filter: Finance documents in HR department (no match) ---")
    criteria = MetadataFilterCriteria(
        document_type="Finance",
        department="Human Resources",
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents (no match)")
    print("Reason: No Finance documents exist in HR department")


async def example_custom_field_filtering():
    """
    Example 6: Custom field filtering.

    Filter by custom metadata fields.
    Demonstrates:
    - Single custom field
    - Multiple custom fields
    - Custom field combinations
    """
    from app.retrieval.metadata_filter import MetadataFilter, MetadataFilterCriteria

    print("\n" + "="*70)
    print("EXAMPLE 6: Custom Field Filtering")
    print("="*70)

    documents = [
        {
            "chunk_id": "doc1",
            "text": "Public announcement...",
            "metadata": {
                "document_type": "News",
                "classification": "Public",
                "confidentiality_level": 1,
            },
        },
        {
            "chunk_id": "doc2",
            "text": "Internal strategy...",
            "metadata": {
                "document_type": "Strategy",
                "classification": "Internal",
                "confidentiality_level": 2,
            },
        },
        {
            "chunk_id": "doc3",
            "text": "Executive summary...",
            "metadata": {
                "document_type": "Strategy",
                "classification": "Confidential",
                "confidentiality_level": 3,
            },
        },
    ]

    filter_obj = MetadataFilter()

    # Test 1: Single custom field
    print("\n--- Filter: Public documents only ---")
    criteria = MetadataFilterCriteria(custom_fields={"classification": "Public"})
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • Classification: {doc['metadata']['classification']}")

    # Test 2: Multiple custom field values
    print("\n--- Filter: Public OR Internal documents ---")
    criteria = MetadataFilterCriteria(
        custom_fields={"classification": ["Public", "Internal"]}
    )
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • {doc['metadata']['classification']}")

    # Test 3: Numeric custom field
    print("\n--- Filter: Low confidentiality (level <= 2) ---")
    # For this example, we'd need custom logic beyond simple field matching
    # In practice, you'd handle this via custom_fields
    criteria = MetadataFilterCriteria(custom_fields={"confidentiality_level": [1, 2]})
    filtered, stats = filter_obj.apply_filters(documents, criteria)

    print(f"Result: {stats['filtered_count']} documents")
    for doc in filtered:
        print(f"  • Level: {doc['metadata']['confidentiality_level']}")


async def example_filter_descriptions():
    """
    Example 7: Human-readable filter descriptions.

    Demonstrates:
    - Getting filter descriptions
    - Logging applied filters
    - User-facing filter information
    """
    from app.retrieval.metadata_filter import MetadataFilter, MetadataFilterCriteria, DateRange

    print("\n" + "="*70)
    print("EXAMPLE 7: Filter Descriptions")
    print("="*70)

    filter_obj = MetadataFilter()

    # Complex filter criteria
    criteria = MetadataFilterCriteria(
        document_types=["HR", "Finance"],
        date_range=DateRange(
            start_date="2024-01-01",
            end_date="2024-12-31",
        ),
        authors=["Alice Johnson", "Bob Smith"],
        departments=["Engineering", "Sales"],
        custom_fields={"classification": "Public"},
    )

    descriptions = filter_obj.get_applied_filters_description(criteria)

    print("\nApplied Filters:")
    for i, desc in enumerate(descriptions, 1):
        print(f"  [{i}] {desc}")

    print("\n--- Filter Applied ---")
    print(f"Total conditions: {len(descriptions)}")
    print("All must match (AND logic)")

    # Simple filter
    print("\n--- Simple Filter ---")
    simple_criteria = MetadataFilterCriteria(department="Engineering")
    simple_descriptions = filter_obj.get_applied_filters_description(simple_criteria)

    print("Applied Filters:")
    for desc in simple_descriptions:
        print(f"  • {desc}")


METADATA_FILTER_EXPLANATION = """
METADATA FILTERING SYSTEM
==========================

Overview
--------
Metadata filtering allows efficient document retrieval by pre-filtering
on structured fields like document type, date, author, and department.
Reduces result set before returning to user.

Problem This Solves
-------------------
1. Access Control: Filter documents by department/classification
2. Relevance: Show only documents of requested type
3. Temporal: Filter by date range (recent documents only)
4. Context: Reduce noise by filtering early in pipeline
5. Performance: Smaller result sets to rerank/verify

How It Works
-----------

Step 1: Accept Filter Criteria
  Input:
    - document_type: "HR" | "Finance" | etc.
    - date_range: {"start_date": "2024-01-01", "end_date": "2024-12-31"}
    - author: "Jane Smith"
    - department: "Engineering"
    - custom_fields: {"key": "value"}

Step 2: Validate Criteria
  Checks:
    - Date format is ISO 8601 (YYYY-MM-DD)
    - start_date <= end_date
    - No conflicting criteria (both single and list versions)

Step 3: Build Where Clause
  Converts to ChromaDB syntax:
    {"document_type": {"$eq": "HR"}}
    {"document_date": {"$gte": "2024-01-01"}}
    {"author": {"$in": ["Alice", "Bob"]}}

Step 4: Apply Filters (Pre-Retrieval)
  Best Practice:
    1. Retrieve with higher top_k (e.g., top_k * 2)
    2. Apply filters to reduce set
    3. Return top_k filtered results

Step 5: Return Results with Statistics
  Response includes:
    - Filtered documents
    - Original count (before filtering)
    - Filtered count (after filtering)
    - Filter ratio (remaining %)
    - Applied filter descriptions

Filter Operators
----------------
Single value vs List:
  - document_type="HR": Match exactly "HR"
  - document_types=["HR", "Finance"]: Match "HR" OR "Finance"

Date ranges:
  - start_date only: From date onwards
  - end_date only: Up to date
  - Both: Inclusive date range

Custom fields:
  - {"field": "value"}: Exact match
  - {"field": ["v1", "v2"]}: IN list (OR)

AND Logic
---------
Multiple criteria are combined with AND:
  - document_type="HR" AND department="Engineering"
  - Only documents matching BOTH conditions

AND vs OR
---------
Single field (OR logic):
  - document_types=["HR", "Finance"] → HR OR Finance

Multiple fields (AND logic):
  - document_type="HR" AND author="Jane" → Both required

Example Workflow
----------------

Scenario: "HR documents from Q1 by Jane Smith"

Request:
  {
    "query": "employee benefits",
    "metadata_filter": {
      "document_type": "HR",
      "date_range": {
        "start_date": "2024-01-01",
        "end_date": "2024-03-31"
      },
      "author": "Jane Smith"
    },
    "top_k": 5
  }

Steps:
  1. Retrieve top 10 documents (higher top_k for filtering)
  2. Apply filters:
     - Keep only HR documents
     - Keep only Q1 documents (Jan-Mar)
     - Keep only Jane Smith documents
  3. Result: 2 matching documents (out of 10)
  4. Return top 5 (actual 2, but room for 5)

Response:
  {
    "success": true,
    "documents": [doc1, doc2],
    "original_count": 10,
    "filtered_count": 2,
    "filters_applied": [
      "Document Type: HR",
      "Date Range: 2024-01-01 to 2024-03-31",
      "Author: Jane Smith"
    ]
  }

API Usage
---------
POST /api/v1/retrieval/filtered
  Request:
    {
      "query": "remote work policy",
      "metadata_filter": {
        "document_type": "HR",
        "date_range": {
          "start_date": "2024-01-01"
        }
      },
      "top_k": 5
    }
  
  Response:
    {
      "success": true,
      "documents": [...],
      "original_count": 50,
      "filtered_count": 8,
      "statistics": {
        "original_count": 50,
        "filtered_count": 8,
        "filtered_out": 42,
        "filter_ratio": 0.16
      },
      "filters_applied": [
        "Document Type: HR",
        "From Date: 2024-01-01"
      ],
      "retrieval_time_ms": 145.2,
      "filtering_time_ms": 3.5
    }

In Code:
  criteria = MetadataFilterCriteria(
    document_type="HR",
    date_range=DateRange(start_date="2024-01-01")
  )
  
  filter_obj = MetadataFilter()
  filtered, stats = filter_obj.apply_filters(documents, criteria)

Supported Filter Types
----------------------
1. Document Type
   - document_type: "HR" | "Finance" | "Legal" | custom
   - document_types: ["HR", "Finance", ...]

2. Date Range (ISO 8601: YYYY-MM-DD)
   - start_date: "2024-01-01"
   - end_date: "2024-12-31"
   - Both or either

3. Author
   - author: "Jane Smith"
   - authors: ["Jane Smith", "John Doe", ...]

4. Department
   - department: "Engineering"
   - departments: ["Engineering", "Sales", ...]

5. Custom Fields
   - custom_fields: {"key": "value"}
   - custom_fields: {"key": ["val1", "val2"]}
   - Any arbitrary metadata field

Common Patterns
---------------
Department-based filtering:
  criteria = MetadataFilterCriteria(
    departments=["Engineering", "Product"]
  )

Recent documents (last 30 days):
  from datetime import datetime, timedelta
  cutoff = (datetime.now() - timedelta(days=30)).isoformat()
  criteria = MetadataFilterCriteria(
    date_range=DateRange(start_date=cutoff)
  )

Specific author and type:
  criteria = MetadataFilterCriteria(
    document_type="Policy",
    author="CEO"
  )

Classified documents:
  criteria = MetadataFilterCriteria(
    custom_fields={"classification": "Public"}
  )

Best Practices
--------------
1. Pre-filtering Optimization
   - Use filters early in pipeline
   - Retrieve with higher top_k before filtering
   - Reduces reranking cost

2. Filter Ordering
   - Most restrictive first (few matches)
   - Reduces work in later stages

3. Statistics Tracking
   - Log filter_ratio for monitoring
   - Alert if ratio too low (few results)
   - Suggest broader criteria to user

4. User Experience
   - Provide filter descriptions
   - Show "5 of 200" (filtered count)
   - Suggest alternative criteria

5. Performance
   - Consider pre-computing indices on metadata
   - Use date ranges vs individual dates
   - Batch filter operations

Future Enhancements
------------------
1. Cached Metadata Indices
   - Pre-compute indices on common fields
   - Faster filtering for large datasets

2. Regex Pattern Matching
   - Support regex in custom fields
   - Flexible string matching

3. Range Queries
   - Greater than / less than operators
   - Between ranges for numeric fields

4. Full-Text Search in Metadata
   - Search across all metadata fields
   - Useful for description/content filtering

5. Dynamic Filter Suggestions
   - Auto-suggest filters based on query
   - "You might want to filter by X"

6. Faceted Search
   - Show available filter values
   - Document count per filter value
   - Interactive filter refinement
"""

print(METADATA_FILTER_EXPLANATION)


async def main():
    """Run all metadata filtering examples."""
    print("\n" + "="*70)
    print("METADATA FILTERING EXAMPLES")
    print("="*70)

    await example_basic_document_type_filtering()
    await example_date_range_filtering()
    await example_author_filtering()
    await example_department_filtering()
    await example_combined_filtering()
    await example_custom_field_filtering()
    await example_filter_descriptions()

    print("\n" + "="*70)
    print("FILTERING EXPLANATION")
    print("="*70)
    print(METADATA_FILTER_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
