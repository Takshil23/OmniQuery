from typing import Optional, Dict, List, Any
from loguru import logger
import os
import tempfile
import uuid
import json
import httpx
from enum import Enum
import re
import numpy as np
import traceback
from datetime import datetime
from langchain.vectorstores import FAISS
from langchain.embeddings import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.docstore.document import Document
from bs4 import BeautifulSoup

# For PDF processing
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    logger.warning("PyPDF2 not available, PDF processing will use LLM fallback")

# For docx processing
try:
    import docx
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    logger.warning("python-docx not available, DOCX processing will use LLM fallback")

# For OCR
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    logger.warning("Tesseract/PIL not available, OCR will use LLM fallback")

from .base_agent import BaseAgent
from .grobid_processor_agent import GrobidProcessorAgent

class FileType(str, Enum):
    PDF = "pdf"
    TXT = "txt"
    DOCX = "docx"
    IMAGE = "image"
    CSV = "csv"
    EXCEL = "excel"
    UNKNOWN = "unknown"

class FileProcessor:
    """Processes files locally without using LLMs when possible"""
    
    def __init__(self, llm_fallback=None):
        """
        Initialize the file processor
        
        Args:
            llm_fallback: LLM to use as a fallback when local processing fails
        """
        self.llm_fallback = llm_fallback
    
    def detect_file_type(self, file_path: str) -> FileType:
        """
        Detect the type of a file based on extension and content
        
        Args:
            file_path: Path to the file
            
        Returns:
            FileType: The detected file type
        """
        # Get extension
        _, ext = os.path.splitext(file_path)
        ext = ext.lower().lstrip('.')
        
        # Match extension to file type
        if ext == 'pdf':
            return FileType.PDF
        elif ext == 'txt':
            return FileType.TXT
        elif ext in ['docx', 'doc']:
            return FileType.DOCX
        elif ext in ['jpg', 'jpeg', 'png', 'bmp', 'tiff']:
            return FileType.IMAGE
        elif ext == 'csv':
            return FileType.CSV
        elif ext in ['xls', 'xlsx']:
            return FileType.EXCEL
        else:
            return FileType.UNKNOWN
    
    def process_file(self, file_path: str, file_content: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a file and extract its content and metadata
        
        Args:
            file_path: Path to the file
            file_content: File content if already loaded
            
        Returns:
            Dict[str, Any]: Extracted content and metadata
        """
        try:
            # Detect file type
            file_type = self.detect_file_type(file_path)
            
            # Process based on file type
            if file_type == FileType.PDF and PDF_AVAILABLE:
                return self._process_pdf(file_path)
            elif file_type == FileType.TXT:
                return self._process_txt(file_path, file_content)
            elif file_type == FileType.DOCX and DOCX_AVAILABLE:
                return self._process_docx(file_path)
            elif file_type == FileType.IMAGE and OCR_AVAILABLE:
                return self._process_image(file_path)
            else:
                # Fall back to LLM if local processing not available
                if self.llm_fallback:
                    return self._process_with_llm(file_path, file_content, file_type)
                else:
                    raise ValueError(f"No processor available for file type {file_type}")
        except Exception as e:
            logger.error(f"Error processing file: {str(e)}")
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": str(e)
            }
    
    def _process_txt(self, file_path: str, file_content: Optional[str] = None) -> Dict[str, Any]:
        """Process a text file"""
        try:
            # Load content if not provided
            if not file_content:
                with open(file_path, 'r', encoding='utf-8') as f:
                    file_content = f.read()
            
            # Extract basic metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "file_size": len(file_content),
                "line_count": file_content.count('\n') + 1,
                "word_count": len(file_content.split()),
                "processed_at": datetime.now().isoformat()
            }
            
            # Extract key information
            paragraphs = self._split_into_paragraphs(file_content)
            key_sentences = self._extract_key_sentences(file_content)
            
            return {
                "success": True,
                "content": file_content,
                "metadata": metadata,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing text file: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, file_content, FileType.TXT)
            else:
                raise
    
    def _process_pdf(self, file_path: str) -> Dict[str, Any]:
        """Process a PDF file"""
        try:
            pdf_text = ""
            metadata = {}
            
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                
                # Extract metadata
                metadata = {
                    "file_name": os.path.basename(file_path),
                    "page_count": len(pdf_reader.pages),
                    "processed_at": datetime.now().isoformat()
                }
                
                # Extract PDF info if available
                if pdf_reader.metadata:
                    for key, value in pdf_reader.metadata.items():
                        if key.startswith('/'):
                            clean_key = key[1:].lower()
                            metadata[clean_key] = str(value)
                
                # Extract text from each page
                pages = []
                for i, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        pdf_text += page_text + "\n\n"
                        pages.append({
                            "page_number": i + 1,
                            "content": page_text,
                            "word_count": len(page_text.split())
                        })
            
            # Extract key information
            paragraphs = self._split_into_paragraphs(pdf_text)
            key_sentences = self._extract_key_sentences(pdf_text)
            
            return {
                "success": True,
                "content": pdf_text,
                "metadata": metadata,
                "pages": pages,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing PDF file: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, None, FileType.PDF)
            else:
                raise
    
    def _process_docx(self, file_path: str) -> Dict[str, Any]:
        """Process a DOCX file"""
        try:
            doc = docx.Document(file_path)
            
            # Extract full text
            docx_text = "\n".join([para.text for para in doc.paragraphs if para.text])
            
            # Extract metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "paragraph_count": len(doc.paragraphs),
                "processed_at": datetime.now().isoformat()
            }
            
            # Extract document properties if available
            if doc.core_properties:
                props = doc.core_properties
                if props.author:
                    metadata["author"] = props.author
                if props.created:
                    metadata["created"] = props.created.isoformat()
                if props.modified:
                    metadata["modified"] = props.modified.isoformat()
                if props.title:
                    metadata["title"] = props.title
            
            # Extract structure
            paragraphs = []
            for i, para in enumerate(doc.paragraphs):
                if para.text:
                    paragraphs.append({
                        "index": i,
                        "content": para.text,
                        "style": para.style.name if para.style else "Normal"
                    })
            
            key_sentences = self._extract_key_sentences(docx_text)
            
            return {
                "success": True,
                "content": docx_text,
                "metadata": metadata,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing DOCX file: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, None, FileType.DOCX)
            else:
                raise
    
    def _process_image(self, file_path: str) -> Dict[str, Any]:
        """Process an image file using OCR"""
        try:
            # Open the image
            img = Image.open(file_path)
            
            # Extract metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "format": img.format,
                "size": img.size,
                "mode": img.mode,
                "processed_at": datetime.now().isoformat()
            }
            
            # Extract text using OCR
            extracted_text = pytesseract.image_to_string(img)
            
            # Split into paragraphs and extract key sentences
            paragraphs = self._split_into_paragraphs(extracted_text)
            key_sentences = self._extract_key_sentences(extracted_text)
            
            return {
                "success": True,
                "content": extracted_text,
                "metadata": metadata,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing image file with OCR: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, None, FileType.IMAGE)
            else:
                raise
    
    def _process_with_llm(self, file_path: str, file_content: Optional[str], file_type: FileType) -> Dict[str, Any]:
        """Process a file using LLM as a fallback"""
        try:
            # Load content if not provided and it's a text file
            if not file_content and file_type == FileType.TXT:
                with open(file_path, 'r', encoding='utf-8') as f:
                    file_content = f.read()
            
            # Create a prompt for the LLM to extract information
            prompt = f"""
            Extract key information from the following {file_type.value} file.
            File name: {os.path.basename(file_path)}
            
            Please extract:
            1. Main topics or themes
            2. Key entities mentioned
            3. Important dates or numeric values
            4. Summary of the content
            
            Content: {file_content if file_content else '[File content not available as text]'}
            """
            
            # Call LLM to process the content
            response = self.llm_fallback(prompt)
            
            # Basic metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "file_type": file_type.value,
                "processed_at": datetime.now().isoformat(),
                "processing_method": "llm_fallback"
            }
            
            return {
                "success": True,
                "metadata": metadata,
                "llm_extraction": response,
                "content": file_content if file_content else "Content not available as text"
            }
        except Exception as e:
            logger.error(f"Error using LLM fallback: {str(e)}")
            return {
                "success": False,
                "error": f"Error in LLM fallback: {str(e)}"
            }
    
    def _split_into_paragraphs(self, text: str) -> List[str]:
        """Split text into paragraphs"""
        # Split on double newlines to separate paragraphs
        paragraphs = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
        return paragraphs
    
    def _extract_key_sentences(self, text: str) -> List[str]:
        """Extract key sentences based on simple heuristics"""
        # Split into sentences
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', text) if s.strip()]
        
        # Simple heuristics to identify key sentences
        key_sentences = []
        for sentence in sentences:
            words = sentence.split()
            # Key sentence indicators
            if len(words) > 5 and len(words) < 30:  # Reasonable length
                # Check for indicators of important content
                indicators = [
                    "important", "key", "significant", "essential", "crucial",
                    "main", "primary", "major", "fundamental", "critical",
                    "in conclusion", "therefore", "thus", "summary", "in summary"
                ]
                contains_indicator = any(indicator in sentence.lower() for indicator in indicators)
                
                # Check for capital letters and numbers (might indicate entities and values)
                contains_capitals = sum(1 for c in sentence if c.isupper()) > 2
                contains_numbers = any(c.isdigit() for c in sentence)
                
                if contains_indicator or (contains_capitals and contains_numbers):
                    key_sentences.append(sentence)
        
        # If no key sentences found with heuristics, pick the first sentence and any that contain numbers
        if not key_sentences and sentences:
            key_sentences.append(sentences[0])
            for sentence in sentences[1:]:
                if any(c.isdigit() for c in sentence) and sentence not in key_sentences:
                    key_sentences.append(sentence)
        
        return key_sentences[:5]  # Limit to top 5 key sentences

class FileProcessorAgent(BaseAgent):
    """
    This agent is responsible for processing files of different types.
    
    It converts files to text that can be used by other agents, and
    optionally extracts metadata and structure where possible.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "FileProcessorAgent"
        self.grobid_processor = GrobidProcessorAgent()
        # In-memory storage for processed documents (in production, use a database)
        self.documents: Dict[str, Dict] = {}
        # In-memory vector stores (in production, use a persistent vector DB)
        self.vector_stores: Dict[str, Any] = {}
    
    async def process_file(self, file_obj):
        """
        Process a file and return its content and metadata.
        
        Args:
            file_obj: A dictionary containing file information
                - id: The file ID
                - name: The file name
                - path: The file path
                - type: The MIME type
            
        Returns:
            A dictionary with the processed content and metadata
        """
        try:
            file_path = file_obj["path"]
            file_type = file_obj["type"]
            
            logger.info(f"Processing file: {file_obj['name']} ({file_type})")
            
            # Process based on file type
            if file_type == "application/pdf":
                return await self._process_pdf(file_path)
            elif file_type.startswith("text/"):
                return await self._process_text(file_path)
            elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                return await self._process_docx(file_path)
            else:
                return {
                    "success": False,
                    "error": f"Unsupported file type: {file_type}"
                }
        except Exception as e:
            logger.error(f"Error processing file: {str(e)}")
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": f"Error processing file: {str(e)}"
            }
    
    async def _process_pdf(self, file_path):
        """
        Process a PDF file, trying GROBID first and falling back to basic extraction.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            A dictionary with the processed content and metadata
        """
        try:
            # First try processing with GROBID
            try:
                grobid_result = await self.grobid_processor.process_pdf(file_path)
                
                # If GROBID succeeded, return the result
                if grobid_result["success"]:
                    logger.info(f"Successfully processed PDF with GROBID: {file_path}")
                    return grobid_result
                else:
                    logger.warning(f"GROBID processing failed, falling back to basic extraction: {file_path}")
                    logger.warning(f"GROBID error: {grobid_result.get('error', 'Unknown error')}")
            except Exception as e:
                logger.warning(f"Error in GROBID processing, falling back to basic extraction: {str(e)}")
            
            # Fall back to basic PDF extraction
            return await self._process_pdf_basic(file_path)
            
        except Exception as e:
            logger.error(f"Error processing PDF: {str(e)}")
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": f"Error processing PDF: {str(e)}"
            }
    
    async def _process_pdf_basic(self, file_path):
        """
        Process a PDF file using PyPDF2 for basic text extraction.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            A dictionary with the processed content and metadata
        """
        # Existing PDF processing code
        try:
            pdf_text = ""
            metadata = {}
            
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                
                # Extract metadata
                metadata = {
                    "file_name": os.path.basename(file_path),
                    "page_count": len(pdf_reader.pages),
                    "processed_at": datetime.now().isoformat()
                }
                
                # Extract PDF info if available
                if pdf_reader.metadata:
                    for key, value in pdf_reader.metadata.items():
                        if key.startswith('/'):
                            clean_key = key[1:].lower()
                            metadata[clean_key] = str(value)
                
                # Extract text from each page
                pages = []
                for i, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        pdf_text += page_text + "\n\n"
                        pages.append({
                            "page_number": i + 1,
                            "content": page_text,
                            "word_count": len(page_text.split())
                        })
            
            # Extract key information
            paragraphs = self._split_into_paragraphs(pdf_text)
            key_sentences = self._extract_key_sentences(pdf_text)
            
            return {
                "success": True,
                "content": pdf_text,
                "metadata": metadata,
                "pages": pages,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing PDF file: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, None, FileType.PDF)
            else:
                raise
    
    async def _process_text(self, file_path: str):
        """Process a text file"""
        try:
            # Load content if not provided
            with open(file_path, 'r', encoding='utf-8') as f:
                file_content = f.read()
            
            # Extract basic metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "file_size": len(file_content),
                "line_count": file_content.count('\n') + 1,
                "word_count": len(file_content.split()),
                "processed_at": datetime.now().isoformat()
            }
            
            # Extract key information
            paragraphs = self._split_into_paragraphs(file_content)
            key_sentences = self._extract_key_sentences(file_content)
            
            return {
                "success": True,
                "content": file_content,
                "metadata": metadata,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing text file: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, None, FileType.TXT)
            else:
                raise
    
    async def _process_docx(self, file_path: str):
        """Process a DOCX file"""
        try:
            doc = docx.Document(file_path)
            
            # Extract full text
            docx_text = "\n".join([para.text for para in doc.paragraphs if para.text])
            
            # Extract metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "paragraph_count": len(doc.paragraphs),
                "processed_at": datetime.now().isoformat()
            }
            
            # Extract document properties if available
            if doc.core_properties:
                props = doc.core_properties
                if props.author:
                    metadata["author"] = props.author
                if props.created:
                    metadata["created"] = props.created.isoformat()
                if props.modified:
                    metadata["modified"] = props.modified.isoformat()
                if props.title:
                    metadata["title"] = props.title
            
            # Extract structure
            paragraphs = []
            for i, para in enumerate(doc.paragraphs):
                if para.text:
                    paragraphs.append({
                        "index": i,
                        "content": para.text,
                        "style": para.style.name if para.style else "Normal"
                    })
            
            key_sentences = self._extract_key_sentences(docx_text)
            
            return {
                "success": True,
                "content": docx_text,
                "metadata": metadata,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing DOCX file: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, None, FileType.DOCX)
            else:
                raise
    
    async def _process_image(self, file_path: str):
        """Process an image file using OCR"""
        try:
            # Open the image
            img = Image.open(file_path)
            
            # Extract metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "format": img.format,
                "size": img.size,
                "mode": img.mode,
                "processed_at": datetime.now().isoformat()
            }
            
            # Extract text using OCR
            extracted_text = pytesseract.image_to_string(img)
            
            # Split into paragraphs and extract key sentences
            paragraphs = self._split_into_paragraphs(extracted_text)
            key_sentences = self._extract_key_sentences(extracted_text)
            
            return {
                "success": True,
                "content": extracted_text,
                "metadata": metadata,
                "paragraphs": paragraphs,
                "key_sentences": key_sentences
            }
        except Exception as e:
            logger.error(f"Error processing image file with OCR: {str(e)}")
            # Fall back to LLM if there's an error
            if self.llm_fallback:
                return self._process_with_llm(file_path, None, FileType.IMAGE)
            else:
                raise
    
    async def _process_with_llm(self, file_path: str, file_content: Optional[str], file_type: FileType) -> Dict[str, Any]:
        """Process a file using LLM as a fallback"""
        try:
            # Load content if not provided and it's a text file
            if not file_content and file_type == FileType.TXT:
                with open(file_path, 'r', encoding='utf-8') as f:
                    file_content = f.read()
            
            # Create a prompt for the LLM to extract information
            prompt = f"""
            Extract key information from the following {file_type.value} file.
            File name: {os.path.basename(file_path)}
            
            Please extract:
            1. Main topics or themes
            2. Key entities mentioned
            3. Important dates or numeric values
            4. Summary of the content
            
            Content: {file_content if file_content else '[File content not available as text]'}
            """
            
            # Call LLM to process the content
            response = self.llm_fallback(prompt)
            
            # Basic metadata
            metadata = {
                "file_name": os.path.basename(file_path),
                "file_type": file_type.value,
                "processed_at": datetime.now().isoformat(),
                "processing_method": "llm_fallback"
            }
            
            return {
                "success": True,
                "metadata": metadata,
                "llm_extraction": response,
                "content": file_content if file_content else "Content not available as text"
            }
        except Exception as e:
            logger.error(f"Error using LLM fallback: {str(e)}")
            return {
                "success": False,
                "error": f"Error in LLM fallback: {str(e)}"
            }
    
    async def _create_vector_store(self, doc_id: str, content: str):
        """Create a vector store for document content to enable semantic search"""
        
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100
        )
        chunks = text_splitter.split_text(content)
        
        # Create documents for vector store
        docs = [Document(page_content=chunk, metadata={"doc_id": doc_id}) for chunk in chunks]
        
        # Create vector store
        # In production, use environment variables for API keys
        # and consider other embedding options like HuggingFace or SentenceTransformers
        try:
            embeddings = OpenAIEmbeddings(openai_api_key=self.api_keys["openai"])
            vector_store = FAISS.from_documents(docs, embeddings)
            self.vector_stores[doc_id] = vector_store
        except Exception as e:
            logger.error(f"Error creating vector store: {e}")
            # In production, implement a fallback strategy
    
    async def _query_document(self, message: str, llm) -> str:
        """Answer a question about a document using RAG"""
        
        if not self.documents:
            return "I don't have any processed documents yet. Please ask me to process a document first."
        
        # If there's only one document, use it
        # In a real implementation, we would identify which document the user is referring to
        doc_id = list(self.documents.keys())[0]
        doc_name = self.documents[doc_id]["name"]
        
        # Check if we have a vector store for this document
        if doc_id not in self.vector_stores:
            return f"I have the document '{doc_name}', but it's not properly indexed for questions. Please try processing it again."
        
        # Extract the question
        question_prompt = f"""
        Extract the specific question about the document from this message.
        
        Message: {message}
        
        Question:
        """
        
        question = llm.predict(question_prompt).strip()
        
        # Use RAG to answer the question
        try:
            vector_store = self.vector_stores[doc_id]
            qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=vector_store.as_retriever()
            )
            
            answer = qa_chain.run(question)
            return f"Based on '{doc_name}':\n\n{answer}"
            
        except Exception as e:
            logger.error(f"Error in RAG query: {e}")
            # Fallback to direct LLM answer if RAG fails
            fallback_prompt = f"""
            Answer this question about a document titled '{doc_name}':
            
            {question}
            
            Since I don't have the actual document content, provide a response that:
            1. Acknowledges the limitation
            2. Gives a reasonable generic answer
            3. Suggests how to get better results
            """
            
            fallback_answer = llm.predict(fallback_prompt)
            return fallback_answer 