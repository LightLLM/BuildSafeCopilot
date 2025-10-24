#!/usr/bin/env python3
"""
Quick connection test with hardcoded credentials
"""

import os
import asyncio
import logging

# Set environment variables
os.environ['ELASTIC_ENDPOINT'] = 'https://my-elasticsearch-project-d447a7.es.us-central1.gcp.elastic.cloud:443'
os.environ['ELASTIC_API_KEY'] = 'WG04RUQ1b0Jsb3pnQ0FraTUtQXY6cGFlS0txNVByTnB3NUZjMEFMYmI1QQ=='
os.environ['GCP_PROJECT_ID'] = 'buildsafecopilot'
os.environ['VERTEX_LOCATION'] = 'global'
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.path.abspath('../../service-account.json/service-account.json')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def test_elastic():
    """Test Elastic connection"""
    try:
        from services.elastic_service import ElasticService
        es = ElasticService()
        info = es.client.info()
        logger.info(f"✅ Elastic connected: {info['cluster_name']} (v{info['version']['number']})")
        return True
    except Exception as e:
        logger.error(f"❌ Elastic failed: {e}")
        return False

async def test_vertex_ai():
    """Test Vertex AI/Gemini connection"""
    try:
        from services.vertex_service import VertexService
        vs = VertexService()
        
        # Test embedding
        embeddings = await vs.get_embeddings(["Test text"])
        logger.info(f"✅ Embeddings working: {len(embeddings[0])} dimensions")
        
        # Test Gemini text generation
        response = await vs.generate_text("What is construction safety?", max_tokens=50)
        logger.info(f"✅ Gemini working: {response[:50]}...")
        
        return True
    except Exception as e:
        logger.error(f"❌ Vertex AI failed: {e}")
        return False

async def test_storage():
    """Test GCS connection"""
    try:
        from services.storage_service import StorageService
        ss = StorageService()
        exists = await ss.file_exists("test.txt")
        logger.info(f"✅ GCS connected: bucket '{ss.bucket_name}' accessible")
        return True
    except Exception as e:
        logger.error(f"❌ GCS failed: {e}")
        return False

async def main():
    logger.info("🧪 Testing connections with provided credentials...")
    
    tests = [
        ("Elastic Cloud", test_elastic),
        ("Vertex AI/Gemini", test_vertex_ai),
        ("Google Cloud Storage", test_storage),
    ]
    
    results = {}
    for name, test_func in tests:
        logger.info(f"\n🔍 Testing {name}...")
        results[name] = await test_func()
    
    logger.info("\n📊 Results:")
    for name, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} {name}")
    
    all_passed = all(results.values())
    if all_passed:
        logger.info("\n🎉 All services connected successfully!")
    else:
        logger.info("\n⚠️  Some services failed. Check the errors above.")

if __name__ == "__main__":
    asyncio.run(main())
