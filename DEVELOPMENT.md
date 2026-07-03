"""Development and setup guide"""

# DEVELOPMENT SETUP GUIDE

## Prerequisites
- Python 3.12+
- pip or poetry
- Virtual environment tool (venv, conda, etc.)

## Local Development Setup

### 1. Clone and Navigate
```bash
cd rag-knowledge-assistant
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
# Install development dependencies
pip install -e ".[dev]"

# Or just base dependencies
pip install -r requirements.txt
```

### 4. Configure Environment
```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your configuration
# Important: Set LLM_API_KEY and other sensitive values
```

### 5. Verify Installation
```bash
python -c "import app; print('Installation successful')"
```

## Running the Application

### Development Mode with Auto-reload
```bash
python main.py
```

### Using Uvicorn Directly
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Access API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Code Quality Tools

### Format Code
```bash
black app/ tests/
isort app/ tests/
```

### Lint Code
```bash
flake8 app/ tests/
ruff check app/ tests/
```

### Type Checking
```bash
mypy app/
```

### Run All Checks
```bash
black app/ tests/ && isort app/ tests/ && flake8 app/ tests/ && mypy app/
```

## Testing (Phase 3)

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/unit/test_retriever.py
```

### Run with Coverage
```bash
pytest --cov=app --cov-report=html
# View coverage report: htmlcov/index.html
```

### Run Specific Test
```bash
pytest tests/unit/test_retriever.py::test_vector_retriever
```

## Project Structure Reminder
```
app/
├── api/              # FastAPI routes and endpoints
├── services/         # Business logic and orchestration
├── retrieval/        # Retrieval implementations
├── ingestion/        # Document processing
├── evaluation/       # Quality metrics
├── models/           # Pydantic schemas
├── config/           # Settings and configuration
└── __init__.py

tests/
├── unit/             # Unit tests
├── integration/      # Integration tests
└── conftest.py       # Pytest configuration
```

## Development Workflow

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature
   ```

2. **Implement feature** (following architecture patterns)

3. **Run code quality checks**
   ```bash
   black app/ && isort app/ && flake8 app/ && mypy app/
   ```

4. **Write tests** (Phase 3 onwards)
   ```bash
   pytest tests/ -v
   ```

5. **Commit and push**
   ```bash
   git add .
   git commit -m "feat: your feature description"
   git push origin feature/your-feature
   ```

## Phase-wise Development

### Phase 1: Architecture (COMPLETE)
- [x] Folder structure
- [x] Configuration
- [x] Models
- [x] Route stubs
- [x] Service stubs

### Phase 2: Implementation
- [ ] Document ingestion
- [ ] Vector retrieval
- [ ] BM25 retrieval
- [ ] Hybrid retrieval
- [ ] Reranking with LangGraph
- [ ] Error handling
- [ ] Logging

### Phase 3: Testing
- [ ] Unit tests
- [ ] Integration tests
- [ ] Performance tests

### Phase 4: Production
- [ ] CI/CD pipeline
- [ ] Performance optimization
- [ ] Monitoring
- [ ] Documentation

## Troubleshooting

### ModuleNotFoundError
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -e .
```

### Port Already in Use
```bash
# Use different port
uvicorn main:app --port 8001
```

### Environment Variable Not Found
```bash
# Ensure .env file exists and is in project root
cp .env.example .env
# Edit .env with correct values
```

## IDE Setup

### VS Code
1. Install Python extension
2. Select Python interpreter from venv
3. Install Pylance for better intellisense
4. Create .vscode/settings.json:
```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}/venv/bin/python",
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "editor.formatOnSave": true,
    "python.formatting.provider": "black"
}
```

### PyCharm
1. Set Python Interpreter to venv
2. Enable Django support (Settings → Languages & Frameworks)
3. Mark app/ as Sources Root
4. Mark tests/ as Tests Root

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [ChromaDB Documentation](https://docs.trychroma.com/)
- [BM25 Algorithm](https://en.wikipedia.org/wiki/Okapi_BM25)

---
Last Updated: 2026-06-28
