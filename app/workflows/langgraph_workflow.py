"""
LangGraph workflow for end-to-end RAG pipeline.

Implements a multi-stage workflow with typed graph states:
1. Query Router: Classify query and select retrieval strategy
2. Hybrid Retrieval: Retrieve documents with routed weights
3. Reranking: Rerank results for optimal ordering
4. LLM: Generate answer from top documents
5. Citation Generator: Create citations for answer

Architecture uses LangGraph for workflow orchestration with:
- TypedDict for state management
- Async node functions for each stage
- Conditional routing based on results
- Error handling and fallback logic
"""

import asyncio
import logging
from typing import TypedDict, List, Dict, Any, Optional, Annotated
from dataclasses import dataclass, field, asdict
from datetime import datetime
import json

try:
    from langgraph.graph import StateGraph, START, END
    from langgraph.types import Send
except ImportError:
    raise ImportError(
        "langgraph required. Install with: pip install langgraph"
    )

logger = logging.getLogger(__name__)


# ============= Typed State Definition =============

class WorkflowState(TypedDict, total=False):
    """Complete state for RAG pipeline workflow."""

    # Input
    query: str
    query_vector: List[float]
    top_k: int
    collection_name: str

    # Query Routing
    query_type: str
    strategy: str
    routing_confidence: float
    bm25_weight: float
    vector_weight: float
    routing_reasoning: str
    routing_time_ms: float

    # Retrieval
    retrieval_results: List[Dict[str, Any]]
    retrieval_count: int
    retrieval_time_ms: float
    vector_count: int
    keyword_count: int

    # Reranking
    reranked_results: List[Dict[str, Any]]
    reranked_count: int
    reranking_time_ms: float
    rerank_mode: str

    # LLM Response
    llm_response: str
    llm_time_ms: float
    llm_model: str

    # Citations
    citations: List[Dict[str, Any]]
    citation_time_ms: float

    # Metadata
    workflow_start_time: float
    workflow_end_time: float
    workflow_total_time_ms: float
    error: Optional[str]
    error_node: Optional[str]


# ============= Workflow Nodes =============


async def query_router_node(state: WorkflowState) -> WorkflowState:
    """
    Route query to determine optimal retrieval strategy.

    Args:
        state: Current workflow state

    Returns:
        Updated state with routing decision
    """
    try:
        import time
        from app.routing.query_router import QueryRouter

        node_start = time.time()

        router = QueryRouter()
        routing_decision = await router.route(state["query"])

        routing_time = (time.time() - node_start) * 1000

        return {
            **state,
            "query_type": routing_decision.query_type.value,
            "strategy": routing_decision.strategy.value,
            "routing_confidence": routing_decision.confidence,
            "bm25_weight": routing_decision.bm25_weight,
            "vector_weight": routing_decision.vector_weight,
            "routing_reasoning": routing_decision.reasoning,
            "routing_time_ms": routing_time,
        }

    except Exception as e:
        logger.error(f"Query router node error: {str(e)}")
        return {
            **state,
            "error": str(e),
            "error_node": "query_router",
        }


async def retrieval_node(state: WorkflowState) -> WorkflowState:
    """
    Perform hybrid retrieval with routed weights.

    Args:
        state: Current workflow state with routing decision

    Returns:
        Updated state with retrieval results
    """
    try:
        import time
        from app.retrieval.retriever import UnifiedRetriever

        node_start = time.time()

        retriever = UnifiedRetriever(
            collection_name=state.get("collection_name", "documents")
        )

        result = await retriever.retrieve_with_routing(
            query=state["query"],
            query_vector=state["query_vector"],
            top_k=state.get("top_k", 10),
            collection_name=state.get("collection_name"),
            enable_routing=False,  # Already routed above
            override_strategy=state["strategy"],
        )

        retrieval_time = (time.time() - node_start) * 1000

        # Format results
        formatted_results = [
            {
                "chunk_id": chunk.chunk_id,
                "text": chunk.text,
                "source_file": chunk.source_file,
                "page_number": chunk.page_number,
                "section": chunk.section,
                "metadata": chunk.metadata,
                "vector_score": chunk.vector_score,
                "keyword_score": chunk.keyword_score,
                "final_score": chunk.final_score,
                "rank": chunk.rank,
            }
            for chunk in result.chunks
        ]

        return {
            **state,
            "retrieval_results": formatted_results,
            "retrieval_count": result.retrieved_count,
            "retrieval_time_ms": retrieval_time,
            "vector_count": result.vector_count,
            "keyword_count": result.keyword_count,
        }

    except Exception as e:
        logger.error(f"Retrieval node error: {str(e)}")
        return {
            **state,
            "error": str(e),
            "error_node": "retrieval",
        }


async def reranking_node(state: WorkflowState) -> WorkflowState:
    """
    Rerank retrieval results for optimal ordering.

    Args:
        state: Current workflow state with retrieval results

    Returns:
        Updated state with reranked results
    """
    try:
        import time
        from app.retrieval.reranking import HybridReranker

        node_start = time.time()

        if not state.get("retrieval_results"):
            logger.warning("No retrieval results to rerank")
            return {
                **state,
                "reranked_results": [],
                "reranked_count": 0,
                "reranking_time_ms": 0,
                "rerank_mode": "none",
            }

        reranker = HybridReranker()

        # Prepare documents for reranking
        docs = [
            {
                "chunk_id": doc["chunk_id"],
                "text": doc["text"],
                "source_file": doc["source_file"],
                "metadata": doc["metadata"],
                "rank": doc["rank"],
                "final_score": doc["final_score"],
            }
            for doc in state["retrieval_results"]
        ]

        # Rerank
        result = await reranker.rerank(
            query=state["query"],
            documents=docs,
            top_n=min(5, len(docs)),  # Keep top 5 after reranking
            mode="auto",
        )

        reranking_time = (time.time() - node_start) * 1000

        # Format reranked results
        reranked_docs = []
        if result.success:
            for i, doc in enumerate(result.documents, 1):
                reranked_docs.append({
                    **doc,
                    "rerank_score": doc.get("rerank_score", 0.0),
                    "rerank_rank": i,
                })

        return {
            **state,
            "reranked_results": reranked_docs,
            "reranked_count": len(reranked_docs),
            "reranking_time_ms": reranking_time,
            "rerank_mode": result.mode,
        }

    except Exception as e:
        logger.error(f"Reranking node error: {str(e)}")
        return {
            **state,
            "error": str(e),
            "error_node": "reranking",
        }


async def llm_node(state: WorkflowState) -> WorkflowState:
    """
    Generate answer using LLM with retrieved documents.

    Args:
        state: Current workflow state with reranked results

    Returns:
        Updated state with LLM response
    """
    try:
        import time

        node_start = time.time()

        if not state.get("reranked_results"):
            logger.warning("No documents for LLM")
            return {
                **state,
                "llm_response": "No relevant documents found.",
                "llm_time_ms": 0,
                "llm_model": "none",
            }

        # Format context from documents
        context_docs = "\n\n".join([
            f"[{i}] {doc['text'][:300]}... (Source: {doc['source_file']})"
            for i, doc in enumerate(state["reranked_results"], 1)
        ])

        # Simulate LLM response
        # In production, use actual LLM (OpenAI, Anthropic, etc.)
        llm_response = await simulate_llm_call(
            query=state["query"],
            context=context_docs,
            model="mock-llm",
        )

        llm_time = (time.time() - node_start) * 1000

        return {
            **state,
            "llm_response": llm_response,
            "llm_time_ms": llm_time,
            "llm_model": "mock-llm",
        }

    except Exception as e:
        logger.error(f"LLM node error: {str(e)}")
        return {
            **state,
            "error": str(e),
            "error_node": "llm",
        }


async def citation_generator_node(state: WorkflowState) -> WorkflowState:
    """
    Generate citations for the LLM response.

    Args:
        state: Current workflow state with LLM response

    Returns:
        Updated state with citations
    """
    try:
        import time

        node_start = time.time()

        # Extract citations from reranked results
        citations = []
        for i, doc in enumerate(state.get("reranked_results", []), 1):
            citations.append({
                "id": i,
                "source_file": doc.get("source_file", "Unknown"),
                "section": doc.get("section", "N/A"),
                "text": doc.get("text", "")[:100],
                "rerank_score": doc.get("rerank_score", 0.0),
                "metadata": doc.get("metadata", {}),
            })

        citation_time = (time.time() - node_start) * 1000

        return {
            **state,
            "citations": citations,
            "citation_time_ms": citation_time,
        }

    except Exception as e:
        logger.error(f"Citation generator node error: {str(e)}")
        return {
            **state,
            "error": str(e),
            "error_node": "citation_generator",
        }


# ============= Helper Functions =============


async def simulate_llm_call(query: str, context: str, model: str) -> str:
    """
    Simulate LLM call (mock implementation).

    In production, replace with actual LLM API call (OpenAI, Anthropic, etc.)

    Args:
        query: User query
        context: Retrieved context documents
        model: Model name

    Returns:
        LLM-generated response
    """
    # Simulate LLM processing time
    await asyncio.sleep(0.1)

    return (
        f"Based on the provided context, the answer to '{query}' is: "
        f"This is a mock LLM response. In production, this would be "
        f"replaced with actual LLM inference using Claude, GPT, or similar models. "
        f"The response would synthesize information from {len(context)} characters of context."
    )


# ============= Workflow Graph Definition =============


def create_workflow_graph() -> "CompiledGraph":
    """
    Create the complete RAG workflow graph.

    Returns:
        Compiled LangGraph workflow
    """
    # Create graph
    graph = StateGraph(WorkflowState)

    # Add nodes
    graph.add_node("query_router", query_router_node)
    graph.add_node("retrieval", retrieval_node)
    graph.add_node("reranking", reranking_node)
    graph.add_node("llm", llm_node)
    graph.add_node("citation_generator", citation_generator_node)

    # Define edges (linear pipeline)
    graph.add_edge(START, "query_router")
    graph.add_edge("query_router", "retrieval")
    graph.add_edge("retrieval", "reranking")
    graph.add_edge("reranking", "llm")
    graph.add_edge("llm", "citation_generator")
    graph.add_edge("citation_generator", END)

    # Compile graph
    compiled_graph = graph.compile()

    logger.info("RAG workflow graph created and compiled")
    return compiled_graph


# ============= Workflow Runner =============


class RAGWorkflow:
    """High-level interface for RAG workflow execution."""

    def __init__(self):
        """Initialize workflow."""
        self.graph = create_workflow_graph()
        logger.info("RAGWorkflow initialized")

    async def run(
        self,
        query: str,
        query_vector: List[float],
        top_k: int = 10,
        collection_name: str = "documents",
    ) -> WorkflowState:
        """
        Execute the complete RAG workflow.

        Args:
            query: User query
            query_vector: Query embedding (1024D)
            top_k: Number of documents to retrieve
            collection_name: ChromaDB collection name

        Returns:
            Complete workflow state with all results
        """
        import time

        workflow_start = time.time()

        # Initialize state
        initial_state: WorkflowState = {
            "query": query,
            "query_vector": query_vector,
            "top_k": top_k,
            "collection_name": collection_name,
            "workflow_start_time": workflow_start,
        }

        # Execute workflow
        logger.info(f"Starting workflow for query: {query[:50]}...")

        result = await asyncio.to_thread(
            self.graph.invoke,
            initial_state,
        )

        workflow_end = time.time()
        workflow_total = (workflow_end - workflow_start) * 1000

        result["workflow_end_time"] = workflow_end
        result["workflow_total_time_ms"] = workflow_total

        logger.info(f"Workflow completed in {workflow_total:.2f}ms")

        return result

    def get_summary(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Get summary of workflow execution.

        Args:
            state: Workflow state

        Returns:
            Summary dictionary
        """
        return {
            "query": state.get("query", ""),
            "query_type": state.get("query_type", "unknown"),
            "strategy": state.get("strategy", "unknown"),
            "routing_confidence": state.get("routing_confidence", 0.0),
            "retrieved_count": state.get("retrieval_count", 0),
            "reranked_count": state.get("reranked_count", 0),
            "citations_count": len(state.get("citations", [])),
            "has_answer": bool(state.get("llm_response")),
            "has_error": bool(state.get("error")),
            "error_node": state.get("error_node"),
            "timing": {
                "routing_ms": state.get("routing_time_ms", 0),
                "retrieval_ms": state.get("retrieval_time_ms", 0),
                "reranking_ms": state.get("reranking_time_ms", 0),
                "llm_ms": state.get("llm_time_ms", 0),
                "citations_ms": state.get("citation_time_ms", 0),
                "total_ms": state.get("workflow_total_time_ms", 0),
            },
        }
