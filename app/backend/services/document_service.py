"""
Document Service for generating answers and documents
"""

import os
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import zipfile
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

from services.search_service import SearchService
from services.vertex_service import VertexService
from services.storage_service import StorageService

logger = logging.getLogger(__name__)

class DocumentService:
    def __init__(
        self,
        search_service: SearchService,
        vertex_service: VertexService,
        storage_service: StorageService
    ):
        self.search = search_service
        self.vertex = vertex_service
        self.storage = storage_service
    
    async def generate_answer(
        self,
        query: str,
        trade: Optional[str] = None,
        jurisdiction: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate grounded answer with citations"""
        try:
            # Get relevant documents
            documents = await self.search.hybrid_search(
                query=query,
                trade=trade,
                jurisdiction=jurisdiction
            )
            
            if not documents:
                return {
                    "answer": "I don't have information about that topic in my knowledge base.",
                    "citations": []
                }
            
            # Build context for LLM
            context_parts = []
            citations = []
            
            for i, doc in enumerate(documents[:6]):  # Top 6 documents
                context_parts.append(f"[{i+1}] {doc['title']}\n{doc['content'][:500]}...")
                citations.append({
                    "id": doc.get("id", f"doc_{i+1}"),
                    "title": doc.get("title", "Unknown"),
                    "url": doc.get("url", "")
                })
            
            context = "\n\n".join(context_parts)
            
            # System prompt
            system_prompt = (
                "You are a Construction Compliance assistant for Canadian job sites. "
                "Answer ONLY using the provided CONTEXT. For every factual claim, "
                "add a citation in square brackets like [title,id]. "
                "If the answer cannot be derived from the CONTEXT, say you don't know."
            )
            
            # Generate answer
            prompt = f"CONTEXT:\n{context}\n\nQUESTION: {query}\n\nANSWER:"
            
            answer = await self.vertex.generate_text(
                prompt=prompt,
                system_prompt=system_prompt
            )
            
            return {
                "answer": answer,
                "citations": citations
            }
            
        except Exception as e:
            logger.error(f"Answer generation error: {str(e)}")
            raise
    
    async def generate_jsa(
        self,
        task: str,
        height_m: float,
        wind_kmh: float,
        crew_size: int,
        equipment: List[str],
        trade: str,
        jurisdiction: str
    ) -> str:
        """Generate Job Safety Analysis PDF"""
        try:
            # Get relevant safety information
            safety_query = f"{task} safety requirements height {height_m}m wind {wind_kmh}km/h"
            documents = await self.search.hybrid_search(
                query=safety_query,
                trade=trade,
                jurisdiction=jurisdiction
            )
            
            # Build context
            context_parts = []
            for doc in documents[:4]:
                context_parts.append(f"{doc['title']}: {doc['content'][:300]}...")
            
            context = "\n\n".join(context_parts)
            
            # Generate JSA content
            system_prompt = (
                "You produce a Job Safety Analysis tailored to the inputs and grounded "
                "in the provided CONTEXT. Output sections: Scope, Hazards, Controls, "
                "PPE, Rescue Plan, Training Required, Sign-off Checklist. Keep it concise and specific."
            )
            
            prompt = f"""
CONTEXT:
{context}

TASK DETAILS:
- Task: {task}
- Height: {height_m}m
- Wind Speed: {wind_kmh} km/h
- Crew Size: {crew_size}
- Equipment: {', '.join(equipment)}
- Trade: {trade}
- Jurisdiction: {jurisdiction}

Generate a comprehensive JSA:
"""
            
            jsa_content = await self.vertex.generate_text(
                prompt=prompt,
                system_prompt=system_prompt
            )
            
            # Create PDF
            pdf_buffer = io.BytesIO()
            doc = SimpleDocTemplate(pdf_buffer, pagesize=letter)
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1  # Center
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
                spaceBefore=12
            )
            
            # Build PDF content
            story = []
            
            # Title
            story.append(Paragraph("BuildSafe Copilot", title_style))
            story.append(Paragraph("Job Safety Analysis", title_style))
            story.append(Spacer(1, 20))
            
            # Job details table
            job_data = [
                ['Task', task],
                ['Height', f'{height_m}m'],
                ['Wind Speed', f'{wind_kmh} km/h'],
                ['Crew Size', str(crew_size)],
                ['Equipment', ', '.join(equipment)],
                ['Trade', trade],
                ['Jurisdiction', jurisdiction],
                ['Date', datetime.now().strftime('%Y-%m-%d')]
            ]
            
            job_table = Table(job_data, colWidths=[2*inch, 4*inch])
            job_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('BACKGROUND', (1, 0), (1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(job_table)
            story.append(Spacer(1, 20))
            
            # JSA content
            story.append(Paragraph("Safety Analysis", heading_style))
            story.append(Paragraph(jsa_content, styles['Normal']))
            
            # Build PDF
            doc.build(story)
            pdf_content = pdf_buffer.getvalue()
            pdf_buffer.close()
            
            # Upload to storage
            filename = f"jsa_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            pdf_url = await self.storage.upload_file(
                file_content=pdf_content,
                filename=filename,
                content_type="application/pdf"
            )
            
            return pdf_url
            
        except Exception as e:
            logger.error(f"JSA generation error: {str(e)}")
            raise
    
    async def generate_audit_pack(
        self,
        site: str,
        start_date: str,
        end_date: str,
        trade: Optional[str] = None,
        jurisdiction: Optional[str] = None
    ) -> str:
        """Generate compliance audit pack ZIP"""
        try:
            # Search for relevant documents
            query = f"compliance audit {site} {start_date} {end_date}"
            documents = await self.search.hybrid_search(
                query=query,
                trade=trade,
                jurisdiction=jurisdiction
            )
            
            # Create ZIP file
            zip_buffer = io.BytesIO()
            
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Create index.html
                index_html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>BuildSafe Copilot - Audit Pack</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ background: #f0f0f0; padding: 20px; border-radius: 5px; }}
        .document {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
        .meta {{ color: #666; font-size: 0.9em; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>BuildSafe Copilot - Compliance Audit Pack</h1>
        <p><strong>Site:</strong> {site}</p>
        <p><strong>Period:</strong> {start_date} to {end_date}</p>
        <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <h2>Relevant Compliance Documents</h2>
"""
                
                for i, doc in enumerate(documents[:10]):  # Top 10 documents
                    index_html += f"""
    <div class="document">
        <h3>{doc.get('title', 'Unknown Title')}</h3>
        <div class="meta">
            <strong>Source:</strong> {doc.get('source', 'Unknown')} | 
            <strong>Type:</strong> {doc.get('doctype', 'Unknown')} | 
            <strong>Trade:</strong> {doc.get('trade', 'All')} | 
            <strong>Jurisdiction:</strong> {doc.get('jurisdiction', 'All')}
        </div>
        <p>{doc.get('content', '')[:300]}...</p>
        <p><a href="{doc.get('url', '#')}" target="_blank">View Full Document</a></p>
    </div>
"""
                
                index_html += """
</body>
</html>
"""
                
                zip_file.writestr("index.html", index_html)
                
                # Add document summaries as text files
                for i, doc in enumerate(documents[:10]):
                    doc_content = f"""
Title: {doc.get('title', 'Unknown')}
Source: {doc.get('source', 'Unknown')}
Type: {doc.get('doctype', 'Unknown')}
Trade: {doc.get('trade', 'All')}
Jurisdiction: {doc.get('jurisdiction', 'All')}
URL: {doc.get('url', 'N/A')}

Content:
{doc.get('content', 'No content available')}
"""
                    zip_file.writestr(f"document_{i+1:02d}.txt", doc_content)
            
            zip_content = zip_buffer.getvalue()
            zip_buffer.close()
            
            # Upload to storage
            filename = f"audit_pack_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            zip_url = await self.storage.upload_file(
                file_content=zip_content,
                filename=filename,
                content_type="application/zip"
            )
            
            return zip_url
            
        except Exception as e:
            logger.error(f"Audit pack generation error: {str(e)}")
            raise









