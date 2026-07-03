"""Main entry point for the RAG application"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.config import (
    initialize_config,
    get_config_loader,
    RAGException,
    ErrorCode,
)
from app.api.routes import router
from app.constants import APP_NAME, APP_VERSION, API_VERSION

# Initialize configuration at module load time
try:
    config_loader = initialize_config()
    settings = config_loader.settings
    logger = config_loader.logger
except Exception as e:
    print(f"CRITICAL: Failed to initialize configuration: {e}")
    raise


# Exception handler for RAG exceptions
async def rag_exception_handler(request: Request, exc: RAGException) -> JSONResponse:
    """Handle RAG exceptions"""
    logger.warning(f"RAG Exception: {exc}")
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_dict(),
    )


# Exception handler for generic exceptions
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle generic exceptions"""
    logger.error(f"Unexpected exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": ErrorCode.INTERNAL_ERROR,
            "message": "An unexpected error occurred",
            "details": {} if settings.is_production() else {"error": str(exc)},
        },
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management"""
    # Startup
    logger.info("=" * 80)
    logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Debug: {settings.debug}")
    logger.info(f"API Port: {settings.api_port}")
    logger.info("=" * 80)

    yield

    # Shutdown
    logger.info("=" * 80)
    logger.info(f"Shutting down {APP_NAME}")
    logger.info("=" * 80)


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""

    app = FastAPI(
        title=APP_NAME,
        description="A scalable RAG system combining vector and lexical search",
        version=APP_VERSION,
        debug=settings.debug,
        lifespan=lifespan,
    )

    # Add exception handlers
    app.add_exception_handler(RAGException, rag_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)

    # Add CORS middleware for development
    if settings.is_development():
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    # Include routes
    app.include_router(router, prefix=f"/api/{API_VERSION}")

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {
            "status": "healthy",
            "environment": settings.environment,
            "version": APP_VERSION,
        }

    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_config=None,  # Use our custom logging configuration
    )
