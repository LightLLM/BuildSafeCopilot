#!/usr/bin/env python3
"""
Connection test script for BuildSafe Copilot services
Tests Elastic Cloud, Google Cloud Vertex AI, and Google Cloud Storage connections
"""

import os
import sys
import asyncio
import logging
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_environment_variables() -> Dict[str, Any]:
    """Check if required environment variables are set"""
    logger.info("🔍 Checking environment variables...")
    
    required_vars = {
        'ELASTIC_ENDPOINT': os.getenv('ELASTIC_ENDPOINT'),
        'ELASTIC_API_KEY': os.getenv('ELASTIC_API_KEY'),
        'GCP_PROJECT_ID': os.getenv('GCP_PROJECT_ID'),
        'GOOGLE_APPLICATION_CREDENTIALS': os.getenv('GOOGLE_APPLICATION_CREDENTIALS'),
    }
    
    optional_vars = {
        'ELASTIC_CLOUD_ID': os.getenv('ELASTIC_CLOUD_ID'),
        'GCS_BUCKET': os.getenv('GCS_BUCKET', 'buildsafe-artifacts'),
        'VERTEX_LOCATION': os.getenv('VERTEX_LOCATION', 'us-central1'),
    }
    
    results = {
        'required': {},
        'optional': optional_vars,
        'all_set': True
    }
    
    for var, value in required_vars.items():
        if value:
            results['required'][var] = 'SET'
            logger.info(f"✅ {var}: SET")
        else:
            results['required'][var] = 'NOT SET'
            results['all_set'] = False
            logger.error(f"❌ {var}: NOT SET")
    
    for var, value in optional_vars.items():
        logger.info(f"ℹ️  {var}: {value}")
    
    return results

async def test_elastic_connection():
    """Test Elastic Cloud connection"""
    logger.info("🔍 Testing Elastic Cloud connection...")
    
    try:
        from services.elastic_service import ElasticService
        
        # Test client creation
        es_service = ElasticService()
        logger.info("✅ Elastic client created successfully")
        
        # Test basic connection
        client = es_service.client
        info = client.info()
        logger.info(f"✅ Elastic cluster info: {info['cluster_name']} (version: {info['version']['number']})")
        
        # Test index existence
        indices = [es_service.index_docs, es_service.index_training, es_service.index_incidents]
        for index in indices:
            exists = client.indices.exists(index=index)
            status = "✅ EXISTS" if exists else "⚠️  MISSING"
            logger.info(f"{status} Index: {index}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Elastic connection failed: {str(e)}")
        return False

async def test_vertex_ai_connection():
    """Test Google Cloud Vertex AI connection"""
    logger.info("🔍 Testing Google Cloud Vertex AI connection...")
    
    try:
        from services.vertex_service import VertexService
        
        # Test service initialization
        vertex_service = VertexService()
        logger.info("✅ Vertex AI service initialized successfully")
        
        # Test embedding generation
        test_texts = ["Test document for embedding generation"]
        embeddings = await vertex_service.get_embeddings(test_texts)
        
        if embeddings and len(embeddings[0]) == 768:
            logger.info(f"✅ Embedding generation successful (dimension: {len(embeddings[0])})")
        else:
            logger.error("❌ Embedding generation failed or wrong dimension")
            return False
        
        # Test text generation
        test_prompt = "What is construction safety?"
        response = await vertex_service.generate_text(test_prompt, max_tokens=100)
        
        if response and len(response) > 0:
            logger.info(f"✅ Text generation successful (response length: {len(response)})")
        else:
            logger.error("❌ Text generation failed")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Vertex AI connection failed: {str(e)}")
        return False

async def test_storage_connection():
    """Test Google Cloud Storage connection"""
    logger.info("🔍 Testing Google Cloud Storage connection...")
    
    try:
        from services.storage_service import StorageService
        
        # Test service initialization
        storage_service = StorageService()
        logger.info("✅ Storage service initialized successfully")
        
        # Test bucket access
        bucket_name = storage_service.bucket_name
        bucket = storage_service.bucket
        
        if bucket.exists():
            logger.info(f"✅ GCS bucket '{bucket_name}' exists and accessible")
        else:
            logger.warning(f"⚠️  GCS bucket '{bucket_name}' does not exist")
        
        # Test file existence check
        test_filename = "test-connection.txt"
        exists = await storage_service.file_exists(test_filename)
        logger.info(f"ℹ️  Test file '{test_filename}' exists: {exists}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Storage connection failed: {str(e)}")
        return False

async def test_backend_api():
    """Test backend API endpoints"""
    logger.info("🔍 Testing backend API endpoints...")
    
    try:
        import httpx
        
        base_url = "http://localhost:8080"
        
        # Test health endpoint
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{base_url}/health", timeout=5.0)
                if response.status_code == 200:
                    logger.info("✅ Backend API health check successful")
                    return True
                else:
                    logger.error(f"❌ Backend API health check failed: {response.status_code}")
                    return False
            except httpx.ConnectError:
                logger.warning("⚠️  Backend API not running (expected if not started)")
                return False
                
    except Exception as e:
        logger.error(f"❌ Backend API test failed: {str(e)}")
        return False

async def main():
    """Main test function"""
    logger.info("🚀 Starting BuildSafe Copilot connection tests...")
    logger.info("=" * 60)
    
    # Check environment variables
    env_results = check_environment_variables()
    logger.info("=" * 60)
    
    if not env_results['all_set']:
        logger.error("❌ Missing required environment variables. Please check your .env file.")
        logger.info("Required variables:")
        for var, status in env_results['required'].items():
            if status == 'NOT SET':
                logger.info(f"  - {var}")
        return False
    
    # Test service connections
    tests = [
        ("Elastic Cloud", test_elastic_connection),
        ("Vertex AI", test_vertex_ai_connection),
        ("Cloud Storage", test_storage_connection),
        ("Backend API", test_backend_api),
    ]
    
    results = {}
    for test_name, test_func in tests:
        logger.info(f"\n🧪 Testing {test_name}...")
        try:
            results[test_name] = await test_func()
        except Exception as e:
            logger.error(f"❌ {test_name} test failed with exception: {str(e)}")
            results[test_name] = False
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("📊 CONNECTION TEST SUMMARY")
    logger.info("=" * 60)
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        logger.info(f"{status} {test_name}")
        if not passed:
            all_passed = False
    
    if all_passed:
        logger.info("\n🎉 All connection tests passed! Your services are ready.")
    else:
        logger.info("\n⚠️  Some connection tests failed. Please check the errors above.")
    
    return all_passed

if __name__ == "__main__":
    try:
        result = asyncio.run(main())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        logger.info("\n⏹️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n💥 Unexpected error: {str(e)}")
        sys.exit(1)
