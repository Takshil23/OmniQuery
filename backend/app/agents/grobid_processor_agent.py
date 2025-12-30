from typing import Dict, List, Any, Optional
from loguru import logger
import os
import tempfile
import uuid
import shutil
import httpx
import asyncio
from datetime import datetime
from bs4 import BeautifulSoup
import traceback
import requests
from pathlib import Path

from .base_agent import BaseAgent

class GrobidProcessorAgent(BaseAgent):
    """
    Agent for processing documents using GROBID.
    Provides structured information extraction from PDFs with rich metadata.
    """
    
    def __init__(self, grobid_url: str = "http://localhost:8070"):
        """
        Initialize the GROBID processor agent.
        
        Args:
            grobid_url: URL of the GROBID service
        """
        super().__init__()
        self.name = "GrobidProcessorAgent"
        self.grobid_url = grobid_url
        logger.info(f"Initialized {self.name} with GROBID URL: {grobid_url}")
    
    async def process_message(self, message: str, model_name: str = "gemini") -> str:
        """
        Process a message related to GROBID document analysis.
        
        Args:
            message: The user message
            model_name: The LLM to use for processing
            
        Returns:
            A response based on GROBID capabilities
        """
        llm = self.get_llm(model_name)
        
        # Determine if this is about GROBID capabilities or something else
        intent_prompt = f"""
        Analyze this message and determine if the user is asking about:
        1. GROBID_CAPABILITIES - what GROBID can do for document analysis
        2. GROBID_PROCESS - how to process documents with GROBID
        3. GROBID_INTEGRATION - how to integrate GROBID with the application
        4. GROBID_ISSUES - troubleshooting GROBID
        5. OTHER - anything else
        
        Return just the category name.
        
        Message: {message}
        """
        
        intent = llm.predict(intent_prompt).strip().upper()
        
        if "CAPABILITIES" in intent:
            return self._explain_capabilities()
        elif "PROCESS" in intent:
            return self._explain_processing()
        elif "INTEGRATION" in intent:
            return self._explain_integration()
        elif "ISSUES" in intent:
            return self._explain_troubleshooting()
        else:
            return "I can help you analyze PDF documents using GROBID, a powerful document processing tool. GROBID can extract structured information including metadata, references, and sections from PDFs. Would you like to know more about what GROBID can do or how to use it?"
    
    def _explain_capabilities(self) -> str:
        """Explain GROBID's capabilities"""
        return """
GROBID can analyze your PDFs with the following capabilities:

1. **Structured Text Extraction** - Converts PDFs into structured XML/TEI format
2. **Metadata Extraction** - Title, authors, affiliations, abstract, etc.
3. **Document Segmentation** - Identifies sections, paragraphs, and figures
4. **References Extraction** - Parses and structures bibliographic references
5. **Citation Linking** - Links citations in text to the bibliography
6. **Table/Figure Detection** - Identifies and extracts tables and figures with their captions

GROBID is particularly effective for academic and scientific papers, extracting information with higher accuracy than basic PDF parsers.

Would you like to process a document or learn how to integrate GROBID with your application?
"""
    
    def _explain_processing(self) -> str:
        """Explain how to process documents with GROBID"""
        return """
To process your documents with GROBID:

1. Upload your PDF through the Document Processing section of the app
2. The system will automatically use GROBID to extract structured information
3. You'll see a processing animation while GROBID analyzes your document
4. After processing, you can:
   - View extracted metadata (title, authors, etc.)
   - See the document structure with sections and paragraphs
   - Access extracted references
   - Ask questions about the document content

GROBID extracts information with high precision, making your documents more searchable and useful than with basic PDF extraction.

Is there a specific document you'd like to analyze?
"""
    
    def _explain_integration(self) -> str:
        """Explain how GROBID is integrated with the application"""
        return """
GROBID is already integrated into OmniQuery's document analysis workflow:

1. GROBID runs as a service at http://localhost:8070
2. When you upload a PDF, the backend sends it to GROBID's API
3. GROBID processes the PDF and returns structured XML/TEI data
4. The backend converts this data into a format usable by our AI agents
5. The document is stored in our database with the extracted information
6. Our agents can now answer questions about your document with high accuracy

This integration happens automatically - you don't need to configure anything! Just upload your documents through the Document Processing section.

Would you like me to walk you through the document upload and analysis process?
"""
    
    def _explain_troubleshooting(self) -> str:
        """Explain troubleshooting for GROBID issues"""
        return """
If you're experiencing issues with GROBID document processing:

1. **No Upload Animation**
   - Make sure GROBID is running (check http://localhost:8070)
   - Check your browser console for error messages
   - Verify your network connection

2. **Processing Errors**
   - Some complex PDFs may not be fully supported
   - Documents with unusual layouts might have extraction issues
   - Very large documents (over 50MB) might time out

3. **GROBID Not Available**
   - The backend will automatically fall back to basic PDF extraction

If problems persist:
1. Restart GROBID with `docker run -d -p 8070:8070 lfoppiano/grobid:0.8.1`
2. Refresh your browser and try uploading again
3. Contact support if issues continue

Would you like help with a specific issue?
"""
    
    def is_service_available(self) -> bool:
        """Check if the GROBID service is available."""
        try:
            response = requests.get(f"{self.grobid_url}/api/isalive", timeout=5)
            return response.status_code == 200
        except requests.RequestException as e:
            logger.warning(f"GROBID service is not available: {e}")
            return False
    
    async def process_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Process a PDF file using GROBID to extract structured text.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted information
        """
        if not self.is_service_available():
            logger.error("GROBID service is not available")
            return {"error": "GROBID service is not available"}
        
        try:
            # Extract full text with citations
            full_text = self._extract_full_text(file_path)
            
            # Extract header metadata
            metadata = self._extract_header_metadata(file_path)
            
            # Extract bibliographic references
            references = self._extract_references(file_path)
            
            return {
                "success": True,
                "metadata": metadata,
                "full_text": full_text,
                "references": references
            }
        
        except Exception as e:
            logger.exception(f"Error processing PDF with GROBID: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _extract_full_text(self, file_path: str) -> str:
        """Extract full text including sections from PDF."""
        try:
            with open(file_path, 'rb') as file:
                response = requests.post(
                    f"{self.grobid_url}/api/processFulltextDocument",
                    files={'input': file},
                    timeout=30
                )
            
            if response.status_code == 200:
                # Here you could further parse the XML response if needed
                return response.text
            else:
                logger.error(f"GROBID full text extraction failed with status {response.status_code}")
                return ""
        except Exception as e:
            logger.exception(f"Error extracting full text: {e}")
            return ""
    
    def _extract_header_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract header metadata from PDF."""
        try:
            with open(file_path, 'rb') as file:
                response = requests.post(
                    f"{self.grobid_url}/api/processHeaderDocument",
                    files={'input': file},
                    timeout=30
                )
            
            if response.status_code == 200:
                # Parse basic metadata from the XML response
                # In a complete implementation, you would use an XML parser
                xml_response = response.text
                
                # Simple extraction (this should be more robust in production)
                metadata = {
                    "title": self._extract_xml_tag(xml_response, "title"),
                    "authors": self._extract_authors(xml_response),
                    "abstract": self._extract_xml_tag(xml_response, "abstract"),
                    "keywords": self._extract_keywords(xml_response),
                }
                return metadata
            else:
                logger.error(f"GROBID metadata extraction failed with status {response.status_code}")
                return {}
        except Exception as e:
            logger.exception(f"Error extracting metadata: {e}")
            return {}
    
    def _extract_references(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract bibliographic references from PDF."""
        try:
            with open(file_path, 'rb') as file:
                response = requests.post(
                    f"{self.grobid_url}/api/processReferences",
                    files={'input': file},
                    timeout=30
                )
            
            if response.status_code == 200:
                # In a real implementation, you would parse the XML properly
                # This is a simplified placeholder
                return [{"reference": "Sample reference"}]
            else:
                logger.error(f"GROBID reference extraction failed with status {response.status_code}")
                return []
        except Exception as e:
            logger.exception(f"Error extracting references: {e}")
            return []
    
    def _extract_xml_tag(self, xml_text: str, tag_name: str) -> str:
        """
        Simple helper to extract content from XML tags.
        Note: For production, use a proper XML parser.
        """
        start_tag = f"<{tag_name}>"
        end_tag = f"</{tag_name}>"
        
        try:
            start_pos = xml_text.find(start_tag) + len(start_tag)
            end_pos = xml_text.find(end_tag, start_pos)
            
            if start_pos >= len(start_tag) and end_pos > start_pos:
                return xml_text[start_pos:end_pos].strip()
            return ""
        except:
            return ""
    
    def _extract_authors(self, xml_text: str) -> List[str]:
        """Extract author names from GROBID XML response."""
        # Simple extraction (this should be more robust in production)
        # Would use proper XML parsing in production
        authors = []
        # Simplified placeholder
        return authors
    
    def _extract_keywords(self, xml_text: str) -> List[str]:
        """Extract keywords from GROBID XML response."""
        # Simple extraction (this should be more robust in production)
        keywords = []
        # Simplified placeholder
        return keywords 