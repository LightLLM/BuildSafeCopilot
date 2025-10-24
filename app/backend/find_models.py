#!/usr/bin/env python3
"""
Test different model names to find what's available
"""

import os
import logging
import vertexai
from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel

# Set environment variables
os.environ['GCP_PROJECT_ID'] = 'buildsafecopilot'
os.environ['VERTEX_LOCATION'] = 'global'
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.path.abspath('../../service-account.json/service-account.json')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_models():
    """Test different model names"""
    
    # Initialize Vertex AI
    project_id = os.getenv("GCP_PROJECT_ID")
    location = os.getenv("VERTEX_LOCATION", "global")
    
    vertexai.init(project=project_id, location=location)
    
    logger.info(f"Testing models for project: {project_id}, location: {location}")
    
    # Test embedding models
    embedding_models = [
        "textembedding-gecko",
        "textembedding-gecko@001", 
        "textembedding-gecko@002",
        "textembedding-gecko@003",
        "text-embedding-004",
        "text-embedding-005",
        "text-multilingual-embedding-002",
        "text-multilingual-embedding-001"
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
    
    # Test generative models
    generative_models = [
        "gemini-pro",
        "gemini-1.5-pro",
        "gemini-1.5-flash",
        "gemini-1.0-pro",
        "gemini-1.0-pro-vision",
        "gemini-2.0-flash",
        "text-bison@001",
        "text-bison@002",
        "chat-bison@001",
        "chat-bison@002"
    ]
    
    logger.info("\n🔍 Testing Generative Models:")
    working_generative = None
    for model_name in generative_models:
        try:
            logger.info(f"Testing: {model_name}")
            model = GenerativeModel(model_name)
            response = model.generate_content("Hello")
            logger.info(f"✅ {model_name} - Working")
            working_generative = model_name
            break
        except Exception as e:
            logger.info(f"❌ {model_name} - {str(e)[:80]}...")
    
    logger.info(f"\n📊 Results:")
    logger.info(f"Working Embedding Model: {working_embedding}")
    logger.info(f"Working Generative Model: {working_generative}")
    
    return working_embedding, working_generative

if __name__ == "__main__":
    test_models()
