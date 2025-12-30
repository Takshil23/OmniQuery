from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import UUID4
import os
from datetime import datetime
import uuid
from loguru import logger
import httpx
from bs4 import BeautifulSoup
import tempfile
import shutil
import fitz  # PyMuPDF
import traceback

from app.models.user import User
from app.models.file import UserFile
from app.db.session import get_db
from app.api import deps
from app.services.cloudinary_service import CloudinaryService
import app.schemas.file as schemas

router = APIRouter()

# Mock S3 configuration (in production, use environment variables)
S3_BUCKET_NAME = "omniquery-files"
S3_REGION = "us-east-1"

# Initialize Cloudinary service
cloudinary_service = CloudinaryService(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET")
)

@router.post("/upload", response_model=schemas.FileResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Upload a file to Cloudinary and store metadata in the database.
    
    Supports:
    - PDFs (application/pdf)
    - Images (image/*)
    - Videos (video/*)
    
    Maximum file size: 10MB
    """
    try:
        # Validate file type
        allowed_types = ["application/pdf", "image/", "video/"]
        if not any(file.content_type.startswith(t) or file.content_type == t for t in allowed_types):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type {file.content_type} not allowed. Allowed types: PDF, images, videos"
            )
        
        # Upload to Cloudinary
        upload_result = await cloudinary_service.upload_file(file)
        
        # Create database entry
        file_type = "pdf" if file.content_type == "application/pdf" else (
            "image" if file.content_type.startswith("image/") else "video"
        )
        
        db_file = UserFile(
            user_id=current_user.id,
            file_url=upload_result["url"],
            public_id=upload_result["public_id"],
            file_type=file_type,
            format=upload_result.get("format", ""),
            resource_type=upload_result["resource_type"]
        )
        
        db.add(db_file)
        db.commit()
        db.refresh(db_file)
        
        logger.info(f"File uploaded successfully: {db_file.id} by user {current_user.id}")
        
        return schemas.FileResponse(
            id=db_file.id,
            file_url=db_file.file_url,
            file_type=db_file.file_type,
            created_at=db_file.created_at
        )
    
    except HTTPException as e:
        logger.error(f"HTTP error during file upload: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading file: {str(e)}"
        )

@router.get("/{file_id}", response_model=schemas.FileResponse)
async def get_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Get file metadata by ID.
    Only the owner can access their files.
    """
    db_file = db.query(UserFile).filter(UserFile.id == file_id).first()
    
    if not db_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Only allow the owner to access their files
    if db_file.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this file"
        )
    
    return schemas.FileResponse(
        id=db_file.id,
        file_url=db_file.file_url,
        file_type=db_file.file_type,
        created_at=db_file.created_at
    )

@router.get("/", response_model=List[schemas.FileResponse])
async def list_files(
    skip: int = 0,
    limit: int = 100,
    file_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    List files belonging to the current user.
    Optional filtering by file_type.
    """
    query = db.query(UserFile).filter(UserFile.user_id == current_user.id)
    
    if file_type:
        query = query.filter(UserFile.file_type == file_type)
    
    files = query.offset(skip).limit(limit).all()
    
    return [
        schemas.FileResponse(
            id=file.id,
            file_url=file.file_url,
            file_type=file.file_type,
            created_at=file.created_at
        ) for file in files
    ]

@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_file(
    file_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Delete a file (both from Cloudinary and the database).
    Only the owner can delete their files.
    """
    db_file = db.query(UserFile).filter(UserFile.id == file_id).first()
    
    if not db_file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Only allow the owner to delete their files
    if db_file.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this file"
        )
    
    try:
        # Delete from Cloudinary
        await cloudinary_service.delete_file(db_file.public_id, db_file.resource_type)
        
        # Delete from database
        db.delete(db_file)
        db.commit()
        
        logger.info(f"File deleted successfully: {file_id} by user {current_user.id}")
        
        return None
    except Exception as e:
        logger.error(f"Error deleting file: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting file: {str(e)}"
        )

async def process_file_background(file_id: str, file_type: str, db: Session):
    """
    Background task to process a file.
    """
    # Get file from database
    file_record = db.query(UserFile).filter(UserFile.id == uuid.UUID(file_id)).first()
    if not file_record:
        return
    
    # Process file using FileProcessorAgent
    processor = FileProcessorAgent()
    
    # In a real implementation, this would:
    # 1. Download the file from S3
    # 2. Extract text from PDF/video
    # 3. Index the text for search
    
    # For demo, we'll simulate processing
    file_record.processed = True
    db.commit()

async def extract_text_with_pymupdf(pdf_path: str) -> str:
    """
    Fallback method to extract text from PDF using PyMuPDF if GROBID fails
    """
    try:
        doc = fitz.open(pdf_path)
        text_content = ""
        
        # Iterate through each page
        for page_num, page in enumerate(doc):
            # Add page number as a heading
            text_content += f"\n## Page {page_num + 1}\n\n"
            
            # Extract text from page
            page_text = page.get_text("text")
            
            # Try to identify paragraphs (simple heuristic: lines separated by blank lines)
            paragraphs = []
            current_paragraph = []
            
            for line in page_text.split('\n'):
                if line.strip():
                    current_paragraph.append(line.strip())
                elif current_paragraph:
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = []
            
            # Add any remaining paragraph
            if current_paragraph:
                paragraphs.append(' '.join(current_paragraph))
            
            # Add paragraphs to text content
            for paragraph in paragraphs:
                text_content += f"{paragraph}\n\n"
        
        return text_content.strip()
    
    except Exception as e:
        logger.error(f"Error extracting text with PyMuPDF: {str(e)}")
        return f"Error extracting text: {str(e)}"

@router.post("/process-multiple-pdfs/", response_model=schemas.MultiPDFResponse)
async def process_multiple_pdfs(
    files: List[UploadFile] = File(...),
    current_user: User = Depends(deps.get_current_active_user),
    use_grobid: bool = True,
    db: Session = Depends(get_db)
):
    """
    Process multiple PDF files using GROBID for text extraction.
    Fallback to PyMuPDF if GROBID is not available or if use_grobid=False.
    """
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
    GROBID_URL = "http://localhost:8070/api/processFulltextDocument"
    
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No files provided"
        )
    
    # Validate all files before processing
    for file in files:
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File {file.filename} is not a PDF"
            )
        
        # Read file content to check size
        content = await file.read()
        await file.seek(0)  # Reset file cursor after reading
        
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File {file.filename} exceeds maximum size of 50MB"
            )
    
    # Process each file
    result_documents = []
    
    for file in files:
        # Create a temporary file to store the PDF
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            # Write the uploaded file content to the temporary file
            shutil.copyfileobj(file.file, temp_file)
            temp_file_path = temp_file.name

        try:
            text_content = ""
            extraction_method = "unknown"
            
            # Try GROBID first if enabled
            if use_grobid:
                try:
                    # Call GROBID to process the PDF
                    with open(temp_file_path, 'rb') as pdf_file:
                        async with httpx.AsyncClient(timeout=60.0) as client:
                            try:
                                response = await client.post(
                                    GROBID_URL,
                                    files={"input": (file.filename, pdf_file, "application/pdf")}
                                )
                                response.raise_for_status()
                                
                                # Parse the TEI XML response using BeautifulSoup
                                soup = BeautifulSoup(response.text, 'xml')
                                
                                # Extract the body text, ignoring metadata
                                body = soup.find('body')
                                
                                if body:
                                    # Extract all text from body elements
                                    for div in body.find_all('div'):
                                        # Get headings
                                        headings = div.find_all(['head'])
                                        for head in headings:
                                            text_content += f"\n## {head.get_text().strip()}\n\n"
                                        
                                        # Get paragraphs
                                        paragraphs = div.find_all(['p'])
                                        for p in paragraphs:
                                            text_content += f"{p.get_text().strip()}\n\n"
                                    
                                    extraction_method = "grobid"
                                else:
                                    # If no body was found, fall back to PyMuPDF
                                    logger.warning(f"No body found in GROBID output for {file.filename}, falling back to PyMuPDF")
                                    text_content = await extract_text_with_pymupdf(temp_file_path)
                                    extraction_method = "pymupdf_fallback"
                            except httpx.HTTPError as e:
                                logger.error(f"Error calling GROBID: {str(e)}, falling back to PyMuPDF")
                                text_content = await extract_text_with_pymupdf(temp_file_path)
                                extraction_method = "pymupdf_fallback"
                except Exception as e:
                    logger.error(f"Error with GROBID processing: {str(e)}, falling back to PyMuPDF")
                    text_content = await extract_text_with_pymupdf(temp_file_path)
                    extraction_method = "pymupdf_fallback"
            else:
                # Use PyMuPDF directly if GROBID is disabled
                text_content = await extract_text_with_pymupdf(temp_file_path)
                extraction_method = "pymupdf"
            
            # Clean up any excess newlines
            text_content = text_content.strip()
            
            # Add document to results
            result_documents.append({
                "filename": file.filename,
                "content": text_content,
                "size": len(text_content),
                "extraction_method": extraction_method
            })
                
        except Exception as e:
            logger.error(f"Error processing PDF file {file.filename}: {str(e)}")
            result_documents.append({
                "filename": file.filename,
                "content": f"Error processing file: {str(e)}",
                "size": 0,
                "error": str(e),
                "extraction_method": "failed"
            })
        finally:
            # Clean up temporary file
            try:
                os.unlink(temp_file_path)
            except Exception as e:
                logger.error(f"Error removing temporary file: {str(e)}")
    
    # Create database entries for processed files
    for doc in result_documents:
        if "error" not in doc:
            # Create a file record in the database
            db_file = UserFile(
                filename=doc["filename"],
                file_type="pdf",
                file_size=doc["size"],
                content_type="application/pdf",
                user_id=current_user.id,
                status="processed",
                processed=True,
                extracted_text=doc["content"],
                metadata={"extraction_method": doc.get("extraction_method", "unknown")}
            )
            db.add(db_file)
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database error: {str(e)}")
    
    return {
        "success": True,
        "documents": result_documents,
        "total_count": len(result_documents)
    } 