from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException, Body, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger
import time
import os
import tempfile

from app.api.router import api_router
from app.api.endpoints.chat import router as chat_router
from app.api.endpoints.files import router as file_router
from app.agents.general_agent import GeneralAgent
from app.agents.math_agent import MathAgent
from app.agents.file_processor_agent import FileProcessorAgent
from app.agents.grobid_processor_agent import GrobidProcessorAgent

app = FastAPI(
    title="OmniQuery API",
    description="API for OmniQuery AI-Powered SaaS Chat Platform",
    version="0.1.0",
)

# Configure CORS with explicit headers for file uploads
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, you should specify exact origins
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=[
        "Content-Type", 
        "Authorization", 
        "X-Requested-With",
        "Accept",
        "Origin", 
        "Access-Control-Request-Method",
        "Access-Control-Request-Headers",
        "Content-Disposition"
    ],
    expose_headers=["Content-Disposition", "X-Process-Time"],
    max_age=600,  # 10 minutes
)

# Include API routes
app.include_router(api_router, prefix="/api")

# Create the agent registry
agent_registry = {
    "general": GeneralAgent(),
    "math": MathAgent(),
    "file_processor": FileProcessorAgent(),
    "grobid_processor": GrobidProcessorAgent(),
    # Add more agents as needed
}

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

@app.get("/")
async def root():
    return {"message": "Welcome to OmniQuery API"}

@app.get("/health")
async def health_check():
    return {"status": "ok", "version": "0.1.0"}

# Initialize routes
app.include_router(chat_router, prefix="/chat", tags=["chat"])
app.include_router(file_router, prefix="/file", tags=["file"])

# Add GROBID test route
@app.post("/grobid/process", tags=["grobid"])
async def process_pdf_with_grobid(
    file: UploadFile = File(...),
):
    """
    Process a PDF file using GROBID to extract structured information.
    """
    try:
        # Create a temporary file to store the uploaded PDF
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            # Write the uploaded file content to the temporary file
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        # Get the GROBID processor agent from the registry
        grobid_agent = agent_registry.get("grobid_processor")
        if not grobid_agent:
            raise HTTPException(status_code=500, detail="GROBID processor agent not found")
        
        # Process the PDF using the GROBID agent
        result = await grobid_agent.process_pdf(temp_file_path)
        
        # Clean up the temporary file
        os.unlink(temp_file_path)
        
        return result
    
    except Exception as e:
        logger.exception(f"Error processing PDF with GROBID: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")

@app.get("/grobid/status", tags=["grobid"])
async def check_grobid_status():
    """
    Check if the GROBID service is available.
    """
    try:
        grobid_agent = agent_registry.get("grobid_processor")
        if not grobid_agent:
            return {"status": "error", "message": "GROBID processor agent not found"}
        
        is_available = grobid_agent.is_service_available()
        
        if is_available:
            return {"status": "ok", "message": "GROBID service is available"}
        else:
            return {"status": "error", "message": "GROBID service is not available"}
    
    except Exception as e:
        logger.exception(f"Error checking GROBID status: {e}")
        return {"status": "error", "message": f"Error checking GROBID status: {str(e)}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True) 