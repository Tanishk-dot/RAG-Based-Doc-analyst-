"""
Citation generation module for RAG responses.

Maps generated text statements back to source documents with:
- Document name
- Page number
- Chunk ID

Features:
- Automatic statement-to-source mapping
- Multiple citations per statement
- Confidence scoring for citations
- Citation formatting
- Citation deduplication
"""

import asyncio
import re
import logging
from typing import List, Dict, Any, Tuple, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime

try:
    from sentence_transformers import CrossEncoder
except ImportError:
    CrossEncoder = None

logger = logging.getLogger(__name__)


# ============= Data Models =============


@dataclass
class Citation:
    """Individual citation reference."""

    document_name: str
    page_number: int
    chunk_id: str
    text_excerpt: str
    relevance_score: float
    sequence_num: int

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)

    def to_markdown(self) -> str:
        """Format as markdown citation."""
        return (
            f"[{self.sequence_num}] {self.document_name} "
            f"(p.{self.page_number}, {self.chunk_id}) - "
            f"{self.text_excerpt}"
        )

    def to_apa(self) -> str:
        """Format as APA citation."""
        return (
            f"(Source: {self.document_name}, p.{self.page_number}, "
            f"ID: {self.chunk_id})"
        )


@dataclass
class CitedStatement:
    """A statement with its citations."""

    statement_text: str
    citations: List[Citation] = field(default_factory=list)
    confidence: float = 0.0
    statement_index: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "statement_text": self.statement_text,
            "citations": [c.to_dict() for c in self.citations],
            "confidence": self.confidence,
            "statement_index": self.statement_index,
        }


@dataclass
class CitationResult:
    """Complete citation result for a response."""

    response_text: str
    cited_statements: List[CitedStatement] = field(default_factory=list)
    total_citations: int = 0
    unique_sources: int = 0
    generation_time_ms: float = 0.0
    success: bool = True
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "response_text": self.response_text,
            "cited_statements": [s.to_dict() for s in self.cited_statements],
            "total_citations": self.total_citations,
            "unique_sources": self.unique_sources,
            "generation_time_ms": self.generation_time_ms,
            "success": self.success,
            "error": self.error,
        }


# ============= Citation Generator =============


class StatementCitationGenerator:
    """
    Maps generated statements to source documents.

    Uses semantic similarity to match statements to source chunks,
    then extracts citation metadata (document, page, chunk ID).
    """

    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-12-v2"):
        """
        Initialize citation generator.

        Args:
            model_name: CrossEncoder model for relevance scoring
        """
        self.model_name = model_name
        self.model = None
        self.executor = None

    async def _load_model(self):
        """Load CrossEncoder model asynchronously."""
        if self.model is not None:
            return

        loop = asyncio.get_event_loop()

        def _load():
            if CrossEncoder is None:
                raise ImportError(
                    "sentence-transformers required. "
                    "Install with: pip install sentence-transformers"
                )
            return CrossEncoder(self.model_name)

        self.model = await loop.run_in_executor(None, _load)
        logger.info(f"Citation generator model loaded: {self.model_name}")

    async def _score_statement_relevance(
        self,
        statement: str,
        source_chunks: List[Dict[str, Any]],
    ) -> List[Tuple[int, float]]:
        """
        Score relevance of statement to each source chunk.

        Args:
            statement: Generated statement
            source_chunks: Available source documents

        Returns:
            List of (chunk_index, relevance_score) tuples, sorted by score
        """
        await self._load_model()

        if not source_chunks:
            return []

        # Prepare pairs: (statement, chunk_text)
        pairs = [
            (statement, chunk.get("text", "")) for chunk in source_chunks
        ]

        # Score pairs
        loop = asyncio.get_event_loop()
        scores = await loop.run_in_executor(
            None,
            lambda: self.model.predict(pairs),
        )

        # Return sorted by relevance (highest first)
        relevance = [
            (i, float(score))
            for i, score in enumerate(scores)
        ]
        relevance.sort(key=lambda x: x[1], reverse=True)

        return relevance

    async def generate_citations(
        self,
        response_text: str,
        source_chunks: List[Dict[str, Any]],
        max_citations_per_statement: int = 3,
        confidence_threshold: float = 0.3,
    ) -> CitationResult:
        """
        Generate citations for response statements.

        Args:
            response_text: LLM-generated response
            source_chunks: Source documents with metadata
            max_citations_per_statement: Max citations per statement
            confidence_threshold: Minimum relevance score (0.0-1.0)

        Returns:
            CitationResult with cited statements
        """
        import time

        start_time = time.time()

        try:
            if not response_text or not source_chunks:
                return CitationResult(
                    response_text=response_text,
                    cited_statements=[],
                    total_citations=0,
                    unique_sources=0,
                    generation_time_ms=(time.time() - start_time) * 1000,
                    success=True,
                )

            # Split response into sentences
            statements = self._split_into_statements(response_text)
            cited_statements = []

            # Process each statement
            for idx, statement in enumerate(statements, 1):
                if not statement.strip():
                    continue

                # Score relevance to source chunks
                relevance_scores = await self._score_statement_relevance(
                    statement,
                    source_chunks,
                )

                # Extract top citations
                citations = []
                for rank, (chunk_idx, score) in enumerate(
                    relevance_scores[:max_citations_per_statement],
                    1,
                ):
                    if score < confidence_threshold:
                        break

                    chunk = source_chunks[chunk_idx]
                    citation = Citation(
                        document_name=chunk.get("source_file", "Unknown"),
                        page_number=chunk.get("page_number", 0),
                        chunk_id=chunk.get("chunk_id", "unknown"),
                        text_excerpt=chunk.get("text", "")[:100],
                        relevance_score=score,
                        sequence_num=rank,
                    )
                    citations.append(citation)

                # Create cited statement
                cited_stmt = CitedStatement(
                    statement_text=statement,
                    citations=citations,
                    confidence=max(
                        (s for _, s in relevance_scores[:1]),
                        default=0.0,
                    ),
                    statement_index=idx,
                )
                cited_statements.append(cited_stmt)

            # Calculate unique sources
            unique_sources = len({
                (c.document_name, c.chunk_id)
                for stmt in cited_statements
                for c in stmt.citations
            })

            # Total citations
            total_citations = sum(
                len(stmt.citations) for stmt in cited_statements
            )

            generation_time = (time.time() - start_time) * 1000

            return CitationResult(
                response_text=response_text,
                cited_statements=cited_statements,
                total_citations=total_citations,
                unique_sources=unique_sources,
                generation_time_ms=generation_time,
                success=True,
            )

        except Exception as e:
            logger.error(f"Citation generation error: {str(e)}")
            return CitationResult(
                response_text=response_text,
                cited_statements=[],
                total_citations=0,
                unique_sources=0,
                generation_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error=str(e),
            )

    def _split_into_statements(self, text: str) -> List[str]:
        """
        Split response into sentences/statements.

        Args:
            text: Response text

        Returns:
            List of statements
        """
        # Split by common sentence endings
        sentences = re.split(
            r'(?<=[.!?])\s+',
            text.strip(),
        )

        # Filter out empty statements
        statements = [s.strip() for s in sentences if s.strip()]

        return statements

    async def generate_formatted_response(
        self,
        response_text: str,
        source_chunks: List[Dict[str, Any]],
        format_type: str = "markdown",
    ) -> str:
        """
        Generate formatted response with embedded citations.

        Args:
            response_text: LLM response
            source_chunks: Source documents
            format_type: Format ("markdown", "apa", "plain")

        Returns:
            Formatted response with citations
        """
        citation_result = await self.generate_citations(
            response_text=response_text,
            source_chunks=source_chunks,
        )

        if not citation_result.success or not citation_result.cited_statements:
            return response_text

        if format_type == "markdown":
            return self._format_markdown_citations(citation_result)
        elif format_type == "apa":
            return self._format_apa_citations(citation_result)
        else:
            return self._format_plain_citations(citation_result)

    def _format_markdown_citations(
        self,
        result: CitationResult,
    ) -> str:
        """Format response with markdown citations."""
        lines = [result.response_text, "\n## Citations\n"]

        citation_map: Dict[Tuple[str, str], int] = {}
        citation_index = 1

        for stmt in result.cited_statements:
            for citation in stmt.citations:
                key = (citation.document_name, citation.chunk_id)
                if key not in citation_map:
                    citation_map[key] = citation_index
                    lines.append(
                        f"[{citation_index}] "
                        f"**{citation.document_name}** "
                        f"(p.{citation.page_number}, {citation.chunk_id})"
                    )
                    lines.append(f"    > {citation.text_excerpt}\n")
                    citation_index += 1

        return "\n".join(lines)

    def _format_apa_citations(self, result: CitationResult) -> str:
        """Format response with APA citations."""
        lines = [result.response_text, "\n## References\n"]

        unique_citations = {}
        for stmt in result.cited_statements:
            for citation in stmt.citations:
                key = citation.chunk_id
                if key not in unique_citations:
                    unique_citations[key] = citation

        for i, citation in enumerate(unique_citations.values(), 1):
            lines.append(
                f"{i}. {citation.document_name}, p.{citation.page_number} "
                f"(ID: {citation.chunk_id})"
            )

        return "\n".join(lines)

    def _format_plain_citations(self, result: CitationResult) -> str:
        """Format response with plain text citations."""
        lines = [result.response_text]

        if result.cited_statements:
            lines.append("\n--- Citation Information ---")
            for stmt in result.cited_statements:
                if stmt.citations:
                    for cite in stmt.citations:
                        lines.append(
                            f"Source: {cite.document_name} "
                            f"(page {cite.page_number}, {cite.chunk_id})"
                        )

        return "\n".join(lines)


# ============= Convenience Functions =============


async def generate_cited_response(
    response_text: str,
    source_chunks: List[Dict[str, Any]],
) -> CitationResult:
    """
    Generate citations for a response (convenience function).

    Args:
        response_text: LLM response
        source_chunks: Source documents

    Returns:
        CitationResult with citations
    """
    generator = StatementCitationGenerator()
    return await generator.generate_citations(
        response_text=response_text,
        source_chunks=source_chunks,
    )


async def format_response_with_citations(
    response_text: str,
    source_chunks: List[Dict[str, Any]],
    format_type: str = "markdown",
) -> str:
    """
    Format response with embedded citations.

    Args:
        response_text: LLM response
        source_chunks: Source documents
        format_type: Citation format

    Returns:
        Formatted response text
    """
    generator = StatementCitationGenerator()
    return await generator.generate_formatted_response(
        response_text=response_text,
        source_chunks=source_chunks,
        format_type=format_type,
    )
