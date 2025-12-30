# OmniQuery

OmniQuery is an AI-powered SaaS chat platform that allows users to interact with various specialized AI agents.

## Features

- General AI chat capabilities
- Mathematical problem solving
- PDF document processing with GROBID
- File processing for various formats

## Setup and Installation

### Requirements

- Docker and Docker Compose
- API keys for the following services (optional):
  - OpenAI
  - Google Gemini
  - Anthropic Claude
  - Groq

### Running with Docker

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/OmniQuery.git
   cd OmniQuery
   ```

2. Set up your environment variables (optional):
   Create a `.env` file in the root directory:
   ```
   OPENAI_API_KEY=your_openai_key
   GEMINI_API_KEY=your_gemini_key
   CLAUDE_API_KEY=your_claude_key
   GROQ_API_KEY=your_groq_key
   ```

3. Build and run the services:
   ```
   docker-compose up -d
   ```

4. Verify the services are running:
   ```
   python backend/scripts/check_services.py
   ```

5. Access the API:
   - Backend API: http://localhost:8000
   - GROBID service: http://localhost:8070

## API Endpoints

- `/health` - Health check endpoint
- `/api/...` - Main API routes
- `/chat/...` - Chat-related endpoints
- `/file/...` - File processing endpoints
- `/grobid/process` - Process PDFs with GROBID
- `/grobid/status` - Check GROBID service status

## Development

To run the backend in development mode:

```
cd backend
pip install -r requirements_merged.txt
uvicorn app.main:app --reload
```

In a separate terminal, run GROBID:

```
docker run -d -p 8070:8070 lfoppiano/grobid:0.8.1
```

## Updated Requirements

We've updated the dependency requirements to fix conflicts and ensure the file upload animations work properly:

1. Backend dependencies are now in `backend/requirements.txt`
2. Frontend dependencies are specified in `frontend/package.json` 
3. GROBID integration has been added for better PDF processing

## Quick Start with Docker

The easiest way to get started is using Docker:

### Prerequisites

- Docker and Docker Compose installed on your system
- Git for cloning the repository
- Node.js (v16+) and npm
- Python 3.10+

### Running the Application

#### 1. Start GROBID (required for PDF processing)

```bash
docker run -d -p 8070:8070 lfoppiano/grobid:0.8.1
```

Wait about 30 seconds for GROBID to initialize before proceeding.

#### 2. Set up the Backend

```bash
cd backend
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
# source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

#### 3. Set up the Frontend

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

#### 4. Using the PowerShell Script (Windows Only)

Alternatively, you can use the provided PowerShell script to start all services:

```powershell
.\start-dev.ps1
```

This will:
- Start the GROBID Docker container
- Start the frontend development server
- Start the backend server

## Accessing the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- GROBID Service: http://localhost:8070

## Troubleshooting

### File Upload Animation Not Working

If the file upload animation isn't working:

1. Check your browser console for errors
2. Make sure GROBID is running on port 8070
3. Ensure all dependencies are properly installed
4. Verify CORS is properly configured

### Testing GROBID

You can test if GROBID is working correctly by visiting:
http://localhost:8070

If you see the GROBID interface, it's running correctly.

## Environment Configuration

You can configure the application by setting environment variables or by creating a `.env` file in the backend directory. See `.env.example` for available options.

Key configuration options:

- `DATABASE_URL`: Database connection string
- `SECRET_KEY`: Secret key for JWT token generation
- `OPENAI_API_KEY`, `GEMINI_API_KEY`, etc.: API keys for LLM providers

## Technical Implementation

The application is built with:

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Database**: PostgreSQL (production), SQLite (development)
- **AI Integration**: LangChain, OpenAI, Google Generative AI, etc.
- **Authentication**: JWT tokens with role-based access control
- **Real-time**: WebSockets for live chat
- **PDF Processing**: GROBID for structure-aware document processing
- **Frontend**: Next.js, React, Tailwind CSS

## License

This project is licensed under the MIT License - see the LICENSE file for details. 