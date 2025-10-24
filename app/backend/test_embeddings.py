#!/usr/bin/env python3
"""
Test embedding models with different approaches
"""

import os
import logging
import vertexai
from vertexai.language_models import TextEmbeddingModel

# Set environment variables
os.environ['GCP_PROJECT_ID'] = 'buildsafecopilot'
os.environ['VERTEX_LOCATION'] = 'global'
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.path.abspath('../../service-account.json/service-account.json')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_embedding_approaches():
    """Test different approaches to get embeddings"""
    
    # Initialize Vertex AI
    project_id = os.getenv("GCP_PROJECT_ID")
    location = os.getenv("VERTEX_LOCATION", "global")
    
    vertexai.init(project=project_id, location=location)
    
    logger.info(f"Testing embedding approaches for project: {project_id}, location: {location}")
    
    # Try different embedding model names
    embedding_models = [
        "textembedding-gecko",
        "textembedding-gecko@001", 
        "textembedding-gecko@002",
        "textembedding-gecko@003",
        "text-embedding-004",
        "text-embedding-005",
        "text-multilingual-embedding-002",
        "text-multilingual-embedding-001",
        "textembedding-gecko-multilingual@001",
        "textembedding-gecko-multilingual"
    ]
    
    logger.info("\n🔍 Testing Embedding Models:")
    working_embedding = None
    for model_name in embedding_models:
        try:
            logger.info(f"Testing: {model_name}")
            model = TextEmbeddingModel.from_pretrained(model_name)
            embeddings = model.get_embeddings(["test"])
            logger.info(f"✅ {model_name} - Working (dim: {len(embeddings[0].values)})")
            working_embedding = model_name
            break
        except Exception as e:
            logger.info(f"❌ {model_name} - {str(e)[:80]}...")
    
    # If no embedding model works, let's try using Gemini for embeddings
    if not working_embedding:
        logger.info("\n🔍 Trying Gemini for embeddings...")
        try:
            from vertexai.generative_models import GenerativeModel
            model = GenerativeModel("gemini-2.0-flash")
            # Note: Gemini doesn't directly provide embeddings, but we can use it for text generation
            logger.info("✅ Gemini-2.0-flash available for text generation")
            logger.info("⚠️  Note: Gemini doesn't provide embeddings directly")
        except Exception as e:
            logger.info(f"❌ Gemini embedding test failed: {e}")
    
    logger.info(f"\n📊 Results:")
    logger.info(f"Working Embedding Model: {working_embedding}")
    
    return working_embedding

if __name__ == "__main__":
    test_embedding_approaches()
