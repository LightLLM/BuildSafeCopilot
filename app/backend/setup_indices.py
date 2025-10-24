#!/usr/bin/env python3
"""
Create Elastic indices for BuildSafe Copilot
"""

import os
import asyncio
import logging

# Set environment variables
os.environ['ELASTIC_ENDPOINT'] = 'https://my-elasticsearch-project-d447a7.es.us-central1.gcp.elastic.cloud:443'
os.environ['ELASTIC_API_KEY'] = 'WG04RUQ1b0Jsb3pnQ0FraTUtQXY6cGFlS0txNVByTnB3NUZjMEFMYmI1QQ=='
os.environ['ELASTIC_INDEX_DOCS'] = 'cc_docs'
os.environ['ELASTIC_INDEX_TRAINING'] = 'cc_training'
os.environ['ELASTIC_INDEX_INCIDENTS'] = 'cc_incidents'

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def create_indices():
    """Create the required Elastic indices"""
    try:
        from services.elastic_service import ElasticService
        
        es = ElasticService()
        logger.info("✅ Elastic service initialized")
        
        # Create index template first
        await es.create_index_template()
        logger.info("✅ Index template created")
        
        # Create indices
        await es.create_indices()
        logger.info("✅ All indices created successfully")
        
        # Verify indices exist
        indices = [es.index_docs, es.index_training, es.index_incidents]
        for index in indices:
            exists = es.client.indices.exists(index=index)
            status = "✅ EXISTS" if exists else "❌ MISSING"
            logger.info(f"  {status} Index: {index}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to create indices: {e}")
        return False

async def main():
    logger.info("🚀 Creating Elastic indices for BuildSafe Copilot...")
    
    success = await create_indices()
    
    if success:
        logger.info("\n🎉 All indices created successfully!")
        logger.info("📋 Indices ready:")
        logger.info("  - cc_docs (compliance documents)")
        logger.info("  - cc_training (training materials)")
        logger.info("  - cc_incidents (incident reports)")
    else:
        logger.info("\n⚠️  Failed to create indices. Check the errors above.")

if __name__ == "__main__":
    asyncio.run(main())





