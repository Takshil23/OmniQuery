from typing import List, Optional
from pydantic import BaseModel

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