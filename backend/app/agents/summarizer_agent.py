from typing import Dict, Optional
from loguru import logger
import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains.summarize import load_summarize_chain
from langchain.docstore.document import Document

from app.agents.base_agent import BaseAgent

class SummarizerAgent(BaseAgent):
    """
    Agent responsible for summarizing content from various sources.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "SummarizerAgent"
    
    async def summarize_text(self, text: str, max_length: Optional[int] = None) -> Dict:
        """Summarize the provided text content."""
        logger.info(f"Summarizing text")
        
        return {
            "success": True,
            "summary": "Simulated summary",
            "error": None
        }
    
    async def summarize_document(self, document_path: str) -> Dict:
        """Extract text from a document and summarize it."""
        logger.info(f"Summarizing document: {document_path}")
        
        return {
            "success": True, 
            "summary": f"Simulated summary of document: {document_path}",
            "error": None
        }
    
    async def summarize_conversation(self, messages: list) -> Dict:
        """Summarize a conversation from a list of messages."""
        logger.info(f"Summarizing conversation")
        
        return {
            "success": True,
            "summary": f"Simulated summary of conversation",
            "error": None
        }
    
    async def summarize_content(self, content: str, model_name: str = "gemini") -> str:
        """
        Summarize provided content using the specified LLM.
        
        Args:
            content: The text content to summarize
            model_name: The LLM to use for summarization
            
        Returns:
            A summarized version of the content
        """
        logger.info(f"Summarizing content using {model_name}")
        
        try:
            # Get LLM based on model name
            llm = self.get_llm(model_name)
            
            # Prepare text for summarization
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=2000,
                chunk_overlap=200
            )
            
            # Split text into chunks if it's long
            if len(content) > 2000:
                texts = text_splitter.split_text(content)
                docs = [Document(page_content=t) for t in texts]
                
                # Use map-reduce for longer content
                chain = load_summarize_chain(llm, chain_type="map_reduce")
                summary = chain.run(docs)
            else:
                # For shorter content, simple summarization prompt
                prompt = f"""
                Please summarize the following content concisely:
                
                {content}
                
                Summary:
                """
                summary = llm.predict(prompt)
            
            return summary.strip()
            
        except Exception as e:
            logger.error(f"Error in SummarizerAgent: {str(e)}")
            return f"I apologize, but I encountered an error while attempting to summarize the content: {str(e)}" 