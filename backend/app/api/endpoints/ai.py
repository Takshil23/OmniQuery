from fastapi import APIRouter, Body, HTTPException, Depends, status
from pydantic import BaseModel
from typing import Dict, Optional, List
import json
from loguru import logger

from app.agents import CrewManager, SummarizerAgent, ReminderAgent, FileProcessorAgent, StudyPlannerAgent, FeedbackCollectorAgent
from app.api import deps
from app.models.user import User

router = APIRouter()

# Create a shared instance of CrewManager to reuse across requests
crew_manager = CrewManager()

# Pydantic models for request/response
class MessageRequest(BaseModel):
    content: str
    session_id: Optional[str] = None
    model_name: Optional[str] = "gemini"
    premium_model: Optional[bool] = False

class MessageResponse(BaseModel):
    content: str
    session_id: str
    model_used: str

class SummaryRequest(BaseModel):
    text: str
    model_name: Optional[str] = "gemini"
    max_length: Optional[int] = None

class SummaryResponse(BaseModel):
    summary: str
    model_used: str

class ReminderRequest(BaseModel):
    content: str
    model_name: Optional[str] = "gemini"

class ReminderResponse(BaseModel):
    message: str
    model_used: str

class StudyPlanRequest(BaseModel):
    request: str
    model_name: Optional[str] = "gemini"

class StudyPlanResponse(BaseModel):
    plan: str
    model_used: str

class FeedbackRequest(BaseModel):
    feedback: str
    model_name: Optional[str] = "gemini"

class FeedbackResponse(BaseModel):
    message: str
    model_used: str

class FileQueryRequest(BaseModel):
    query: str
    document_id: Optional[str] = None
    model_name: Optional[str] = "gemini"

class FileQueryResponse(BaseModel):
    answer: str
    model_used: str
    source_documents: Optional[List[str]] = None

# Endpoints
@router.post("/message", response_model=MessageResponse)
async def process_message(
    request: MessageRequest,
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Process a user message with the CrewManager and get an AI response.
    """
    try:
        logger.info(f"Processing message with model: {request.model_name}")
        response = await crew_manager.process_message(
            message=request.content,
            session_id=request.session_id or "default",
            model_name=request.model_name,
            premium_model=request.premium_model
        )
        
        return {
            "content": response,
            "session_id": request.session_id or "default",
            "model_used": request.model_name
        }
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing message: {str(e)}"
        )

@router.post("/summarize", response_model=SummaryResponse)
async def summarize_text(
    request: SummaryRequest,
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Summarize text content using the SummarizerAgent.
    """
    try:
        summarizer = SummarizerAgent()
        summary = await summarizer.summarize_content(
            content=request.text,
            model_name=request.model_name
        )
        
        return {
            "summary": summary,
            "model_used": request.model_name
        }
    except Exception as e:
        logger.error(f"Error summarizing text: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error summarizing text: {str(e)}"
        )

@router.post("/reminder", response_model=ReminderResponse)
async def manage_reminder(
    request: ReminderRequest,
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Create or retrieve reminders using the ReminderAgent.
    """
    try:
        reminder_agent = ReminderAgent()
        result = await reminder_agent.manage_reminder(
            message=request.content,
            model_name=request.model_name
        )
        
        return {
            "message": result,
            "model_used": request.model_name
        }
    except Exception as e:
        logger.error(f"Error managing reminder: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error managing reminder: {str(e)}"
        )

@router.post("/study-plan", response_model=StudyPlanResponse)
async def create_study_plan(
    request: StudyPlanRequest,
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Create a personalized study plan using the StudyPlannerAgent.
    """
    try:
        planner = StudyPlannerAgent()
        plan = await planner.create_study_plan(
            message=request.request,
            model_name=request.model_name
        )
        
        return {
            "plan": plan,
            "model_used": request.model_name
        }
    except Exception as e:
        logger.error(f"Error creating study plan: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating study plan: {str(e)}"
        )

@router.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    request: FeedbackRequest,
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Submit feedback using the FeedbackCollectorAgent.
    """
    try:
        feedback_agent = FeedbackCollectorAgent()
        response = await feedback_agent.collect_feedback(
            message=request.feedback,
            model_name=request.model_name
        )
        
        return {
            "message": response,
            "model_used": request.model_name
        }
    except Exception as e:
        logger.error(f"Error submitting feedback: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error submitting feedback: {str(e)}"
        )

@router.post("/document-query", response_model=FileQueryResponse)
async def query_document(
    request: FileQueryRequest,
    current_user: User = Depends(deps.get_current_active_user)
):
    """
    Query a document using RAG with the FileProcessorAgent.
    """
    try:
        file_processor = FileProcessorAgent()
        
        # For a query, we need to simulate the document context
        # In a real implementation, this would retrieve the document by ID
        query_message = f"Answer this question about the document: {request.query}"
        
        response = await file_processor.process_file(
            message=query_message,
            model_name=request.model_name
        )
        
        return {
            "answer": response,
            "model_used": request.model_name,
            "source_documents": []  # In a real implementation, this would list document chunks used
        }
    except Exception as e:
        logger.error(f"Error querying document: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error querying document: {str(e)}"
        ) 