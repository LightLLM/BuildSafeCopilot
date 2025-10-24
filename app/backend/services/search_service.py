"""
Search Service for hybrid search functionality
"""

import logging
from typing import List, Dict, Any, Optional
from services.elastic_service import ElasticService
from services.vertex_service import VertexService

logger = logging.getLogger(__name__)

class SearchService:
    def __init__(self, elastic_service: ElasticService, vertex_service: VertexService):
        self.elastic = elastic_service
        self.vertex = vertex_service
    
    async def hybrid_search(
        self,
        query: str,
        trade: Optional[str] = None,
        jurisdiction: Optional[str] = None,
        k_bm25: int = 20,
        k_vec: int = 50
    ) -> List[Dict[str, Any]]:
        """Perform hybrid search combining BM25 and vector search"""
        try:
            # Get query embedding
            query_embedding = await self.vertex.get_embeddings([query])
            query_vector = query_embedding[0]
            
            # Search all indices
            indices = [
                self.elastic.index_docs,
                self.elastic.index_training,
                self.elastic.index_incidents
            ]
            
            all_results = []
            
            for index in indices:
                # BM25 search
                bm25_results = await self.elastic.bm25_search(
                    query=query,
                    index=index,
                    trade=trade,
                    jurisdiction=jurisdiction,
                    size=k_bm25
                )
                
                # Vector search
                vector_results = await self.elastic.vector_search(
                    query_vector=query_vector,
                    index=index,
                    trade=trade,
                    jurisdiction=jurisdiction,
                    size=k_vec
                )
                
                # Combine results
                all_results.extend(bm25_results)
                all_results.extend(vector_results)
            
            # Deduplicate by ID
            seen_ids = set()
            deduplicated = []
            
            for result in all_results:
                doc_id = result.get("id")
                if doc_id and doc_id not in seen_ids:
                    seen_ids.add(doc_id)
                    deduplicated.append(result)
            
            # Rerank if available
            reranked = await self.vertex.rerank_documents(query, deduplicated)
            
            return reranked[:6]  # Return top 6 results
            
        except Exception as e:
            logger.error(f"Hybrid search error: {str(e)}")
            raise









