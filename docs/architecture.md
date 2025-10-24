# BuildSafe Copilot Architecture

## Overview

BuildSafe Copilot is an AI-powered construction compliance assistant that combines Elastic's hybrid search capabilities with Google Cloud's Vertex AI to provide accurate, grounded answers about construction safety regulations and generate compliance documents.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                           │
│                    (Next.js Frontend)                          │
└─────────────────────┬───────────────────────────────────────────┘
                      │ HTTPS/REST API
┌─────────────────────▼───────────────────────────────────────────┐
│                    API Gateway                                 │
│                   (FastAPI Backend)                            │
└─────────────────────┬───────────────────────────────────────────┘
                      │
        ┌─────────────┼─────────────┐
        │             │             │
┌───────▼──────┐ ┌───▼────┐ ┌──────▼──────┐
│   Elastic    │ │ Vertex │ │   Google    │
│   Cloud      │ │   AI   │ │   Cloud     │
│ (Serverless) │ │        │ │  Storage    │
└──────────────┘ └────────┘ └─────────────┘
```

## Components

### Frontend (Next.js)
- **Framework**: Next.js 14 with App Router
- **Styling**: Tailwind CSS with shadcn/ui components
- **Features**: 
  - Chat interface for compliance queries
  - Actions panel for document generation
  - Real-time citation display
  - Responsive design

### Backend (FastAPI)
- **Framework**: FastAPI with Python 3.11
- **Endpoints**:
  - `POST /ask` - AI-powered compliance answers
  - `POST /search` - Raw hybrid search results
  - `POST /action/jsa` - Job Safety Analysis generation
  - `POST /action/audit-pack` - Compliance audit pack creation
- **Features**:
  - Hybrid search (BM25 + vector similarity)
  - Grounded AI responses with citations
  - PDF and ZIP document generation
  - Error handling and logging

### Data Layer (Elastic Cloud)
- **Service**: Elastic Cloud Serverless
- **Indices**:
  - `cc_docs` - Compliance documents and regulations
  - `cc_training` - Training materials and certifications
  - `cc_incidents` - Safety incidents and corrective actions
- **Features**:
  - Hybrid search (BM25 + kNN)
  - 768-dimensional vector embeddings
  - Metadata filtering by trade and jurisdiction

### AI Services (Vertex AI)
- **Models**:
  - Gemini 1.5 Pro for text generation
  - text-embedding-004 for vector embeddings
  - Vertex AI Ranking (optional)
- **Features**:
  - Grounded generation with context
  - Citation-based responses
  - Structured document generation

### Storage (Google Cloud Storage)
- **Purpose**: Generated documents and artifacts
- **Features**:
  - PDF storage for JSA documents
  - ZIP files for audit packs
  - Signed URLs for secure access

## Data Flow

### Query Processing
1. User submits query through frontend
2. Backend performs hybrid search in Elastic
3. Top results passed to Vertex AI as context
4. AI generates grounded response with citations
5. Response returned to frontend with citation links

### Document Generation
1. User fills out form (JSA or Audit Pack)
2. Backend searches for relevant compliance documents
3. AI generates structured document content
4. Document rendered to PDF/ZIP format
5. File uploaded to GCS with signed URL
6. Download link provided to user

## Security Considerations

- **Authentication**: Service account-based authentication
- **Authorization**: IAM roles and policies
- **Data Protection**: Encrypted data in transit and at rest
- **Secrets Management**: Google Secret Manager
- **Network Security**: HTTPS-only communication

## Scalability

- **Horizontal Scaling**: Cloud Run auto-scaling
- **Caching**: Elastic Cloud caching
- **Load Balancing**: Google Cloud Load Balancer
- **Monitoring**: Cloud Monitoring and Logging

## Compliance

- **Data Privacy**: No personal data collection
- **Licensing**: Apache 2.0 license
- **Standards**: Follows construction safety standards
- **Audit Trail**: Comprehensive logging and monitoring









