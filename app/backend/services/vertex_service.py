"""
Vertex AI Service for embeddings and LLM
"""

import os
import logging
from typing import List, Dict, Any, Optional
import vertexai
from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel

logger = logging.getLogger(__name__)

class VertexService:
    def __init__(self):
        self.project_id = os.getenv("GCP_PROJECT_ID")
        self.location = os.getenv("VERTEX_LOCATION", "global")
        
        if not self.project_id:
            raise ValueError("GCP_PROJECT_ID must be set")
        
        # Initialize Vertex AI
        vertexai.init(project=self.project_id, location=self.location)
        
        # Initialize models
        self.embedding_model = None  # Will be set to None for now
        self.llm_model = GenerativeModel("gemini-2.0-flash")
        
        # Try to initialize embedding model, but don't fail if not available
        try:
            # Try different embedding models
            embedding_models = [
                "textembedding-gecko@001",
                "textembedding-gecko@002", 
                "textembedding-gecko@003",
                "text-embedding-004",
                "text-embedding-005"
            ]
            for model_name in embedding_models:
                try:
                    self.embedding_model = TextEmbeddingModel.from_pretrained(model_name)
                    logger.info(f"Successfully initialized embedding model: {model_name}")
                    break
                except Exception as e:
                    logger.debug(f"Failed to initialize {model_name}: {e}")
                    continue
            
            if self.embedding_model is None:
                logger.warning("No embedding model available - embeddings will be disabled")
        except Exception as e:
            logger.warning(f"Failed to initialize embedding model: {e}")
            self.embedding_model = None
    
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Get embeddings for a list of texts"""
        if self.embedding_model is None:
            logger.warning("Embedding model not available - returning dummy embeddings")
            # Return dummy embeddings with 768 dimensions (standard size)
            return [[0.0] * 768 for _ in texts]
        
        try:
            embeddings = self.embedding_model.get_embeddings(texts)
            return [embedding.values for embedding in embeddings]
        except Exception as e:
            logger.error(f"Embedding error: {str(e)}")
            raise
    
    async def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 2048
    ) -> str:
        """Generate text using Gemini 2.0 Flash"""
        try:
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            response = self.llm_model.generate_content(
                full_prompt,
                generation_config={
                    "max_output_tokens": max_tokens,
                    "temperature": 0.1,
                    "top_p": 0.8,
                    "top_k": 40
                }
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Text generation error: {str(e)}")
            raise
    
    async def rerank_documents(
        self,
        query: str,
        documents: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Rerank documents using Vertex AI Ranking (if available)"""
        # Note: Vertex AI Ranking API might not be available in all regions
        # For now, we'll skip reranking and return documents as-is
        # In production, you would implement the ranking API call here
        logger.info("Skipping reranking - Vertex AI Ranking not implemented")
        return documents









