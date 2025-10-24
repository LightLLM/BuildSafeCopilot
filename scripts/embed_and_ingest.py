#!/usr/bin/env python3
"""
Embed and Ingest Script for BuildSafe Copilot
Reads JSONL files, generates embeddings using Vertex AI, and indexes to Elastic
"""

import os
import sys
import json
import logging
import argparse
from typing import List, Dict, Any
from datetime import datetime

import vertexai
from vertexai.language_models import TextEmbeddingModel
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ElasticsearchException

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmbedAndIngest:
    def __init__(self):
        self.elastic_client = self._create_elastic_client()
        self.embedding_model = self._create_embedding_model()
    
    def _create_elastic_client(self) -> Elasticsearch:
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
    
    def _create_embedding_model(self) -> TextEmbeddingModel:
        """Create Vertex AI embedding model"""
        project_id = os.getenv("GCP_PROJECT_ID")
        location = os.getenv("VERTEX_LOCATION", "us-central1")
        
        if not project_id:
            raise ValueError("GCP_PROJECT_ID must be set")
        
        # Initialize Vertex AI
        vertexai.init(project=project_id, location=location)
        
        return TextEmbeddingModel.from_pretrained("text-embedding-004")
    
    def read_jsonl_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Read JSONL file and return list of documents"""
        documents = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                for line_num, line in enumerate(file, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        doc = json.loads(line)
                        documents.append(doc)
                    except json.JSONDecodeError as e:
                        logger.warning(f"Skipping invalid JSON on line {line_num}: {e}")
                        continue
            
            logger.info(f"✅ Read {len(documents)} documents from {file_path}")
            return documents
            
        except FileNotFoundError:
            logger.error(f"❌ File not found: {file_path}")
            raise
        except Exception as e:
            logger.error(f"❌ Error reading file {file_path}: {str(e)}")
            raise
    
    def generate_embeddings(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate embeddings for documents"""
        logger.info(f"🔄 Generating embeddings for {len(documents)} documents...")
        
        # Extract content for embedding
        texts = []
        for doc in documents:
            # Combine title and content for embedding
            text = f"{doc.get('title', '')} {doc.get('content', '')}"
            texts.append(text)
        
        try:
            # Generate embeddings in batches
            batch_size = 100
            embeddings = []
            
            for i in range(0, len(texts), batch_size):
                batch_texts = texts[i:i + batch_size]
                batch_embeddings = self.embedding_model.get_embeddings(batch_texts)
                
                for embedding in batch_embeddings:
                    embeddings.append(embedding.values)
                
                logger.info(f"🔄 Processed {min(i + batch_size, len(texts))}/{len(texts)} documents")
            
            # Add embeddings to documents
            for i, doc in enumerate(documents):
                doc['embedding'] = embeddings[i]
            
            logger.info("✅ Embeddings generated successfully")
            return documents
            
        except Exception as e:
            logger.error(f"❌ Error generating embeddings: {str(e)}")
            raise
    
    def bulk_index_documents(self, index: str, documents: List[Dict[str, Any]]) -> bool:
        """Bulk index documents to Elasticsearch"""
        logger.info(f"🔄 Indexing {len(documents)} documents to {index}...")
        
        try:
            body = []
            for doc in documents:
                # Use document ID if available, otherwise let Elasticsearch generate one
                doc_id = doc.get('id')
                if doc_id:
                    body.append({"index": {"_index": index, "_id": doc_id}})
                else:
                    body.append({"index": {"_index": index}})
                body.append(doc)
            
            response = self.elastic_client.bulk(body=body)
            
            if response["errors"]:
                logger.error("❌ Some documents failed to index")
                for item in response["items"]:
                    if "error" in item.get("index", {}):
                        logger.error(f"Error indexing document: {item['index']['error']}")
                return False
            
            logger.info(f"✅ Successfully indexed {len(documents)} documents to {index}")
            return True
            
        except ElasticsearchException as e:
            logger.error(f"❌ Error indexing documents: {str(e)}")
            raise
    
    def process_file(self, file_path: str, index: str) -> bool:
        """Process a single JSONL file"""
        try:
            logger.info(f"🚀 Processing file: {file_path}")
            
            # Read documents
            documents = self.read_jsonl_file(file_path)
            if not documents:
                logger.warning(f"⚠️  No documents found in {file_path}")
                return True
            
            # Generate embeddings
            documents_with_embeddings = self.generate_embeddings(documents)
            
            # Index to Elasticsearch
            success = self.bulk_index_documents(index, documents_with_embeddings)
            
            if success:
                logger.info(f"🎉 Successfully processed {file_path}")
            else:
                logger.error(f"❌ Failed to process {file_path}")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Error processing {file_path}: {str(e)}")
            return False

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Embed and ingest documents to Elasticsearch")
    parser.add_argument("--index", required=True, help="Elasticsearch index name")
    parser.add_argument("--file", required=True, help="JSONL file path")
    parser.add_argument("--batch-size", type=int, default=100, help="Batch size for processing")
    
    args = parser.parse_args()
    
    try:
        logger.info("🚀 Starting embed and ingest process...")
        logger.info(f"📁 File: {args.file}")
        logger.info(f"📊 Index: {args.index}")
        
        # Initialize processor
        processor = EmbedAndIngest()
        
        # Test connections
        logger.info("🔄 Testing connections...")
        
        # Test Elasticsearch connection
        info = processor.elastic_client.info()
        logger.info(f"✅ Connected to Elasticsearch: {info['cluster_name']}")
        
        # Test Vertex AI connection
        test_embedding = processor.embedding_model.get_embeddings(["test"])
        logger.info("✅ Connected to Vertex AI")
        
        # Process file
        success = processor.process_file(args.file, args.index)
        
        if success:
            logger.info("🎉 Embed and ingest completed successfully!")
            sys.exit(0)
        else:
            logger.error("❌ Embed and ingest failed!")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"❌ Fatal error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()









