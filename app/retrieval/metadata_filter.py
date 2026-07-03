"""
Metadata filtering for document retrieval.

Supports filtering by:
- Document type (HR, Finance, etc.)
- Date range (start_date, end_date)
- Author
- Department
- Custom metadata fields

Integrates with ChromaDB where clauses for efficient pre-filtering.
"""

import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class FilterOperator(str, Enum):
    """Filter operation types."""

    EQUALS = "="
    NOT_EQUALS = "!="
    IN = "in"
    NOT_IN = "not_in"
    CONTAINS = "contains"
    GT = ">"
    GTE = ">="
    LT = "<"
    LTE = "<="
    AND = "and"
    OR = "or"


@dataclass
class DateRange:
    """Date range filter."""

    start_date: Optional[str] = None  # ISO 8601 format (YYYY-MM-DD)
    end_date: Optional[str] = None    # ISO 8601 format (YYYY-MM-DD)

    def validate(self) -> bool:
        """Validate date range."""
        if not self.start_date and not self.end_date:
            return True

        if self.start_date:
            try:
                datetime.fromisoformat(self.start_date)
            except ValueError:
                logger.error(f"Invalid start_date format: {self.start_date}")
                return False

        if self.end_date:
            try:
                datetime.fromisoformat(self.end_date)
            except ValueError:
                logger.error(f"Invalid end_date format: {self.end_date}")
                return False

        if self.start_date and self.end_date:
            start = datetime.fromisoformat(self.start_date)
            end = datetime.fromisoformat(self.end_date)
            if start > end:
                logger.error(f"start_date {self.start_date} after end_date {self.end_date}")
                return False

        return True

    def to_dict(self) -> Dict[str, Optional[str]]:
        """Convert to dictionary."""
        return {
            "start_date": self.start_date,
            "end_date": self.end_date,
        }


@dataclass
class MetadataFilterCriteria:
    """Metadata filter criteria for retrieval."""

    document_type: Optional[str] = None  # e.g., "HR", "Finance", "Legal"
    document_types: Optional[List[str]] = None  # Multiple document types (OR)
    date_range: Optional[DateRange] = None
    author: Optional[str] = None
    authors: Optional[List[str]] = None  # Multiple authors (OR)
    department: Optional[str] = None
    departments: Optional[List[str]] = None  # Multiple departments (OR)
    custom_fields: Dict[str, Any] = field(default_factory=dict)  # Additional metadata

    def validate(self) -> tuple[bool, Optional[str]]:
        """
        Validate filter criteria.

        Returns:
            (is_valid, error_message)
        """
        # Validate date range
        if self.date_range and not self.date_range.validate():
            return False, "Invalid date range"

        # Ensure either single value or list is provided (not both)
        if self.document_type and self.document_types:
            return False, "Provide either document_type or document_types, not both"

        if self.author and self.authors:
            return False, "Provide either author or authors, not both"

        if self.department and self.departments:
            return False, "Provide either department or departments, not both"

        # Empty criteria is valid (no filtering)
        return True, None

    def is_empty(self) -> bool:
        """Check if no filters are specified."""
        return (
            not self.document_type
            and not self.document_types
            and not self.date_range
            and not self.author
            and not self.authors
            and not self.department
            and not self.departments
            and not self.custom_fields
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "document_type": self.document_type,
            "document_types": self.document_types,
            "date_range": self.date_range.to_dict() if self.date_range else None,
            "author": self.author,
            "authors": self.authors,
            "department": self.department,
            "departments": self.departments,
            "custom_fields": self.custom_fields,
        }


class MetadataFilter:
    """Filter documents by metadata using ChromaDB where clauses."""

    def __init__(self):
        """Initialize metadata filter."""
        pass

    def build_where_clause(self, criteria: MetadataFilterCriteria) -> Optional[Dict[str, Any]]:
        """
        Build ChromaDB where clause from filter criteria.

        ChromaDB where clause format:
            {"field": "value"} - exact match
            {"field": {"$eq": "value"}} - exact match
            {"field": {"$in": ["val1", "val2"]}} - in list
            {"field": {"$gt": value}} - greater than
            {"$and": [clause1, clause2]} - AND logic
            {"$or": [clause1, clause2]} - OR logic

        Args:
            criteria: MetadataFilterCriteria

        Returns:
            Where clause for ChromaDB or None if no filtering
        """
        if criteria.is_empty():
            return None

        clauses = []

        # Document type filter
        if criteria.document_type:
            clauses.append({"document_type": {"$eq": criteria.document_type}})
        elif criteria.document_types:
            clauses.append({"document_type": {"$in": criteria.document_types}})

        # Date range filter
        if criteria.date_range:
            if criteria.date_range.start_date:
                clauses.append({"document_date": {"$gte": criteria.date_range.start_date}})
            if criteria.date_range.end_date:
                clauses.append({"document_date": {"$lte": criteria.date_range.end_date}})

        # Author filter
        if criteria.author:
            clauses.append({"author": {"$eq": criteria.author}})
        elif criteria.authors:
            clauses.append({"author": {"$in": criteria.authors}})

        # Department filter
        if criteria.department:
            clauses.append({"department": {"$eq": criteria.department}})
        elif criteria.departments:
            clauses.append({"department": {"$in": criteria.departments}})

        # Custom fields
        for field_name, field_value in criteria.custom_fields.items():
            if isinstance(field_value, list):
                clauses.append({field_name: {"$in": field_value}})
            elif isinstance(field_value, dict) and "$in" in field_value:
                # Support explicit $in syntax
                clauses.append({field_name: field_value})
            else:
                clauses.append({field_name: {"$eq": field_value}})

        # Combine clauses with AND
        if not clauses:
            return None
        elif len(clauses) == 1:
            return clauses[0]
        else:
            return {"$and": clauses}

    def validate_metadata_fields(
        self,
        metadata: Dict[str, Any],
        criteria: MetadataFilterCriteria,
    ) -> bool:
        """
        Validate if document metadata matches filter criteria (client-side).

        Used when ChromaDB where clause doesn't support all field types.

        Args:
            metadata: Document metadata
            criteria: Filter criteria

        Returns:
            True if metadata matches all criteria
        """
        # Document type
        if criteria.document_type:
            if metadata.get("document_type") != criteria.document_type:
                return False
        elif criteria.document_types:
            if metadata.get("document_type") not in criteria.document_types:
                return False

        # Date range
        if criteria.date_range:
            doc_date = metadata.get("document_date")
            if doc_date:
                if criteria.date_range.start_date:
                    if doc_date < criteria.date_range.start_date:
                        return False
                if criteria.date_range.end_date:
                    if doc_date > criteria.date_range.end_date:
                        return False

        # Author
        if criteria.author:
            if metadata.get("author") != criteria.author:
                return False
        elif criteria.authors:
            if metadata.get("author") not in criteria.authors:
                return False

        # Department
        if criteria.department:
            if metadata.get("department") != criteria.department:
                return False
        elif criteria.departments:
            if metadata.get("department") not in criteria.departments:
                return False

        # Custom fields
        for field_name, field_value in criteria.custom_fields.items():
            meta_value = metadata.get(field_name)
            if isinstance(field_value, list):
                if meta_value not in field_value:
                    return False
            else:
                if meta_value != field_value:
                    return False

        return True

    def apply_filters(
        self,
        chunks: List[Dict[str, Any]],
        criteria: MetadataFilterCriteria,
    ) -> tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        Apply filter criteria to retrieved chunks (client-side filtering).

        Used when server-side filtering isn't fully supported or as verification.

        Args:
            chunks: Retrieved document chunks
            criteria: Filter criteria

        Returns:
            (filtered_chunks, filter_stats)
        """
        if criteria.is_empty():
            return chunks, {"original_count": len(chunks), "filtered_count": len(chunks)}

        filtered = []
        for chunk in chunks:
            metadata = chunk.get("metadata", {})
            if self.validate_metadata_fields(metadata, criteria):
                filtered.append(chunk)

        stats = {
            "original_count": len(chunks),
            "filtered_count": len(filtered),
            "filtered_out": len(chunks) - len(filtered),
            "filter_ratio": len(filtered) / len(chunks) if chunks else 0.0,
        }

        logger.info(
            f"Applied filters: {len(chunks)} → {len(filtered)} "
            f"({stats['filter_ratio']:.0%} remaining)"
        )

        return filtered, stats

    def get_applied_filters_description(self, criteria: MetadataFilterCriteria) -> List[str]:
        """
        Get human-readable description of applied filters.

        Args:
            criteria: Filter criteria

        Returns:
            List of filter descriptions
        """
        descriptions = []

        if criteria.document_type:
            descriptions.append(f"Document Type: {criteria.document_type}")
        elif criteria.document_types:
            descriptions.append(f"Document Types: {', '.join(criteria.document_types)}")

        if criteria.date_range:
            if criteria.date_range.start_date and criteria.date_range.end_date:
                descriptions.append(
                    f"Date Range: {criteria.date_range.start_date} to {criteria.date_range.end_date}"
                )
            elif criteria.date_range.start_date:
                descriptions.append(f"From Date: {criteria.date_range.start_date}")
            elif criteria.date_range.end_date:
                descriptions.append(f"Until Date: {criteria.date_range.end_date}")

        if criteria.author:
            descriptions.append(f"Author: {criteria.author}")
        elif criteria.authors:
            descriptions.append(f"Authors: {', '.join(criteria.authors)}")

        if criteria.department:
            descriptions.append(f"Department: {criteria.department}")
        elif criteria.departments:
            descriptions.append(f"Departments: {', '.join(criteria.departments)}")

        for field_name, field_value in criteria.custom_fields.items():
            if isinstance(field_value, list):
                descriptions.append(f"{field_name}: {', '.join(str(v) for v in field_value)}")
            else:
                descriptions.append(f"{field_name}: {field_value}")

        return descriptions


async def apply_metadata_filter(
    chunks: List[Dict[str, Any]],
    criteria: Optional[MetadataFilterCriteria],
) -> tuple[List[Dict[str, Any]], Dict[str, Any], List[str]]:
    """
    Convenience function to apply metadata filters to chunks.

    Args:
        chunks: Retrieved document chunks
        criteria: Filter criteria (optional)

    Returns:
        (filtered_chunks, filter_stats, filter_descriptions)
    """
    if not criteria:
        return chunks, {}, []

    is_valid, error = criteria.validate()
    if not is_valid:
        logger.error(f"Invalid filter criteria: {error}")
        return chunks, {"error": error}, []

    filter_obj = MetadataFilter()
    filtered_chunks, stats = filter_obj.apply_filters(chunks, criteria)
    descriptions = filter_obj.get_applied_filters_description(criteria)

    return filtered_chunks, stats, descriptions
