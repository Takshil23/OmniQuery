# OmniQuery Backend

This is the backend for the OmniQuery AI-powered chat application, built with FastAPI, SQLAlchemy, and various AI services.

## Features

- Chat API with persistent message storage
- User authentication with JWT
- WebSocket support for real-time chat
- Integration with multiple AI models (OpenAI, Google Gemini, Claude, Groq)
- File upload and processing
- Agent-based architecture for specialized tasks

## Setup

### Prerequisites

- Python 3.10+
- pip
- Virtual environment tool

### Installation

1. Clone the repository

2. Navigate to the backend directory
```bash
cd backend
```

3. Create a virtual environment
```bash
python -m venv venv
```

4. Activate the virtual environment
```bash
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

5. Install dependencies
```bash
pip install -r requirements.txt
```

6. Create an environment file
```bash
cp .env.example .env
```

7. Update the `.env` file with your settings and API keys

### Database Setup

1. Initialize the database
```bash
python scripts/init_database.py
```

This will create the SQLite database file and populate it with sample data.

## Running the Server

1. Start the server in development mode
```bash
python run.py
```

2. The API will be available at http://localhost:8000

## API Documentation

Once the server is running, you can access the FastAPI automatic documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Chat API Endpoints

- `POST /api/chat/send` - Send a message to the AI system
- `GET /api/chat/sessions` - List all chat sessions for the current user
- `GET /api/chat/sessions/{session_id}/messages` - Get messages for a specific session
- `PUT /api/chat/sessions/{session_id}` - Update a chat session title
- `DELETE /api/chat/sessions/{session_id}` - Delete a chat session
- `WebSocket /api/chat/ws/{session_id}` - Real-time chat endpoint

## Authentication

To use the API endpoints, you need to authenticate:

1. Create a user or use sample test user (email: test@example.com, password: test123)
2. Get a token using `POST /api/auth/login`
3. Include the token in the Authorization header for subsequent requests:
   `Authorization: Bearer your_token_here`

## Testing

Run the test suite with:
```bash
pytest
```

## Agent Monitoring & Management

OmniQuery supports an **agent-based architecture** for specialized tasks (e.g., file processing, summarization, feedback collection, accessibility, reminders, and more). Agents are modular AI-powered components that can be extended or customized for your use case.

### What is an Agent?
- Agents are Python classes (see `backend/app/agents/`) that encapsulate logic for specific tasks.
- Examples: `FileProcessorAgent`, `SummarizerAgent`, `FeedbackCollectorAgent`, `AccessibilityAgent`, etc.
- Agents can use different LLMs (OpenAI, Gemini, Claude, etc.) and tools.

### Agent Monitoring in the Web App
- The frontend admin dashboard includes an **Agent Monitoring** page (see `/admin/agents` in the web app).
- This page is designed to show:
  - The status of each agent (active, idle, etc.)
  - Recent agent activity logs
  - Filtering and searching by agent/task

#### ⚠️ **Note:**
Currently, the backend does **not** expose API endpoints for agent status or logs. As a result, the frontend will display "No agents found" until these endpoints are implemented.

### Recommended Backend Endpoints
To enable full agent monitoring and management, implement the following endpoints in your backend (e.g., in `backend/app/api/endpoints/admin.py`):

- `GET /admin/agents/status` — List all available agents and their status
- `GET /admin/agents/logs` — Get recent activity logs for agents (with filters)
- (Optional) `POST /admin/agents/reload` — Reload or restart agents
- (Optional) `POST /admin/agents/{agent_name}/run` — Trigger an agent task manually

**Example response for `/admin/agents/status`:**
```json
{
  "agents": {
    "FileProcessorAgent": {"status": "active", "last_active": "2024-06-01T12:34:56", "total_tasks": 42},
    "SummarizerAgent": {"status": "idle", "last_active": "2024-06-01T11:00:00", "total_tasks": 15}
  }
}
```

**Example response for `/admin/agents/logs`:**
```json
[
  {"agent": "FileProcessorAgent", "timestamp": "2024-06-01T12:34:56", "task_summary": "Processed file report.pdf"},
  {"agent": "SummarizerAgent", "timestamp": "2024-06-01T11:00:00", "task_summary": "Summarized chat session #123"}
]
```

### How to Add or Customize Agents
- Add new agent classes in `backend/app/agents/`.
- Register or configure agents in your backend logic (see `crew_manager.py` or `crew_setup.py`).
- (Future) Expose agent management endpoints for dynamic configuration.

### Next Steps
- Implement the recommended endpoints above to enable full agent monitoring in the web app.
- Optionally, seed the backend with demo agents for testing.
- Update this README as new agent features are added. 