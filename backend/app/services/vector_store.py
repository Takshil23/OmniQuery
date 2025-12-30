import os
import pickle
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import logging

logger = logging.getLogger(__name__)

class SimpleVectorStore:
    """
    A simple vector store implementation using FAISS and sentence transformers.
    This provides basic RAG (Retrieval-Augmented Generation) functionality.
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the vector store with a sentence transformer model.
        
        Args:
            model_name: Name of the sentence transformer model to use
        """
        try:
            self.model = SentenceTransformer(model_name)
            self.index = None
            self.documents = []
            self.metadata = []
            logger.info(f"Initialized vector store with model: {model_name}")
        except Exception as e:
            logger.error(f"Error initializing vector store: {str(e)}")
            self.model = None
    
    def add_documents(self, documents: List[str], metadata: Optional[List[Dict[str, Any]]] = None):
        """
        Add documents to the vector store.
        
        Args:
            documents: List of document texts
            metadata: Optional list of metadata for each document
        """
        if not self.model:
            logger.error("Vector store not properly initialized")
            return
        
        try:
            # Encode documents
            embeddings = self.model.encode(documents, show_progress_bar=True)
            
            # Initialize or update FAISS index
            if self.index is None:
                dimension = embeddings.shape[1]
                self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
            
            # Add to index
            self.index.add(embeddings.astype('float32'))
            
            # Store documents and metadata
            self.documents.extend(documents)
            if metadata:
                self.metadata.extend(metadata)
            else:
                self.metadata.extend([{} for _ in documents])
            
            logger.info(f"Added {len(documents)} documents to vector store")
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {str(e)}")
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of dictionaries with 'document', 'metadata', and 'score' keys
        """
        if not self.model or not self.index:
            logger.error("Vector store not properly initialized")
            return []
        
        try:
            # Encode query
            query_embedding = self.model.encode([query])
            
            # Search
            scores, indices = self.index.search(query_embedding.astype('float32'), k)
            
            # Return results
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.documents):
                    results.append({
                        'document': self.documents[idx],
                        'metadata': self.metadata[idx],
                        'score': float(score)
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {str(e)}")
            return []
    
    def save(self, filepath: str):
        """
        Save the vector store to disk.
        
        Args:
            filepath: Path to save the vector store
        """
        try:
            data = {
                'documents': self.documents,
                'metadata': self.metadata,
                'index': faiss.serialize_index(self.index) if self.index else None
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(data, f)
            
            logger.info(f"Saved vector store to {filepath}")
            
        except Exception as e:
            logger.error(f"Error saving vector store: {str(e)}")
    
    def load(self, filepath: str):
        """
        Load the vector store from disk.
        
        Args:
            filepath: Path to load the vector store from
        """
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
            
            self.documents = data['documents']
            self.metadata = data['metadata']
            self.index = faiss.deserialize_index(data['index']) if data['index'] else None
            
            logger.info(f"Loaded vector store from {filepath}")
            
        except Exception as e:
            logger.error(f"Error loading vector store: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the vector store.
        
        Returns:
            Dictionary with statistics
        """
        return {
            'num_documents': len(self.documents),
            'index_size': self.index.ntotal if self.index else 0,
            'model_name': self.model.get_sentence_embedding_dimension() if self.model else None
        }

# Global vector store instance
vector_store = SimpleVectorStore()

def get_vector_store() -> SimpleVectorStore:
    """
    Get the global vector store instance.
    
    Returns:
        SimpleVectorStore instance
    """
    return vector_store

def add_document_to_store(document: str, metadata: Optional[Dict[str, Any]] = None):
    """
    Add a single document to the vector store.
    
    Args:
        document: Document text
        metadata: Optional metadata
    """
    store = get_vector_store()
    store.add_documents([document], [metadata] if metadata else None)

def search_documents(query: str, k: int = 5) -> List[Dict[str, Any]]:
    """
    Search for documents in the vector store.
    
    Args:
        query: Search query
        k: Number of results to return
        
    Returns:
        List of search results
    """
    store = get_vector_store()
    return store.search(query, k) 