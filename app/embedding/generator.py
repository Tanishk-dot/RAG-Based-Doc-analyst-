"""
Embedding generator with BGE Large model support.

Implements batch embedding generation with retry handling, progress tracking,
and comprehensive error handling. Supports both single and batch operations.
"""

import asyncio
import time
from typing import List, Dict, Optional, Callable, Any
from datetime import datetime

from sentence_transformers import SentenceTransformer

from app.config import get_logger
from app.config.exceptions import DocumentProcessingError

from .models import (
    EmbeddingConfig,
    Embedding,
    EmbeddingBatch,
    EmbeddingResult,
    EmbeddingProgress,
    DocumentEmbeddingResult,
    RetryStrategy,
)

logger = get_logger(__name__)


class EmbeddingGenerator:
    """Generate embeddings for text chunks using BGE Large model."""
    
    def __init__(self, config: Optional[EmbeddingConfig] = None):
        """
        Initialize embedding generator.
        
        Args:
            config: EmbeddingConfig with model and processing parameters
        """
        self.config = config or EmbeddingConfig()
        self.model: Optional[SentenceTransformer] = None
        self.model_loaded = False
        self._load_lock = asyncio.Lock()
        
        logger.info(f"EmbeddingGenerator initialized with model: {self.config.model.value}")
    
    async def _load_model(self) -> None:
        """Load the embedding model asynchronously."""
        async with self._load_lock:
            if self.model_loaded:
                return
            
            try:
                logger.info(f"Loading embedding model: {self.config.model.value}")
                start_time = time.time()
                
                # Load model synchronously but track time
                self.model = SentenceTransformer(
                    self.config.model.value,
                    device=self.config.device,
                )
                
                elapsed = (time.time() - start_time) * 1000
                logger.info(f"Model loaded in {elapsed:.2f}ms")
                self.model_loaded = True
                
            except Exception as e:
                logger.error(f"Failed to load model: {str(e)}")
                raise DocumentProcessingError(
                    f"Failed to load embedding model: {str(e)}"
                )
    
    async def _encode_with_retry(
        self,
        texts: List[str],
        retry_count: int = 0,
    ) -> List[List[float]]:
        """
        Encode texts with retry logic.
        
        Args:
            texts: List of texts to encode
            retry_count: Current retry attempt number
            
        Returns:
            List of embedding vectors
            
        Raises:
            DocumentProcessingError: After max retries exceeded
        """
        try:
            if not self.model_loaded:
                await self._load_model()
            
            # Encode synchronously (SentenceTransformer is not async)
            embeddings = self.model.encode(
                texts,
                batch_size=self.config.batch_size,
                convert_to_tensor=False,
                normalize_embeddings=self.config.normalize_embeddings,
                show_progress_bar=self.config.show_progress_bar,
            )
            
            # Convert to list of lists if needed
            if hasattr(embeddings, 'tolist'):
                embeddings = embeddings.tolist()
            
            return embeddings
            
        except Exception as e:
            if retry_count < self.config.max_retries:
                delay = self._calculate_retry_delay(retry_count)
                logger.warning(
                    f"Encoding failed (attempt {retry_count + 1}), "
                    f"retrying in {delay:.2f}s: {str(e)}"
                )
                await asyncio.sleep(delay)
                return await self._encode_with_retry(texts, retry_count + 1)
            else:
                logger.error(f"Encoding failed after {self.config.max_retries} retries")
                raise DocumentProcessingError(f"Failed to encode texts: {str(e)}")
    
    def _calculate_retry_delay(self, retry_count: int) -> float:
        """
        Calculate delay before next retry.
        
        Args:
            retry_count: Number of retries already attempted
            
        Returns:
            Delay in seconds
        """
        if self.config.retry_strategy == RetryStrategy.FIXED:
            delay = self.config.initial_retry_delay
        elif self.config.retry_strategy == RetryStrategy.LINEAR:
            delay = self.config.initial_retry_delay * (retry_count + 1)
        else:  # EXPONENTIAL
            delay = self.config.initial_retry_delay * (2 ** retry_count)
        
        # Cap at max delay
        return min(delay, self.config.max_retry_delay)
    
    async def embed_single(
        self,
        chunk_id: str,
        text: str,
    ) -> EmbeddingResult:
        """
        Generate embedding for a single chunk.
        
        Args:
            chunk_id: Unique identifier for the chunk
            text: Text to embed
            
        Returns:
            EmbeddingResult with embedding or error
        """
        start_time = time.time()
        retry_count = 0
        
        try:
            if not self.model_loaded:
                await self._load_model()
            
            # Encode the text
            embeddings = await self._encode_with_retry([text])
            vector = embeddings[0]
            
            # Create embedding object
            embedding = Embedding(
                chunk_id=chunk_id,
                text=text,
                vector=vector,
                model=self.config.model.value,
                dimension=len(vector),
            )
            
            processing_time_ms = (time.time() - start_time) * 1000
            
            logger.debug(f"Generated embedding for chunk {chunk_id}")
            
            return EmbeddingResult(
                success=True,
                embedding=embedding,
                processing_time_ms=processing_time_ms,
                retry_count=retry_count,
            )
            
        except Exception as e:
            processing_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)
            
            logger.error(f"Failed to embed chunk {chunk_id}: {error_msg}")
            
            return EmbeddingResult(
                success=False,
                processing_time_ms=processing_time_ms,
                error=error_msg.split(':')[0],
                error_details=error_msg,
                retry_count=retry_count,
            )
    
    async def embed_batch(
        self,
        chunks: List[Dict[str, str]],
        progress_callback: Optional[Callable[[EmbeddingProgress], None]] = None,
    ) -> EmbeddingBatch:
        """
        Generate embeddings for a batch of chunks.
        
        Args:
            chunks: List of dicts with 'chunk_id' and 'text' keys
            progress_callback: Optional callback for progress updates
            
        Returns:
            EmbeddingBatch with results and aggregations
        """
        start_time = time.time()
        embeddings: List[Embedding] = []
        failed_chunk_ids: List[str] = []
        
        if not self.model_loaded:
            await self._load_model()
        
        total = len(chunks)
        progress = EmbeddingProgress(total=total)
        
        logger.info(f"Starting batch embedding for {total} chunks")
        
        try:
            # Process in chunks for batching
            for i in range(0, total, self.config.chunk_size_for_processing):
                batch_slice = chunks[i:i + self.config.chunk_size_for_processing]
                texts = [c["text"] for c in batch_slice]
                
                # Get embeddings for batch
                try:
                    vectors = await self._encode_with_retry(texts)
                    
                    for j, chunk in enumerate(batch_slice):
                        embedding = Embedding(
                            chunk_id=chunk["chunk_id"],
                            text=chunk["text"],
                            vector=vectors[j],
                            model=self.config.model.value,
                            dimension=len(vectors[j]),
                        )
                        embeddings.append(embedding)
                        progress.successful += 1
                    
                except Exception as e:
                    logger.error(f"Batch encoding failed: {str(e)}")
                    for chunk in batch_slice:
                        failed_chunk_ids.append(chunk["chunk_id"])
                        progress.failed += 1
                
                # Update progress
                progress.processed = min(i + self.config.chunk_size_for_processing, total)
                if progress_callback:
                    progress_callback(progress)
        
        except Exception as e:
            logger.error(f"Batch processing failed: {str(e)}")
            for chunk in chunks:
                if chunk["chunk_id"] not in failed_chunk_ids:
                    failed_chunk_ids.append(chunk["chunk_id"])
        
        processing_time_ms = (time.time() - start_time) * 1000
        
        logger.info(
            f"Batch embedding complete: {progress.successful}/{total} successful, "
            f"{progress.failed} failed in {processing_time_ms:.2f}ms"
        )
        
        batch = EmbeddingBatch(
            embeddings=embeddings,
            total_count=total,
            successful_count=progress.successful,
            failed_count=progress.failed,
            model=self.config.model.value,
            dimension=len(embeddings[0].vector) if embeddings else 0,
            processing_time_ms=processing_time_ms,
            failed_chunk_ids=failed_chunk_ids,
        )
        
        return batch
    
    async def embed_document_chunks(
        self,
        document_id: str,
        document_source: str,
        chunks: List[Dict[str, str]],
        progress_callback: Optional[Callable[[EmbeddingProgress], None]] = None,
    ) -> DocumentEmbeddingResult:
        """
        Generate embeddings for all chunks of a document.
        
        Args:
            document_id: Document identifier
            document_source: Document filename/source
            chunks: List of chunk dicts with 'chunk_id' and 'text'
            progress_callback: Optional progress callback
            
        Returns:
            DocumentEmbeddingResult with results for the document
        """
        start_time = time.time()
        
        logger.info(
            f"Starting document embedding: {document_id} ({document_source}) "
            f"with {len(chunks)} chunks"
        )
        
        try:
            batch = await self.embed_batch(chunks, progress_callback)
            
            processing_time_ms = (time.time() - start_time) * 1000
            
            result = DocumentEmbeddingResult(
                document_id=document_id,
                document_source=document_source,
                total_chunks=batch.total_count,
                successful_chunks=batch.successful_count,
                failed_chunks=batch.failed_count,
                embeddings=batch.embeddings,
                model=batch.model,
                dimension=batch.dimension,
                processing_time_ms=processing_time_ms,
                failed_chunk_ids=batch.failed_chunk_ids,
            )
            
            logger.info(
                f"Document embedding complete: {result.success_rate:.1f}% success "
                f"({result.successful_chunks}/{result.total_chunks})"
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Document embedding failed: {str(e)}")
            raise DocumentProcessingError(f"Failed to embed document: {str(e)}")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model."""
        if not self.model:
            return {"error": "Model not loaded"}
        
        return {
            "model": self.config.model.value,
            "device": self.config.device,
            "loaded": self.model_loaded,
            "config": self.config.to_dict(),
        }
    
    async def unload_model(self) -> None:
        """Unload the model to free memory."""
        if self.model:
            del self.model
            self.model = None
            self.model_loaded = False
            logger.info("Model unloaded")
