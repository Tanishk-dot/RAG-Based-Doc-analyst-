"""
Citation generation examples.

Demonstrates:
1. Basic citation generation
2. Multi-citation statements
3. Citation format options
4. Citation confidence analysis
5. Batch citation generation
6. Citation deduplication
7. Advanced citation scenarios
"""

import asyncio
import json
from typing import List, Dict, Any


async def example_basic_citation_generation():
    """
    Example 1: Generate citations for a single response.

    Demonstrates:
    - Mapping statements to source documents
    - Extracting document name, page number, chunk ID
    - Creating structured citation metadata
    """
    from app.retrieval.citation_generator import StatementCitationGenerator

    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Citation Generation")
    print("="*70)

    generator = StatementCitationGenerator()

    response_text = (
        "Machine learning is a subset of artificial intelligence that focuses on "
        "enabling computers to learn from data. Deep learning uses neural networks "
        "with multiple layers to process information."
    )

    # Simulate source chunks
    source_chunks = [
        {
            "chunk_id": "ml_guide_001",
            "source_file": "machine_learning_guide.pdf",
            "page_number": 12,
            "text": "Machine learning is a computational approach that enables computers to learn patterns from data without explicit programming.",
            "metadata": {"section": "Introduction"}
        },
        {
            "chunk_id": "ai_overview_005",
            "source_file": "artificial_intelligence_overview.pdf",
            "page_number": 8,
            "text": "Artificial intelligence encompasses all techniques that allow machines to simulate intelligent behavior.",
            "metadata": {"section": "AI Basics"}
        },
        {
            "chunk_id": "dl_research_042",
            "source_file": "deep_learning_research.pdf",
            "page_number": 45,
            "text": "Deep learning uses neural networks with multiple layers (hence 'deep') to learn hierarchical representations of data.",
            "metadata": {"section": "Deep Learning Methods"}
        },
    ]

    print(f"\nResponse:\n{response_text}\n")

    result = await generator.generate_citations(
        response_text=response_text,
        source_chunks=source_chunks,
        max_citations_per_statement=2,
    )

    print(f"Generation Time: {result.generation_time_ms:.2f}ms")
    print(f"Cited Statements: {len(result.cited_statements)}")
    print(f"Total Citations: {result.total_citations}")
    print(f"Unique Sources: {result.unique_sources}\n")

    for stmt in result.cited_statements:
        print(f"Statement {stmt.statement_index}:")
        print(f"  Text: {stmt.statement_text}")
        print(f"  Confidence: {stmt.confidence:.2%}")
        print(f"  Citations:")
        for cite in stmt.citations:
            print(
                f"    [{cite.sequence_num}] {cite.document_name} "
                f"(p.{cite.page_number}, {cite.chunk_id})"
            )
            print(f"        Relevance: {cite.relevance_score:.2%}")
        print()


async def example_multi_citation_statements():
    """
    Example 2: Statements with multiple citations.

    Demonstrates:
    - How statements can have multiple supporting sources
    - Citation ranking by relevance
    - Citation count variation per statement
    """
    from app.retrieval.citation_generator import StatementCitationGenerator

    print("\n" + "="*70)
    print("EXAMPLE 2: Multi-Citation Statements")
    print("="*70)

    generator = StatementCitationGenerator()

    response_text = (
        "Python is a popular programming language for data science and machine learning. "
        "It has rich libraries like NumPy, Pandas, and scikit-learn. "
        "Python's simplicity makes it ideal for rapid prototyping."
    )

    source_chunks = [
        {
            "chunk_id": "python_001",
            "source_file": "python_guide.md",
            "page_number": 1,
            "text": "Python is a high-level, interpreted programming language known for its simplicity and readability.",
        },
        {
            "chunk_id": "python_ds_001",
            "source_file": "python_for_data_science.pdf",
            "page_number": 10,
            "text": "Python has become the de facto standard for data science, with libraries like NumPy, Pandas, and scikit-learn.",
        },
        {
            "chunk_id": "ml_tools_003",
            "source_file": "machine_learning_tools.pdf",
            "page_number": 25,
            "text": "scikit-learn provides a comprehensive suite of machine learning algorithms and utilities.",
        },
        {
            "chunk_id": "python_advantages_002",
            "source_file": "why_python.pdf",
            "page_number": 5,
            "text": "Python enables rapid prototyping due to its dynamic typing and concise syntax.",
        },
    ]

    print(f"\nResponse:\n{response_text}\n")

    result = await generator.generate_citations(
        response_text=response_text,
        source_chunks=source_chunks,
        max_citations_per_statement=3,
        confidence_threshold=0.2,
    )

    print("Citation Distribution:\n")

    for stmt in result.cited_statements:
        print(f"Statement {stmt.statement_index}: {len(stmt.citations)} citations")
        print(f"  Text: \"{stmt.statement_text[:60]}...\"")

        for i, cite in enumerate(stmt.citations, 1):
            bar = "█" * int(cite.relevance_score * 20) + "░" * (20 - int(cite.relevance_score * 20))
            print(
                f"    [{i}] {cite.document_name} (p.{cite.page_number}) "
                f"[{bar}] {cite.relevance_score:.0%}"
            )
        print()


async def example_citation_format_options():
    """
    Example 3: Different citation formatting options.

    Demonstrates:
    - Markdown format with citations
    - APA format
    - Plain text format
    """
    from app.retrieval.citation_generator import StatementCitationGenerator

    print("\n" + "="*70)
    print("EXAMPLE 3: Citation Format Options")
    print("="*70)

    generator = StatementCitationGenerator()

    response_text = (
        "Quantum computing uses quantum bits (qubits) instead of classical bits. "
        "Qubits can exist in superposition, allowing parallel computation."
    )

    source_chunks = [
        {
            "chunk_id": "quantum_001",
            "source_file": "quantum_computing_basics.pdf",
            "page_number": 15,
            "text": "Quantum computers use quantum bits (qubits) that can be in a superposition of 0 and 1 simultaneously.",
        },
        {
            "chunk_id": "quantum_superposition",
            "source_file": "quantum_principles.pdf",
            "page_number": 8,
            "text": "Superposition is a fundamental principle in quantum mechanics that enables qubits to be in multiple states.",
        },
    ]

    # Generate citations
    result = await generator.generate_citations(
        response_text=response_text,
        source_chunks=source_chunks,
    )

    # Test different formats
    formats = ["markdown", "apa", "plain"]

    for format_type in formats:
        print(f"\n--- {format_type.upper()} Format ---\n")

        formatted = await generator.generate_formatted_response(
            response_text=response_text,
            source_chunks=source_chunks,
            format_type=format_type,
        )

        print(formatted)


async def example_citation_confidence_analysis():
    """
    Example 4: Analyze citation confidence scores.

    Demonstrates:
    - Confidence scoring for citation relevance
    - Identifying high-confidence vs low-confidence citations
    - Threshold filtering
    """
    from app.retrieval.citation_generator import StatementCitationGenerator

    print("\n" + "="*70)
    print("EXAMPLE 4: Citation Confidence Analysis")
    print("="*70)

    generator = StatementCitationGenerator()

    response_text = (
        "Climate change is caused by greenhouse gas emissions. "
        "Rising temperatures affect weather patterns globally."
    )

    source_chunks = [
        {
            "chunk_id": "climate_001",
            "source_file": "climate_science_report.pdf",
            "page_number": 23,
            "text": "Anthropogenic greenhouse gas emissions are the primary driver of observed climate change.",
        },
        {
            "chunk_id": "climate_effects_002",
            "source_file": "climate_impacts.pdf",
            "page_number": 45,
            "text": "Rising global temperatures alter precipitation patterns and weather systems.",
        },
    ]

    result = await generator.generate_citations(
        response_text=response_text,
        source_chunks=source_chunks,
        confidence_threshold=0.0,  # Include all
    )

    print("\nConfidence Score Analysis:\n")

    # Categorize by confidence
    high_conf = []
    med_conf = []
    low_conf = []

    for stmt in result.cited_statements:
        for cite in stmt.citations:
            if cite.relevance_score >= 0.7:
                high_conf.append(cite)
            elif cite.relevance_score >= 0.4:
                med_conf.append(cite)
            else:
                low_conf.append(cite)

    print(f"High Confidence (≥0.7):  {len(high_conf)} citations")
    for cite in high_conf:
        print(f"  • {cite.document_name}: {cite.relevance_score:.0%}")

    print(f"\nMedium Confidence (0.4-0.7): {len(med_conf)} citations")
    for cite in med_conf:
        print(f"  • {cite.document_name}: {cite.relevance_score:.0%}")

    print(f"\nLow Confidence (<0.4):  {len(low_conf)} citations")
    for cite in low_conf:
        print(f"  • {cite.document_name}: {cite.relevance_score:.0%}")


async def example_batch_citation_generation():
    """
    Example 5: Generate citations for multiple responses.

    Demonstrates:
    - Processing multiple responses
    - Batch statistics
    - Citation patterns across responses
    """
    from app.retrieval.citation_generator import StatementCitationGenerator

    print("\n" + "="*70)
    print("EXAMPLE 5: Batch Citation Generation")
    print("="*70)

    generator = StatementCitationGenerator()

    responses = [
        "Photosynthesis is the process by which plants convert light into chemical energy.",
        "DNA contains the genetic instructions for life using four nucleotide bases.",
        "The water cycle involves evaporation, condensation, and precipitation.",
    ]

    source_chunks = [
        {
            "chunk_id": "photo_001",
            "source_file": "biology_basics.pdf",
            "page_number": 10,
            "text": "Photosynthesis uses light energy to convert carbon dioxide and water into glucose.",
        },
        {
            "chunk_id": "dna_001",
            "source_file": "molecular_biology.pdf",
            "page_number": 35,
            "text": "DNA is composed of four nucleotide bases: adenine, thymine, guanine, and cytosine.",
        },
        {
            "chunk_id": "water_cycle_001",
            "source_file": "earth_science.pdf",
            "page_number": 50,
            "text": "The water cycle describes the continuous movement of water through evaporation and precipitation.",
        },
    ]

    print(f"\nProcessing {len(responses)} responses...\n")

    results = []
    total_citations = 0
    total_statements = 0

    for i, response in enumerate(responses, 1):
        result = await generator.generate_citations(
            response_text=response,
            source_chunks=source_chunks,
        )

        results.append(result)
        total_citations += result.total_citations
        total_statements += len(result.cited_statements)

        print(f"[{i}] Citations: {result.total_citations}, Statements: {len(result.cited_statements)}")
        print(f"    Response: \"{response[:50]}...\"")

    print(f"\n--- Batch Summary ---")
    print(f"Total Responses:  {len(responses)}")
    print(f"Total Statements: {total_statements}")
    print(f"Total Citations:  {total_citations}")
    print(f"Avg Citations/Response: {total_citations/len(responses):.1f}")


async def example_citation_deduplication():
    """
    Example 6: Citation deduplication and consolidation.

    Demonstrates:
    - Identifying duplicate citations across statements
    - Consolidating to unique sources
    - Creating master citation list
    """
    from app.retrieval.citation_generator import StatementCitationGenerator

    print("\n" + "="*70)
    print("EXAMPLE 6: Citation Deduplication")
    print("="*70)

    generator = StatementCitationGenerator()

    response_text = (
        "The internet connects computers globally. "
        "TCP/IP is the fundamental protocol suite. "
        "Both IPv4 and IPv6 are used for addressing."
    )

    source_chunks = [
        {
            "chunk_id": "internet_001",
            "source_file": "internet_guide.pdf",
            "page_number": 5,
            "text": "The internet is a global system of interconnected computers.",
        },
        {
            "chunk_id": "tcp_ip_001",
            "source_file": "networking_protocols.pdf",
            "page_number": 20,
            "text": "TCP/IP is the foundational protocol suite enabling internet communication.",
        },
        {
            "chunk_id": "ip_addressing",
            "source_file": "networking_protocols.pdf",
            "page_number": 25,
            "text": "IPv4 and IPv6 are the two versions of the Internet Protocol used for addressing.",
        },
    ]

    result = await generator.generate_citations(
        response_text=response_text,
        source_chunks=source_chunks,
    )

    print(f"\nResponse:\n{response_text}\n")

    # Deduplicate citations
    unique_citations = {}
    for stmt in result.cited_statements:
        for cite in stmt.citations:
            key = (cite.document_name, cite.chunk_id)
            if key not in unique_citations:
                unique_citations[key] = cite

    print(f"Total Citations (with duplicates): {result.total_citations}")
    print(f"Unique Citations: {len(unique_citations)}")
    print(f"Deduplication Rate: {(1 - len(unique_citations)/result.total_citations)*100:.0f}%\n")

    print("Master Citation List:")
    for i, (key, cite) in enumerate(unique_citations.items(), 1):
        print(f"  [{i}] {cite.document_name} (p.{cite.page_number}, {cite.chunk_id})")
        print(f"       Score: {cite.relevance_score:.0%}")


async def example_advanced_citation_scenarios():
    """
    Example 7: Advanced citation scenarios.

    Demonstrates:
    - Multi-document responses
    - Cross-referencing
    - Complex citation patterns
    """
    from app.retrieval.citation_generator import StatementCitationGenerator

    print("\n" + "="*70)
    print("EXAMPLE 7: Advanced Citation Scenarios")
    print("="*70)

    generator = StatementCitationGenerator()

    response_text = (
        "The transition from renewable energy to traditional energy sources involves "
        "significant infrastructure changes. Solar power and wind energy complement "
        "each other geographically and seasonally. Grid modernization is essential "
        "for integrating distributed renewable sources."
    )

    source_chunks = [
        {
            "chunk_id": "renewable_001",
            "source_file": "renewable_energy_transition.pdf",
            "page_number": 10,
            "text": "Transitioning to renewable energy requires substantial infrastructure investment and grid modernization.",
        },
        {
            "chunk_id": "solar_wind_001",
            "source_file": "renewable_resources.pdf",
            "page_number": 35,
            "text": "Solar and wind resources exhibit complementary patterns across different geographic regions and seasons.",
        },
        {
            "chunk_id": "grid_modernization",
            "source_file": "smart_grid_technology.pdf",
            "page_number": 50,
            "text": "Modern power grids must support distributed energy resources and demand-side management.",
        },
    ]

    result = await generator.generate_citations(
        response_text=response_text,
        source_chunks=source_chunks,
        max_citations_per_statement=3,
    )

    print(f"\nResponse Length: {len(response_text)} characters")
    print(f"Number of Statements: {len(result.cited_statements)}")
    print(f"Average Citations/Statement: {result.total_citations / len(result.cited_statements):.1f}\n")

    # Create a citation map showing which sources support which ideas
    print("Citation Network Map:\n")

    for stmt in result.cited_statements:
        print(f"Statement {stmt.statement_index}:")
        print(f"  \"{stmt.statement_text}\"")
        print(f"  Supported by:")
        for cite in stmt.citations:
            print(f"    • {cite.document_name} (confidence: {cite.relevance_score:.0%})")
        print()

    # Show source importance
    print("Source Importance (by citation frequency):")
    source_freq = {}
    for stmt in result.cited_statements:
        for cite in stmt.citations:
            key = cite.document_name
            source_freq[key] = source_freq.get(key, 0) + 1

    for source, count in sorted(source_freq.items(), key=lambda x: x[1], reverse=True):
        print(f"  {source}: {count} citations")


CITATION_EXPLANATION = """
CITATION GENERATION SYSTEM
==========================

Overview
--------
The citation generation system maps generated statements back to source documents,
ensuring every claim is backed by a source with document name, page number, and chunk ID.

Key Components
--------------

1. StatementCitationGenerator
   - Uses CrossEncoder model for relevance scoring
   - Splits response into statements/sentences
   - Maps each statement to relevant source chunks
   - Tracks citation confidence (0.0-1.0)

2. Citation Data Structure
   Each citation includes:
   - document_name: Source file name (e.g., "research_paper.pdf")
   - page_number: Page in document (0 if N/A)
   - chunk_id: Unique chunk identifier in system
   - text_excerpt: Brief excerpt from source
   - relevance_score: How well chunk supports statement
   - sequence_num: Citation numbering

3. CitedStatement
   - statement_text: The actual generated text
   - citations: List of supporting sources
   - confidence: Overall statement confidence
   - statement_index: Position in response

How It Works
-----------

Step 1: Statement Extraction
  Input: "Machine learning is AI. Deep learning uses neural networks."
  Split by sentence boundaries:
    Statement 1: "Machine learning is AI."
    Statement 2: "Deep learning uses neural networks."

Step 2: Relevance Scoring
  For each statement, score against all source chunks:
    Statement 1 vs Chunk A (ML intro): 0.92
    Statement 1 vs Chunk B (DL paper): 0.45
    Statement 1 vs Chunk C (AI history): 0.78

Step 3: Citation Selection
  Keep top N citations above confidence threshold:
    Statement 1 Citations:
      [1] ml_guide.pdf p.5 (score: 0.92)
      [2] ai_history.pdf p.10 (score: 0.78)

Step 4: Formatting
  Generate formatted output with citations:
    Markdown:  [1] ml_guide.pdf (p.5, ml_intro_001)
    APA:       (ml_guide.pdf, p.5, ID: ml_intro_001)
    Plain:     Source: ml_guide.pdf (page 5, ml_intro_001)

API Endpoints
-----------

POST /api/v1/citations/generate
  Generate citations for response
  
  Request:
    {
      "response_text": "Generated answer text...",
      "source_chunks": [
        {
          "chunk_id": "doc1_chunk5",
          "source_file": "document.pdf",
          "page_number": 12,
          "text": "Source text..."
        }
      ],
      "max_citations_per_statement": 3,
      "confidence_threshold": 0.3
    }
  
  Response:
    {
      "success": true,
      "cited_statements": [
        {
          "statement_text": "...",
          "citations": [
            {
              "document_name": "document.pdf",
              "page_number": 12,
              "chunk_id": "doc1_chunk5",
              "relevance_score": 0.92,
              "sequence_num": 1
            }
          ],
          "confidence": 0.92
        }
      ],
      "total_citations": 5,
      "unique_sources": 3
    }

POST /api/v1/citations/format
  Format response with embedded citations
  
  Request:
    {
      "response_text": "...",
      "source_chunks": [...],
      "format_type": "markdown"  # or "apa" or "plain"
    }
  
  Response:
    {
      "success": true,
      "formatted_text": "...\n\n## Citations\n[1] document.pdf (p.12, chunk_id) ...",
      "format_type": "markdown"
    }

Citation Formats
---------------

MARKDOWN Format:
  Machine learning is a subset of AI[1].
  
  ## Citations
  [1] **ml_guide.pdf** (p.5, ml_intro_001)
      > "Machine learning is a computational approach..."

APA Format:
  Machine learning is a subset of AI (ml_guide.pdf, p.5, ID: ml_intro_001).

PLAIN Format:
  Machine learning is a subset of AI.
  
  --- Citation Information ---
  Source: ml_guide.pdf (page 5, ml_intro_001)

Configuration
-----------

max_citations_per_statement: int
  - Default: 3
  - Maximum citations shown per statement
  - Higher values = more comprehensive but verbose

confidence_threshold: float
  - Default: 0.3
  - Range: 0.0-1.0
  - Only show citations with score >= threshold
  - Higher values = only strongest citations

Confidence Scoring
-----------

0.0-0.3: Low confidence
  - Weak connection to statement
  - May not be included in final output

0.3-0.7: Medium confidence
  - Reasonable connection
  - Usually included if space permits

0.7-1.0: High confidence
  - Strong semantic match
  - Always included

Integration with RAG Pipeline
-----------

Step 1: Query Router
  → Classify query type

Step 2: Hybrid Retrieval
  → Retrieve top-K documents

Step 3: Reranking
  → Reorder by relevance

Step 4: LLM Generation
  → Generate answer text

Step 5: Citation Generation ← YOU ARE HERE
  → Map statements to sources
  → Extract metadata
  → Format citations

Step 6: Response
  → Answer + Citations + Metadata

Benefits
-------

1. Transparency: Readers know where information comes from
2. Verification: Claims can be checked against sources
3. Credibility: Well-cited responses inspire trust
4. Accountability: System is traceable and auditable
5. Compliance: Meets requirements for citations in academic/legal contexts

Example Workflow
---------------

Response: "Python is used for machine learning."

Citation Generation Process:
  1. Split: "Python is used for machine learning."
  2. Score chunks:
     - python_ml.pdf p.5: 0.95 ✓
     - programming.pdf p.10: 0.45
     - py_basics.pdf p.3: 0.52 ✓
  3. Select top 2:
     - [1] python_ml.pdf p.5 (0.95)
     - [2] py_basics.pdf p.3 (0.52)
  4. Format output

Output:
  "Python is used for machine learning[1][2]."
  
  Citations:
  [1] python_ml.pdf (p.5, chunk_ml_001)
  [2] py_basics.pdf (p.3, chunk_intro_002)

Advanced Features
----------------

1. Citation Deduplication
   - Same source cited multiple times → listed once
   - Reduces redundancy in master citation list

2. Cross-Reference Support
   - See which sources support specific claims
   - Identify commonly used sources

3. Confidence-Based Filtering
   - Include only high-confidence citations
   - Show all citations including weak ones

4. Multiple Format Support
   - Different citation styles for different contexts
   - Markdown for web, APA for academic, plain for text

Future Enhancements
------------------

1. Custom Citation Styles
   - Chicago, MLA, Harvard, etc.

2. Citation Clustering
   - Group citations by topic

3. Bibliographic Export
   - BibTeX, RIS, etc.

4. Citation Reasoning
   - Explain why citation was chosen

5. Multi-Language Support
   - Citations in multiple languages
"""

print(CITATION_EXPLANATION)


async def main():
    """Run all citation generation examples."""
    print("\n" + "="*70)
    print("CITATION GENERATION EXAMPLES")
    print("="*70)

    await example_basic_citation_generation()
    await example_multi_citation_statements()
    await example_citation_format_options()
    await example_citation_confidence_analysis()
    await example_batch_citation_generation()
    await example_citation_deduplication()
    await example_advanced_citation_scenarios()

    print("\n" + "="*70)
    print("CITATION GENERATION EXPLANATION")
    print("="*70)
    print(CITATION_EXPLANATION)


if __name__ == "__main__":
    asyncio.run(main())
