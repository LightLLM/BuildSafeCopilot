# BuildSafe Copilot Demo Script

## Overview
This demo script showcases BuildSafe Copilot's capabilities for construction compliance assistance, document generation, and safety management.

## Demo Setup (5 minutes)

### Prerequisites Check
- [ ] Elastic Cloud project created
- [ ] Google Cloud project with Vertex AI enabled
- [ ] Service account key downloaded
- [ ] Environment variables configured
- [ ] Seed data ingested

### Quick Start Commands
```bash
# Start backend
cd app/backend
uvicorn main:app --host 0.0.0.0 --port 8080

# Start frontend (new terminal)
cd app/frontend
pnpm dev
```

## Demo Scenarios (15 minutes)

### Scenario 1: Compliance Query (3 minutes)
**Objective**: Demonstrate AI-powered compliance assistance with citations

**Steps**:
1. Open browser to `http://localhost:3000`
2. In chat interface, ask: "What are the fall protection requirements for work at 10 feet height?"
3. Show how the AI provides:
   - Detailed answer with specific requirements
   - Citations with clickable links
   - Grounded information from compliance documents

**Expected Result**: 
- Comprehensive answer about fall protection
- Citations to OSHA/CSA documents
- Specific height requirements and equipment needs

### Scenario 2: Trade-Specific Query (2 minutes)
**Objective**: Show filtering by trade and jurisdiction

**Steps**:
1. Ask: "What are the electrical safety requirements for lockout/tagout procedures?"
2. Highlight how the system:
   - Filters results by electrical trade
   - Provides jurisdiction-specific information
   - Cites relevant electrical safety standards

**Expected Result**:
- Electrical-specific safety procedures
- Lockout/tagout requirements
- Citations to electrical safety standards

### Scenario 3: Job Safety Analysis Generation (5 minutes)
**Objective**: Demonstrate automated JSA document creation

**Steps**:
1. Navigate to Actions Panel
2. Fill out JSA form:
   - Task: "Roof repair work"
   - Height: 15 meters
   - Wind Speed: 25 km/h
   - Crew Size: 3
   - Equipment: Safety Harness, Hard Hat, Safety Glasses
   - Trade: General
   - Jurisdiction: Ontario
3. Click "Generate JSA"
4. Show the generated PDF with:
   - Comprehensive safety analysis
   - Specific hazards identified
   - Control measures recommended
   - PPE requirements
   - Emergency procedures

**Expected Result**:
- Professional JSA document
- Site-specific safety measures
- Downloadable PDF format

### Scenario 4: Audit Pack Creation (3 minutes)
**Objective**: Demonstrate compliance audit documentation

**Steps**:
1. In Actions Panel, fill out Audit Pack form:
   - Site: "Downtown Construction Site"
   - Start Date: 2024-01-01
   - End Date: 2024-01-31
   - Trade: General
   - Jurisdiction: Saskatchewan
2. Click "Create Audit Pack"
3. Show the generated ZIP file containing:
   - Index HTML with document summaries
   - Individual compliance documents
   - Organized by relevance and date

**Expected Result**:
- Comprehensive audit documentation
- Organized compliance evidence
- Downloadable ZIP archive

### Scenario 5: Incident Learning (2 minutes)
**Objective**: Show how incident data informs safety practices

**Steps**:
1. Ask: "What can we learn from recent ladder safety incidents?"
2. Show how the system:
   - References actual incident reports
   - Provides corrective actions
   - Suggests prevention measures

**Expected Result**:
- Incident-based safety insights
- Corrective action recommendations
- Prevention strategies

## Key Features to Highlight

### 1. Hybrid Search
- Combines BM25 text search with vector similarity
- Provides comprehensive results from multiple sources
- Filters by trade, jurisdiction, and document type

### 2. Grounded AI
- All answers backed by cited sources
- No hallucination or made-up information
- Transparent citation system

### 3. Document Generation
- Automated JSA creation
- Compliance audit packs
- Professional formatting and branding

### 4. Multi-Jurisdiction Support
- Federal, provincial, and territorial regulations
- Trade-specific requirements
- Language support (English/French)

## Troubleshooting

### Common Issues
1. **Backend not starting**: Check environment variables
2. **No search results**: Verify Elastic indices are populated
3. **AI errors**: Confirm Vertex AI is enabled
4. **Document generation fails**: Check GCS bucket permissions

### Quick Fixes
```bash
# Check Elastic connection
python scripts/elastic/setup_indices.py

# Re-ingest data
python scripts/embed_and_ingest.py --index cc_docs --file scripts/seed/seed_cc_docs.jsonl

# Test backend health
curl http://localhost:8080/health
```

## Demo Conclusion

### Key Takeaways
1. **AI-Powered Compliance**: Intelligent assistance for construction safety
2. **Grounded Responses**: All answers backed by authoritative sources
3. **Document Automation**: Streamlined JSA and audit pack generation
4. **Multi-Source Integration**: Combines regulations, training, and incidents
5. **Scalable Architecture**: Built for enterprise deployment

### Next Steps
1. Deploy to Google Cloud Run
2. Integrate with existing safety management systems
3. Expand document types and jurisdictions
4. Add mobile application support

## Questions & Answers

### Q: How accurate are the AI responses?
A: All responses are grounded in the provided compliance documents. The system never generates information not present in the knowledge base.

### Q: Can this integrate with existing systems?
A: Yes, the API is designed for integration with existing safety management and compliance systems.

### Q: What about data privacy?
A: No personal data is collected or stored. All queries are processed anonymously.

### Q: How often is the knowledge base updated?
A: The system can be updated with new regulations and standards as they become available.

### Q: What's the cost of running this system?
A: Costs scale with usage. Elastic Cloud and Vertex AI offer pay-as-you-go pricing models.









