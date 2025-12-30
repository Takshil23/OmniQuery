from fastapi import APIRouter, HTTPException, status, WebSocket, WebSocketDisconnect, Depends, File, Form, UploadFile
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import json
import uuid
from datetime import datetime
from sqlalchemy.orm import Session
import os

from app.schemas.chat import MessageCreate, MessageResponse, ChatSessionResponse, ChatSessionCreate, ChatSessionUpdate
from app.models.chat import ChatSession, ChatMessage
from app.db.session import get_db
from app.agents import CrewManager
from app.services.chat_service import ChatService
from app.api.deps import get_current_user, get_current_user_ws
from app.models.user import User
from app.services.vector_store import add_document_to_store

router = APIRouter()

# Store active WebSocket connections
active_connections: Dict[str, WebSocket] = {}

@router.post("/send", response_model=MessageResponse)
async def send_message(
    message: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Send a message to the AI system and get a response with chat memory/context.
    """
    # Create or get chat session
    session_id = message.session_id or uuid.uuid4()
    
    if not message.session_id:
        # Create new session with a title based on message content
        title = message.content[:30] + "..." if len(message.content) > 30 else message.content
        session_data = ChatSessionCreate(title=title)
        chat_session = await ChatService.create_session(db, current_user.id, session_data)
        session_id = chat_session.id
    else:
        # Check if session exists
        chat_session = await ChatService.get_session(db, session_id)
        if not chat_session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found"
            )
    
    # Save user message
    user_message_data = {
        "id": uuid.uuid4(),
        "session_id": session_id,
        "user_id": current_user.id,
        "content": message.content,
        "role": "user"
    }
    user_message = await ChatService.create_message(db, user_message_data)
    
    # Get chat history for context (last 10 messages to avoid token limits)
    chat_history = await ChatService.get_messages_by_session(db, session_id, limit=10)
    
    # Build context from chat history
    context_messages = []
    for hist_message in chat_history:
        if hist_message.role == "user":
            context_messages.append(f"User: {hist_message.content}")
        else:
            context_messages.append(f"Assistant: {hist_message.content}")
    
    # Add current message
    context_messages.append(f"User: {message.content}")
    
    # Join context messages
    conversation_context = "\n".join(context_messages)
    
    # Process with AI using context
    crew_manager = CrewManager()
    
    # Generate AI response with conversation context
    response_content = await crew_manager.process_message_with_context(
        message.content,
        str(session_id),
        conversation_context,
        premium_model=False
    )
    
    # Save AI response
    ai_message_data = {
        "id": uuid.uuid4(),
        "session_id": session_id,
        "user_id": None,  # AI response has no user_id
        "content": response_content,
        "role": "assistant"
    }
    ai_message = await ChatService.create_message(db, ai_message_data)
    
    return MessageResponse(
        id=str(ai_message.id),
        session_id=str(ai_message.session_id),
        content=ai_message.content,
        role=ai_message.role,
        created_at=ai_message.created_at
    )

@router.get("/sessions", response_model=List[ChatSessionResponse])
async def list_sessions(
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    List all chat sessions for the current user.
    """
    sessions = await ChatService.get_sessions_by_user(db, current_user.id, skip, limit)
    return [
        ChatSessionResponse(
            id=str(session.id),
            title=session.title,
            created_at=session.created_at,
            updated_at=session.updated_at
        ) for session in sessions
    ]

@router.get("/sessions/{session_id}/messages", response_model=List[MessageResponse])
async def get_session_messages(
    session_id: uuid.UUID,
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all messages for a specific chat session.
    """
    chat_session = await ChatService.get_session(db, session_id)
    if not chat_session or chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Get messages for this session
    messages = await ChatService.get_messages_by_session(db, session_id, skip, limit)
    
    return [
        MessageResponse(
            id=str(message.id),
            session_id=str(message.session_id),
            content=message.content,
            role=message.role,
            created_at=message.created_at
        ) for message in messages
    ]

@router.put("/sessions/{session_id}", response_model=ChatSessionResponse)
async def update_session(
    session_id: uuid.UUID,
    data: ChatSessionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Update a chat session title.
    """
    # Check if session exists and belongs to user
    chat_session = await ChatService.get_session(db, session_id)
    if not chat_session or chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Update session
    updated_session = await ChatService.update_session(db, session_id, data)
    
    return ChatSessionResponse(
        id=str(updated_session.id),
        title=updated_session.title,
        created_at=updated_session.created_at,
        updated_at=updated_session.updated_at
    )

@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(
    session_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Delete a chat session and all its messages.
    """
    # Check if session exists and belongs to user
    chat_session = await ChatService.get_session(db, session_id)
    if not chat_session or chat_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Delete session
    await ChatService.delete_session(db, session_id)
    
    return None

@router.websocket("/ws/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket, 
    session_id: str,
    db: Session = Depends(get_db)
):
    """
    WebSocket endpoint for real-time chat.
    """
    # Accept the connection
    await websocket.accept()
    
    try:
        # Authenticate user
        user = await get_current_user_ws(websocket, db)
        if not user:
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Store the connection
        connection_id = f"user_{user.id}_{session_id}"
        active_connections[connection_id] = websocket
        
        # Verify session exists
        session_uuid = uuid.UUID(session_id)
        chat_session = await ChatService.get_session(db, session_uuid)
        
        # Verify session belongs to user or create new session
        if not chat_session:
            # Create new session with default title
            session_data = ChatSessionCreate(title="New Chat Session")
            chat_session = await ChatService.create_session(db, user.id, session_data)
            session_uuid = chat_session.id
        elif chat_session.user_id != user.id:
            # User doesn't own this session
            await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
            return
        
        # Listen for messages
        while True:
            # Receive and parse message
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Save user message
            user_message_data = {
                "id": uuid.uuid4(),
                "session_id": session_uuid,
                "user_id": user.id,
                "content": message_data["content"],
                "role": "user"
            }
            user_message = await ChatService.create_message(db, user_message_data)
            
            # Process with AI
            crew_manager = CrewManager()
            
            # Get chat history for context (last 10 messages to avoid token limits)
            chat_history = await ChatService.get_messages_by_session(db, session_uuid, limit=10)
            
            # Build context from chat history
            context_messages = []
            for hist_message in chat_history:
                if hist_message.role == "user":
                    context_messages.append(f"User: {hist_message.content}")
                else:
                    context_messages.append(f"Assistant: {hist_message.content}")
            
            # Add current message
            context_messages.append(f"User: {message_data['content']}")
            
            # Join context messages
            conversation_context = "\n".join(context_messages)
            
            # Generate AI response with conversation context
            response_content = await crew_manager.process_message_with_context(
                message_data["content"],
                str(session_uuid),
                conversation_context,
                premium_model=False
            )
            
            # Save AI response
            ai_message_data = {
                "id": uuid.uuid4(),
                "session_id": session_uuid,
                "user_id": None,
                "content": response_content,
                "role": "assistant"
            }
            ai_message = await ChatService.create_message(db, ai_message_data)
            
            # Send response back to client
            response = {
                "id": str(ai_message.id),
                "session_id": str(ai_message.session_id),
                "content": ai_message.content,
                "role": ai_message.role,
                "created_at": ai_message.created_at.isoformat()
            }
            
            await websocket.send_text(json.dumps(response))
            
    except WebSocketDisconnect:
        # Remove connection
        if connection_id in active_connections:
            del active_connections[connection_id]
    except Exception as e:
        # Log error and close connection
        print(f"WebSocket error: {str(e)}")
        if connection_id in active_connections:
            del active_connections[connection_id] 

@router.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...),
    session_id: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Upload a document for processing and add it to the chat context.
    """
    # Validate file type
    allowed_types = ['.pdf', '.txt', '.docx', '.md']
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file_extension} not supported. Allowed types: {', '.join(allowed_types)}"
        )
    
    try:
        # Save file temporarily
        file_path = f"uploads/{uuid.uuid4()}{file_extension}"
        os.makedirs("uploads", exist_ok=True)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process document based on type
        if file_extension == '.pdf':
            # Use PyPDF2 or similar for PDF processing
            import PyPDF2
            with open(file_path, 'rb') as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                text_content = ""
                for page in pdf_reader.pages:
                    text_content += page.extract_text() + "\n"
        elif file_extension == '.txt':
            with open(file_path, 'r', encoding='utf-8') as txt_file:
                text_content = txt_file.read()
        elif file_extension == '.docx':
            from docx import Document
            doc = Document(file_path)
            text_content = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        elif file_extension == '.md':
            with open(file_path, 'r', encoding='utf-8') as md_file:
                text_content = md_file.read()
        
        # Clean up temporary file
        os.remove(file_path)
        
        # Create or get session
        if not session_id:
            title = f"Document Analysis: {file.filename}"
            session_data = ChatSessionCreate(title=title)
            chat_session = await ChatService.create_session(db, current_user.id, session_data)
            session_id = str(chat_session.id)
        
        # Save document content as a system message
        document_message_data = {
            "id": uuid.uuid4(),
            "session_id": session_id,
            "user_id": None,
            "content": f"Document uploaded: {file.filename}\n\nContent:\n{text_content[:2000]}...",  # Truncate for display
            "role": "system"
        }
        await ChatService.create_message(db, document_message_data)
        
        # Add document to vector store for RAG
        add_document_to_store(
            text_content,
            metadata={
                "filename": file.filename,
                "session_id": session_id,
                "upload_time": datetime.now().isoformat(),
                "file_type": file_extension
            }
        )
        
        # Generate AI response about the document
        crew_manager = CrewManager()
        response_content = await crew_manager.process_message_with_context(
            f"I've uploaded a document called '{file.filename}'. Please analyze it and provide insights.",
            session_id,
            f"Document: {file.filename}\nContent: {text_content}",
            premium_model=False
        )
        
        # Save AI response
        ai_message_data = {
            "id": uuid.uuid4(),
            "session_id": session_id,
            "user_id": None,
            "content": response_content,
            "role": "assistant"
        }
        ai_message = await ChatService.create_message(db, ai_message_data)
        
        return {
            "message": "Document uploaded and processed successfully",
            "session_id": session_id,
            "filename": file.filename,
            "analysis": response_content
        }
        
    except Exception as e:
        # Clean up file if it exists
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing document: {str(e)}"
        ) 