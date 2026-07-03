"""Application constants and configuration values"""

# ============= API Configuration =============
DEFAULT_TOP_K = 5
DEFAULT_SIMILARITY_THRESHOLD = 0.5
MAX_CHUNK_SIZE = 2000
MIN_CHUNK_SIZE = 100

# ============= Retrieval Configuration =============
VECTOR_WEIGHT = 0.6
BM25_WEIGHT = 0.4
RERANK_TOP_K = 3

# ============= Document Processing =============
DEFAULT_BATCH_SIZE = 32
DEFAULT_CHUNK_OVERLAP = 200
MAX_BATCH_SIZE = 1024
MIN_BATCH_SIZE = 1

# ============= Performance =============
DEFAULT_TIMEOUT_SECONDS = 30
MAX_TIMEOUT_SECONDS = 600
MIN_TIMEOUT_SECONDS = 1
MAX_CONCURRENT_REQUESTS = 100

# ============= Cache Configuration =============
DEFAULT_CACHE_TTL_SECONDS = 3600
MIN_CACHE_TTL_SECONDS = 60
MAX_CACHE_TTL_SECONDS = 86400  # 24 hours

# ============= Similarity & Scoring =============
MIN_SIMILARITY_SCORE = 0.0
MAX_SIMILARITY_SCORE = 1.0
DEFAULT_CONFIDENCE_THRESHOLD = 0.5

# ============= Document Size Limits =============
MAX_DOCUMENT_SIZE_MB = 50
MAX_DOCUMENTS_BATCH = 1000

# ============= Text Processing =============
MIN_TEXT_LENGTH = 10
MAX_TEXT_LENGTH = 1000000

# ============= HTTP Status Codes =============
STATUS_OK = 200
STATUS_CREATED = 201
STATUS_BAD_REQUEST = 400
STATUS_UNAUTHORIZED = 401
STATUS_FORBIDDEN = 403
STATUS_NOT_FOUND = 404
STATUS_CONFLICT = 409
STATUS_UNPROCESSABLE_ENTITY = 422
STATUS_TIMEOUT = 408
STATUS_INTERNAL_ERROR = 500
STATUS_SERVICE_UNAVAILABLE = 503

# ============= Error Messages =============
ERROR_INVALID_QUERY = "Invalid query provided"
ERROR_NO_DOCUMENTS = "No documents found"
ERROR_PROCESSING_FAILED = "Processing failed"
ERROR_DATABASE_ERROR = "Database operation failed"
ERROR_RETRIEVAL_FAILED = "Document retrieval failed"
ERROR_INGESTION_FAILED = "Document ingestion failed"
ERROR_LLM_ERROR = "LLM operation failed"
ERROR_CONFIG_INVALID = "Invalid configuration"
ERROR_UNAUTHORIZED = "Unauthorized access"
ERROR_FORBIDDEN = "Forbidden access"
ERROR_SERVICE_UNAVAILABLE = "Service temporarily unavailable"

# ============= Success Messages =============
SUCCESS_DOCUMENT_INGESTED = "Document successfully ingested"
SUCCESS_QUERY_PROCESSED = "Query successfully processed"
SUCCESS_DOCUMENT_DELETED = "Document successfully deleted"

# ============= Logging =============
LOG_FORMAT_DETAILED = (
    "%(asctime)s - %(name)s - %(levelname)s - "
    "[%(filename)s:%(lineno)d] - %(funcName)s() - %(message)s"
)
LOG_FORMAT_SIMPLE = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ============= Environment Defaults =============
DEVELOPMENT_ENVIRONMENT = "development"
STAGING_ENVIRONMENT = "staging"
PRODUCTION_ENVIRONMENT = "production"

# ============= Vector DB Defaults =============
DEFAULT_VECTOR_DB_PATH = "./data/chroma"
DEFAULT_BM25_INDEX_PATH = "./data/bm25_index"
DEFAULT_EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# ============= Application Metadata =============
APP_NAME = "Enterprise Hybrid RAG Knowledge Assistant"
APP_VERSION = "0.1.0"
API_VERSION = "v1"

