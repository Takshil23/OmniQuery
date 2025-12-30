from pydantic import BaseModel, UUID4, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

class FileBase(BaseModel):
    filename: str
    file_type: str

class FileCreate(FileBase):
    content_type: Optional[str] = None
    file_size: Optional[int] = None

class FileResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    file_url: Optional[str] = None
    content_type: Optional[str] = None
    file_size: Optional[int] = None
    status: Optional[str] = "uploaded"
    created_at: datetime
    processed: Optional[bool] = False
    
    class Config:
        orm_mode = True

class FileUploadResponse(BaseModel):
    success: bool
    file_id: str
    filename: str
    message: str

class PDFDocument(BaseModel):
    """Schema for a processed PDF document"""
    filename: str
    content: str
    size: int
    extraction_method: Optional[str] = None
    error: Optional[str] = None

class MultiPDFResponse(BaseModel):
    """Schema for the response from processing multiple PDFs"""
    success: bool
    documents: List[PDFDocument]
    total_count: int

class FileProcessingResponse(BaseModel):
    """Response for file processing operations"""
    success: bool
    message: str
    file_id: Optional[str] = None
    status: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class FileInfo(BaseModel):
    """File information schema"""
    id: str
    name: str
    path: str
    size: int
    created_at: str
    updated_at: str
    type: str

class FileDelete(BaseModel):
    """File deletion response schema"""
    success: bool
    message: str 