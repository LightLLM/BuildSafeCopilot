#!/usr/bin/env python3
"""
Elastic Index Setup Script
Creates index template and indices for BuildSafe Copilot
"""

import os
import sys
import json
import logging
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ElasticsearchException

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_elastic_client():
    """Create Elasticsearch client"""
    endpoint = os.getenv("ELASTIC_ENDPOINT")
    api_key = os.getenv("ELASTIC_API_KEY")
    cloud_id = os.getenv("ELASTIC_CLOUD_ID")
    
    if not endpoint or not api_key:
        raise ValueError("ELASTIC_ENDPOINT and ELASTIC_API_KEY must be set")
    
    if cloud_id:
        return Elasticsearch(
            cloud_id=cloud_id,
            api_key=api_key
        )
    else:
        return Elasticsearch(
            hosts=[endpoint],
            api_key=api_key
        )

def create_index_template(client):
    """Create index template for cc_* indices"""
    template = {
        "index_patterns": ["cc_*"],
        "template": {
            "settings": {
                "index": {"number_of_shards": 1, "knn": True}
            },
            "mappings": {
                "properties": {
                    "title": {"type": "text"},
                    "source": {"type": "keyword"},
                    "doctype": {"type": "keyword"},
                    "trade": {"type": "keyword"},
                    "jurisdiction": {"type": "keyword"},
                    "language": {"type": "keyword"},
                    "published_at": {"type": "date"},
                    "url": {"type": "keyword", "index": False},
                    "content": {"type": "text"},
                    "embedding": {
                        "type": "dense_vector",
                        "dims": 768,
                        "index": True,
                        "similarity": "cosine"
                    }
                }
            }
        }
    }
    
    try:
        client.indices.put_index_template(
            name="cc_template",
            body=template
        )
        logger.info("✅ Index template created successfully")
        return True
    except ElasticsearchException as e:
        logger.error(f"❌ Failed to create index template: {str(e)}")
        return False

def create_indices(client):
    """Create the three required indices"""
    indices = [
        os.getenv("ELASTIC_INDEX_DOCS", "cc_docs"),
        os.getenv("ELASTIC_INDEX_TRAINING", "cc_training"),
        os.getenv("ELASTIC_INDEX_INCIDENTS", "cc_incidents")
    ]
    
    success = True
    
    for index in indices:
        try:
            if not client.indices.exists(index=index):
                client.indices.create(index=index)
                logger.info(f"✅ Created index: {index}")
            else:
                logger.info(f"ℹ️  Index already exists: {index}")
        except ElasticsearchException as e:
            logger.error(f"❌ Failed to create index {index}: {str(e)}")
            success = False
    
    return success

def main():
    """Main setup function"""
    try:
        logger.info("🚀 Starting Elastic index setup...")
        
        # Create client
        client = create_elastic_client()
        logger.info("✅ Elasticsearch client created")
        
        # Test connection
        info = client.info()
        logger.info(f"✅ Connected to Elasticsearch cluster: {info['cluster_name']}")
        
        # Create index template
        if not create_index_template(client):
            sys.exit(1)
        
        # Create indices
        if not create_indices(client):
            sys.exit(1)
        
        logger.info("🎉 Elastic setup completed successfully!")
        
    except Exception as e:
        logger.error(f"❌ Setup failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()









