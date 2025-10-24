"""
BuildSafe Copilot Backend API
FastAPI application for construction compliance AI
"""

import os
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import zipfile
import io

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

from services.elastic_service import ElasticService
from services.vertex_service import VertexService
from services.storage_service import StorageService
from services.search_service import SearchService
from services.document_service import DocumentService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="BuildSafe Copilot API",
    description="AI-powered construction compliance assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("SERVICE_URL_FRONTEND", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency injection
def get_elastic_service() -> ElasticService:
    return ElasticService()

def get_vertex_service() -> VertexService:
    return VertexService()

def get_storage_service() -> StorageService:
    return StorageService()

def get_search_service() -> SearchService:
    return SearchService(get_elastic_service(), get_vertex_service())

def get_document_service() -> DocumentService:
    return DocumentService(get_search_service(), get_vertex_service(), get_storage_service())

# Request/Response Models
class SearchRequest(BaseModel):
    query: str
    trade: Optional[str] = None
    jurisdiction: Optional[str] = None
    k_bm25: int = 20
    k_vec: int = 50

class AskRequest(BaseModel):
    query: str
    trade: Optional[str] = None
    jurisdiction: Optional[str] = None

class AskResponse(BaseModel):
    answer: str
    citations: List[Dict[str, str]]

class JSARequest(BaseModel):
    task: str
    height_m: float
    wind_kmh: float
    crew_size: int
    equipment: List[str]
    trade: str
    jurisdiction: str

class JSAResponse(BaseModel):
    pdf_url: str

class AuditPackRequest(BaseModel):
    site: str
    start_date: str
    end_date: str
    trade: Optional[str] = None
    jurisdiction: Optional[str] = None

class AuditPackResponse(BaseModel):
    zip_url: str

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

# Search endpoint
@app.post("/search")
async def search(
    request: SearchRequest,
    search_service: SearchService = Depends(get_search_service)
):
    """Raw hybrid search results for debugging"""
    try:
        results = await search_service.hybrid_search(
            query=request.query,
            trade=request.trade,
            jurisdiction=request.jurisdiction,
            k_bm25=request.k_bm25,
            k_vec=request.k_vec
        )
        return {"results": results}
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Ask endpoint
@app.post("/ask", response_model=AskResponse)
async def ask(
    request: AskRequest,
    document_service: DocumentService = Depends(get_document_service)
):
    """AI-powered compliance answers with citations"""
    try:
        result = await document_service.generate_answer(
            query=request.query,
            trade=request.trade,
            jurisdiction=request.jurisdiction
        )
        return AskResponse(
            answer=result["answer"],
            citations=result["citations"]
        )
    except Exception as e:
        logger.error(f"Ask error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# JSA generation endpoint
@app.post("/action/jsa", response_model=JSAResponse)
async def generate_jsa(
    request: JSARequest,
    document_service: DocumentService = Depends(get_document_service)
):
    """Generate Job Safety Analysis PDF"""
    try:
        pdf_url = await document_service.generate_jsa(
            task=request.task,
            height_m=request.height_m,
            wind_kmh=request.wind_kmh,
            crew_size=request.crew_size,
            equipment=request.equipment,
            trade=request.trade,
            jurisdiction=request.jurisdiction
        )
        return JSAResponse(pdf_url=pdf_url)
    except Exception as e:
        logger.error(f"JSA generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Audit pack generation endpoint
@app.post("/action/audit-pack", response_model=AuditPackResponse)
async def generate_audit_pack(
    request: AuditPackRequest,
    document_service: DocumentService = Depends(get_document_service)
):
    """Create compliance audit pack ZIP"""
    try:
        zip_url = await document_service.generate_audit_pack(
            site=request.site,
            start_date=request.start_date,
            end_date=request.end_date,
            trade=request.trade,
            jurisdiction=request.jurisdiction
        )
        return AuditPackResponse(zip_url=zip_url)
    except Exception as e:
        logger.error(f"Audit pack generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=True
    )









