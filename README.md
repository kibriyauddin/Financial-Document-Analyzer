# Financial Document Analyzer

AI-powered financial document analysis system that processes corporate reports, financial statements, and investment documents using multi-agent AI built with CrewAI.

## Features

- Upload and analyze financial documents (PDF format)
- Multi-agent AI system with specialized roles:
  - Financial Analyst for data-driven analysis
  - Document Verifier for authenticity checks
  - Investment Advisor for recommendations
  - Risk Assessor for comprehensive risk analysis
- RESTful API with FastAPI
- Asynchronous task processing with Celery and Redis
- Database storage for analysis results (SQLite/PostgreSQL)
- Job status tracking and result retrieval
- Interactive API documentation
- Automatic file cleanup after processing

## Prerequisites

- Python 3.8+
- Redis server (for task queue)
- OpenAI API key (with available credits)
- Optional: PostgreSQL (SQLite used by default)
- Optional: Serper API key for web search functionality

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd financial-document-analyzer-debug
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your API keys
OPENAI_API_KEY=your_openai_api_key_here
SERPER_API_KEY=your_serper_api_key_here  # Optional
REDIS_URL=redis://localhost:6379/0
DATABASE_URL=sqlite:///./financial_analyzer.db
```

4. Install and start Redis:
```bash
# On Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis

# On macOS
brew install redis
brew services start redis

# On Windows
# Download from https://redis.io/download or use Docker:
docker run -d -p 6379:6379 redis:latest
```

## Usage

### Start the System

You need to run three components:

**1. Start Redis (if not already running):**
```bash
redis-server
```

**2. Start the Celery Worker:**
```bash
celery -A celery_app worker --loglevel=info --concurrency=2
```

**3. Start the FastAPI Server:**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### API Endpoints

#### Health Check
```bash
curl http://localhost:8000/
```

#### Submit Document for Analysis (Async)
```bash
curl -X POST "http://localhost:8000/analyze" \
  -F "file=@data/sample.pdf" \
  -F "query=What are the key financial metrics?"
```

Response:
```json
{
  "status": "submitted",
  "task_id": "abc123-def456-...",
  "message": "Analysis task submitted. Use /status/{task_id} to check progress."
}
```

#### Check Task Status
```bash
curl http://localhost:8000/status/abc123-def456-...
```

Response (pending):
```json
{
  "task_id": "abc123-def456-...",
  "filename": "sample.pdf",
  "query": "What are the key financial metrics?",
  "status": "processing",
  "created_at": "2026-02-26T08:00:00"
}
```

Response (completed):
```json
{
  "task_id": "abc123-def456-...",
  "filename": "sample.pdf",
  "query": "What are the key financial metrics?",
  "status": "completed",
  "result": "Detailed analysis...",
  "created_at": "2026-02-26T08:00:00",
  "completed_at": "2026-02-26T08:02:30"
}
```

#### List All Results
```bash
curl "http://localhost:8000/results?limit=10&offset=0"
```

#### Delete a Result
```bash
curl -X DELETE "http://localhost:8000/results/abc123-def456-..."
```

### Interactive Documentation

Visit these URLs when the server is running:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Python Example

```python
import requests
import time

# Submit analysis
url = "http://localhost:8000/analyze"
files = {"file": open("data/sample.pdf", "rb")}
data = {"query": "Analyze revenue growth and profitability"}

response = requests.post(url, files=files, data=data)
task_id = response.json()["task_id"]
print(f"Task submitted: {task_id}")

# Poll for results
while True:
    status_response = requests.get(f"http://localhost:8000/status/{task_id}")
    status_data = status_response.json()
    
    if status_data["status"] == "completed":
        print("Analysis completed!")
        print(status_data["result"])
        break
    elif status_data["status"] == "failed":
        print("Analysis failed:", status_data.get("error"))
        break
    else:
        print(f"Status: {status_data['status']}")
        time.sleep(5)  # Wait 5 seconds before checking again
```

## Project Structure

```
financial-document-analyzer-debug/
├── agents.py           # AI agent definitions
├── tools.py            # Custom tools for document processing
├── task.py             # Task definitions for agents
├── main.py             # FastAPI application
├── celery_app.py       # Celery configuration
├── tasks.py            # Celery background tasks
├── database.py         # Database models and configuration
├── requirements.txt    # Python dependencies
├── .env                # Environment variables (create from .env.example)
├── .env.example        # Template for environment variables
├── .gitignore          # Git ignore rules
├── README.md           # This file
└── data/               # Sample financial documents
```

## Configuration

### Change LLM Model

Edit `agents.py`:
```python
llm = LLM(
    model="gpt-4o-mini",  # Change to "gpt-4", "gpt-3.5-turbo", etc.
    temperature=0.7
)
```

### Adjust Agent Behavior

Modify parameters in `agents.py`:
- `max_iter`: Maximum iterations per agent (default: 15)
- `max_rpm`: Rate limit for API calls (default: 10)
- `allow_delegation`: Enable/disable agent delegation

## API Response Format

### Submit Analysis Response
```json
{
  "status": "submitted",
  "task_id": "unique-task-id",
  "message": "Analysis task submitted. Use /status/{task_id} to check progress."
}
```

### Status Check Response
```json
{
  "task_id": "unique-task-id",
  "filename": "document.pdf",
  "query": "Your analysis question",
  "status": "completed",
  "result": "Detailed financial analysis with metrics, trends, and recommendations",
  "created_at": "2026-02-26T08:00:00",
  "completed_at": "2026-02-26T08:02:30"
}
```

## Sample Queries

- "What are the key financial metrics and investment outlook?"
- "Analyze revenue growth and profitability trends"
- "Identify key financial risks for investors"
- "Assess the company's valuation and competitive position"
- "What are the debt levels and liquidity ratios?"

## Troubleshooting

### API Key Issues

If you see "You exceeded your current quota" error:
- Your OpenAI API key needs credits
- Add credits at https://platform.openai.com/account/billing
- Or use a different API key with available credits

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### File Upload Issues

Ensure `python-multipart` is installed:
```bash
pip install python-multipart
```

## Notes

- Processing time: 30-90 seconds depending on document size
- Supported format: PDF (text-based, not scanned images)
- Uploaded files are automatically deleted after processing
- Best results with standard financial documents (10-K, 10-Q, earnings reports)

## License

This project is provided as-is for educational purposes.

## Built With

- [CrewAI](https://github.com/joaomdmoura/crewAI) - Multi-agent AI framework
- [FastAPI](https://fastapi.tiangolo.com/) - Modern web framework
- [OpenAI](https://openai.com/) - LLM provider
- [Celery](https://docs.celeryq.dev/) - Distributed task queue
- [Redis](https://redis.io/) - Message broker and result backend
- [SQLAlchemy](https://www.sqlalchemy.org/) - Database ORM

## Architecture

### Queue Worker Model

The system uses Celery with Redis for asynchronous task processing:

1. **API Server (FastAPI)**: Receives document upload requests and returns task IDs immediately
2. **Message Broker (Redis)**: Queues analysis tasks for processing
3. **Celery Workers**: Process analysis tasks in the background (can scale horizontally)
4. **Result Backend (Redis)**: Stores task status and results temporarily
5. **Database (SQLite/PostgreSQL)**: Persists analysis results permanently

**Benefits:**
- Non-blocking API responses (instant task submission)
- Concurrent request handling (multiple documents can be analyzed simultaneously)
- Horizontal scalability (add more workers to handle increased load)
- Fault tolerance (failed tasks can be retried)
- Progress tracking (check task status anytime)

### Database Integration

Analysis results are stored in a relational database:

- **Default**: SQLite (file-based, no setup required)
- **Production**: PostgreSQL (recommended for multi-user scenarios)

**Stored Data:**
- Task ID and status (pending, processing, completed, failed)
- Original filename and query
- Analysis results
- Timestamps (created, completed)
- Error messages (if failed)

**Features:**
- Persistent storage of all analyses
- Query historical results
- Pagination support
- Result deletion

## Troubleshooting

### Redis Connection Issues

If you see "Error connecting to Redis":
```bash
# Check if Redis is running
redis-cli ping
# Should return: PONG

# Start Redis if not running
redis-server
```

### Celery Worker Not Starting

```bash
# Check for port conflicts
# Make sure Redis is accessible
redis-cli ping

# Try starting with verbose logging
celery -A celery_app worker --loglevel=debug
```

### Database Issues

```bash
# Delete and recreate database (WARNING: loses all data)
rm financial_analyzer.db
python -c "from database import init_db; init_db()"
```


## Bugs Fixed

This project had multiple critical bugs that have been identified and fixed:

### 1. agents.py - Critical Issues

**Bug 1.1: Undefined LLM Variable**
- Issue: `llm = llm` - Variable referencing itself before initialization
- Fix: Properly imported and initialized LLM from CrewAI
```python
from crewai import Agent, LLM
llm = LLM(model="gpt-4o-mini", temperature=0.7)
```

**Bug 1.2: Wrong Parameter Name**
- Issue: Used `tool=[...]` instead of `tools=[...]` in Agent initialization
- Fix: Changed to correct parameter name `tools=[FinancialDocumentTool.read_data_tool]`

**Bug 1.3: Inefficient Agent Prompts**
- Issue: Agent prompts encouraged hallucination, making up data, and ignoring queries
- Fix: Rewrote all agent backstories to be professional, data-driven, and compliant with financial standards

**Bug 1.4: Insufficient Iteration Limits**
- Issue: `max_iter=1` and `max_rpm=1` severely limited agent capabilities
- Fix: Increased to `max_iter=15` and `max_rpm=10` for thorough analysis

### 2. tools.py - Import and Implementation Bugs

**Bug 2.1: Wrong Import Statement**
- Issue: `from crewai_tools import tools` (non-existent module)
- Fix: Changed to `from crewai_tools import PDFSearchTool, SerperDevTool`

**Bug 2.2: Undefined PDF Class**
- Issue: Using `Pdf(file_path=path).load()` without proper import or definition
- Fix: Implemented proper PDF reading using CrewAI's `PDFSearchTool`

**Bug 2.3: Incorrect Async Usage**
- Issue: Methods marked as `async` but called synchronously, missing `self` parameter
- Fix: Changed to `@staticmethod` methods for proper synchronous execution

**Bug 2.4: Inefficient String Processing**
- Issue: O(n²) character-by-character loop for whitespace removal
- Fix: Used regex `re.sub(r'\s+', ' ', text)` for O(n) efficiency

**Bug 2.5: Tool Decorator Issue**
- Issue: Tools were static methods instead of proper CrewAI tool instances
- Fix: Used `@tool` decorator from `crewai.tools` to create proper tool instances

### 3. task.py - Task Configuration Issues

**Bug 3.1: Poor Task Descriptions**
- Issue: Task prompts encouraged ignoring queries, making up data, and providing fake URLs
- Fix: Rewrote all task descriptions to be structured, factual, and query-focused

**Bug 3.2: Wrong Agent Assignment**
- Issue: `verification` task assigned to `financial_analyst` instead of `verifier`
- Fix: Assigned verification task to the correct `verifier` agent

### 4. main.py - Function and Logic Bugs

**Bug 4.1: Function Name Collision**
- Issue: FastAPI endpoint `analyze_financial_document()` conflicted with imported task
- Fix: Renamed endpoint to `analyze_document()` and imported task as `analyze_task`

**Bug 4.2: Missing file_path Parameter**
- Issue: `kickoff()` called without passing `file_path` to agents
- Fix: Added `file_path` to kickoff: `kickoff({'query': query, 'file_path': file_path})`

**Bug 4.3: Uvicorn Warning**
- Issue: Passing app object directly with reload=True caused warning
- Fix: Changed to `uvicorn.run("main:app", ...)` using import string

### 5. requirements.txt - Missing Dependencies

**Bug 5.1: Missing uvicorn**
- Issue: FastAPI server requires uvicorn but it wasn't listed
- Fix: Added `uvicorn==0.29.0`

**Bug 5.2: Missing python-multipart**
- Issue: File upload requires python-multipart for FastAPI
- Fix: Added `python-multipart==0.0.9`

### Summary

- **Total Bugs Fixed**: 15+
- **Categories**: Import errors, logic bugs, inefficient code, hallucination risks
- **Files Modified**: agents.py, tools.py, task.py, main.py, requirements.txt
- **Result**: Fully functional financial document analyzer with proper error handling and professional AI agents
