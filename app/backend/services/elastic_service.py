"""
Elastic Service for document storage and search
"""

import os
import logging
from typing import List, Dict, Any, Optional
from elasticsearch import Elasticsearch
from elasticsearch.exceptions import ConnectionError, NotFoundError, RequestError

logger = logging.getLogger(__name__)

class ElasticService:
    def __init__(self):
        self.client = self._create_client()
        self.index_docs = os.getenv("ELASTIC_INDEX_DOCS", "cc_docs")
        self.index_training = os.getenv("ELASTIC_INDEX_TRAINING", "cc_training")
        self.index_incidents = os.getenv("ELASTIC_INDEX_INCIDENTS", "cc_incidents")
    
    def _create_client(self) -> Elasticsearch:
        """Create Elasticsearch client"""
        endpoint = os.getenv("ELASTIC_ENDPOINT")
        api_key = os.getenv("ELASTIC_API_KEY")
        cloud_id = os.getenv("ELASTIC_CLOUD_ID")
        
        # Check if we're in demo mode (using placeholder credentials)
        if (not endpoint or not api_key or 
            endpoint == "https://your-elastic-endpoint.com" or 
            api_key == "your-elastic-api-key" or
            cloud_id == "your-elastic-cloud-id"):
            logger.warning("Elastic credentials not configured - running in demo mode")
            return None  # Return None to indicate demo mode
        
        try:
            # Try to create Elasticsearch client using Cloud ID if available
            if cloud_id and cloud_id != "your-elastic-cloud-id":
                client = Elasticsearch(
                    cloud_id=cloud_id,
                    api_key=api_key
                )
            else:
                client = Elasticsearch(
                    hosts=[endpoint],
                    api_key=api_key
                )
            # Test the connection
            client.info()
            logger.info("Successfully connected to Elasticsearch")
            return client
        except Exception as e:
            logger.warning(f"Failed to connect to Elasticsearch: {str(e)} - running in demo mode")
            return None  # Return None to indicate demo mode
    
    def _get_demo_search_results(self, query: str, trade: Optional[str], jurisdiction: Optional[str], size: int) -> List[Dict[str, Any]]:
        """Return demo search results when Elastic is not configured"""
        demo_results = [
            {
                "id": "demo-1",
                "title": "Construction Safety Requirements",
                "content": "All construction workers must wear appropriate personal protective equipment (PPE) including hard hats, safety glasses, and steel-toed boots. Fall protection is required when working at heights above 6 feet.",
                "url": "https://demo.osha.gov/safety-requirements",
                "source": "OSHA",
                "doctype": "regulation",
                "trade": "general",
                "jurisdiction": "Federal"
            },
            {
                "id": "demo-2", 
                "title": "Electrical Safety Standards",
                "content": "Electrical work requires proper training and certification. All electrical installations must comply with National Electrical Code (NEC) standards. Lockout/tagout procedures are mandatory for electrical maintenance.",
                "url": "https://demo.nfpa.org/electrical-safety",
                "source": "NFPA",
                "doctype": "standard",
                "trade": "electrical",
                "jurisdiction": "Federal"
            },
            {
                "id": "demo-3",
                "title": "Scaffolding Safety Guidelines", 
                "content": "Scaffolding must be erected by qualified personnel and inspected daily. Guardrails and toe boards are required on all open sides. Load capacity must not be exceeded.",
                "url": "https://demo.osha.gov/scaffolding-safety",
                "source": "OSHA",
                "doctype": "guideline",
                "trade": "general",
                "jurisdiction": "Federal"
            }
        ]
        
        # Filter by trade and jurisdiction if specified
        filtered_results = demo_results
        if trade:
            filtered_results = [r for r in filtered_results if r.get("trade") == trade or r.get("trade") == "general"]
        if jurisdiction:
            filtered_results = [r for r in filtered_results if r.get("jurisdiction") == jurisdiction or r.get("jurisdiction") == "Federal"]
        
        return filtered_results[:size]
    
    async def bm25_search(
        self,
        query: str,
        index: str,
        trade: Optional[str] = None,
        jurisdiction: Optional[str] = None,
        size: int = 20
    ) -> List[Dict[str, Any]]:
        """Perform BM25 text search"""
        if self.client is None:
            # Demo mode - return sample data
            return self._get_demo_search_results(query, trade, jurisdiction, size)
        
        try:
            # Build query with filters
            must_clauses = [{"match": {"content": query}}]
            
            if trade:
                must_clauses.append({"term": {"trade": trade}})
            
            if jurisdiction:
                must_clauses.append({"term": {"jurisdiction": jurisdiction}})
            
            search_body = {
                "query": {
                    "bool": {
                        "must": must_clauses
                    }
                },
                "size": size,
                "_source": ["id", "title", "content", "url", "source", "doctype", "trade", "jurisdiction"]
            }
            
            response = self.client.search(index=index, body=search_body)
            return [hit["_source"] for hit in response["hits"]["hits"]]
            
        except (ConnectionError, NotFoundError, RequestError) as e:
            logger.error(f"BM25 search error: {str(e)}")
            raise
    
    async def vector_search(
        self,
        query_vector: List[float],
        index: str,
        trade: Optional[str] = None,
        jurisdiction: Optional[str] = None,
        size: int = 50
    ) -> List[Dict[str, Any]]:
        """Perform vector similarity search"""
        if self.client is None:
            # Demo mode - return sample data
            return self._get_demo_search_results("vector search", trade, jurisdiction, size)
        
        try:
            # Build query with filters
            must_clauses = [
                {
                    "knn": {
                        "field": "embedding",
                        "query_vector": query_vector,
                        "k": size,
                        "num_candidates": size * 2
                    }
                }
            ]
            
            if trade:
                must_clauses.append({"term": {"trade": trade}})
            
            if jurisdiction:
                must_clauses.append({"term": {"jurisdiction": jurisdiction}})
            
            search_body = {
                "query": {
                    "bool": {
                        "must": must_clauses
                    }
                },
                "size": size,
                "_source": ["id", "title", "content", "url", "source", "doctype", "trade", "jurisdiction"]
            }
            
            response = self.client.search(index=index, body=search_body)
            return [hit["_source"] for hit in response["hits"]["hits"]]
            
        except (ConnectionError, NotFoundError, RequestError) as e:
            logger.error(f"Vector search error: {str(e)}")
            raise
    
    async def get_document(self, doc_id: str, index: str) -> Optional[Dict[str, Any]]:
        """Get a specific document by ID"""
        try:
            response = self.client.get(index=index, id=doc_id)
            return response["_source"]
        except ElasticsearchException:
            return None
    
    async def bulk_index(self, index: str, documents: List[Dict[str, Any]]) -> bool:
        """Bulk index documents"""
        try:
            body = []
            for doc in documents:
                body.append({"index": {"_index": index, "_id": doc.get("id")}})
                body.append(doc)
            
            response = self.client.bulk(body=body)
            return not response["errors"]
            
        except (ConnectionError, NotFoundError, RequestError) as e:
            logger.error(f"Bulk index error: {str(e)}")
            raise
    
    async def create_index_template(self) -> bool:
        """Create index template for cc_* indices (simplified for serverless)"""
        try:
            # For Elastic Cloud Serverless, we'll create indices directly
            # Skip template creation as it may not be supported
            logger.info("Skipping index template creation for serverless")
            return True
            
        except (ConnectionError, NotFoundError, RequestError) as e:
            logger.error(f"Index template creation error: {str(e)}")
            raise
    
    async def create_indices(self) -> bool:
        """Create the three required indices"""
        try:
            indices = [self.index_docs, self.index_training, self.index_incidents]
            
            for index in indices:
                if not self.client.indices.exists(index=index):
                    # Create index with mapping for serverless
                    mapping = {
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
                    self.client.indices.create(index=index, body=mapping)
                    logger.info(f"Created index: {index}")
                else:
                    logger.info(f"Index already exists: {index}")
            
            return True
            
        except (ConnectionError, NotFoundError, RequestError) as e:
            logger.error(f"Index creation error: {str(e)}")
            raise




