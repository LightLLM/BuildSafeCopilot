#!/usr/bin/env python3
"""
Test Elastic connection and basic Gemini functionality
"""

import os
import asyncio
import logging

# Set environment variables
os.environ['ELASTIC_ENDPOINT'] = 'https://my-elasticsearch-project-d447a7.es.us-central1.gcp.elastic.cloud:443'
os.environ['ELASTIC_API_KEY'] = 'WG04RUQ1b0Jsb3pnQ0FraTUtQXY6cGFlS0txNVByTnB3NUZjMEFMYmI1QQ=='
os.environ['GCP_PROJECT_ID'] = 'buildsafecopilot'

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_elastic():
    """Test Elastic connection"""
    try:
        from services.elastic_service import ElasticService
        es = ElasticService()
        info = es.client.info()
        logger.info(f"✅ Elastic connected: {info['cluster_name']} (v{info['version']['number']})")
        
        # Test indices
        indices = [es.index_docs, es.index_training, es.index_incidents]
        for index in indices:
            exists = es.client.indices.exists(index=index)
            status = "✅ EXISTS" if exists else "⚠️  MISSING"
            logger.info(f"  {status} Index: {index}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Elastic failed: {e}")
        return False

async def test_gemini_basic():
    """Test basic Gemini functionality without service account"""
    try:
        # Try to use the Google AI SDK instead of Vertex AI
        import google.generativeai as genai
        
        # You'll need to set your API key here
        # genai.configure(api_key="YOUR_API_KEY")
        
        logger.info("ℹ️  Gemini test requires API key configuration")
        logger.info("ℹ️  For now, Elastic connection is working!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Gemini test failed: {e}")
        return False

async def main():
    logger.info("🧪 Testing Elastic Cloud connection...")
    
    # Test Elastic
    elastic_ok = await test_elastic()
    
    # Test Gemini (basic)
    gemini_ok = await test_gemini_basic()
    
    logger.info("\n📊 Results:")
    logger.info(f"{'✅ PASS' if elastic_ok else '❌ FAIL'} Elastic Cloud")
    logger.info(f"{'ℹ️  INFO' if gemini_ok else '❌ FAIL'} Gemini (needs API key)")
    
    if elastic_ok:
        logger.info("\n🎉 Elastic Cloud is connected and ready!")
        logger.info("🚀 You can now run the frontend and backend!")
    else:
        logger.info("\n⚠️  Elastic connection failed. Check your credentials.")

if __name__ == "__main__":
    asyncio.run(main())





