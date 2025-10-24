#!/usr/bin/env python3
"""
List available models in Vertex AI
"""

import os
import logging
import vertexai
from vertexai.generative_models import GenerativeModel

# Set environment variables
os.environ['ELASTIC_ENDPOINT'] = 'https://my-elasticsearch-project-d447a7.es.us-central1.gcp.elastic.cloud:443'
os.environ['ELASTIC_API_KEY'] = 'WG04RUQ1b0Jsb3pnQ0FraTUtQXY6cGFlS0txNVByTnB3NUZjMEFMYmI1QQ=='
os.environ['GCP_PROJECT_ID'] = 'buildsafecopilot'
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.path.abspath('../../service-account.json/service-account.json')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def list_available_models():
    """List available models in Vertex AI"""
    try:
        project_id = os.getenv("GCP_PROJECT_ID")
        location = os.getenv("VERTEX_LOCATION", "us-central1")
        
        # Initialize Vertex AI
        vertexai.init(project=project_id, location=location)
        
        logger.info(f"Project: {project_id}")
        logger.info(f"Location: {location}")
        
        # Try to list models using the client
        from google.cloud import aiplatform
        
        client = aiplatform.gapic.ModelServiceClient()
        parent = f"projects/{project_id}/locations/{location}"
        
        logger.info(f"Listing models for: {parent}")
        
        # List models
        models = client.list_models(parent=parent)
        
        logger.info("Available models:")
        for model in models:
            logger.info(f"  - {model.name}")
            
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        
        # Try alternative approach - test different model names
        logger.info("\nTrying different model names...")
        
        model_names = [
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
        
        for model_name in model_names:
            try:
                logger.info(f"Testing model: {model_name}")
                model = GenerativeModel(model_name)
                logger.info(f"✅ {model_name} - Available")
                break
            except Exception as model_error:
                logger.info(f"❌ {model_name} - {str(model_error)[:100]}...")

if __name__ == "__main__":
    list_available_models()
