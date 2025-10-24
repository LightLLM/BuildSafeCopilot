#!/bin/bash
# BuildSafe Copilot Setup Script
# Automated setup for local development

set -e

echo "🚀 BuildSafe Copilot Setup Script"
echo "=================================="

# Check prerequisites
echo "📋 Checking prerequisites..."

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ and try again."
    exit 1
fi

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.11+ and try again."
    exit 1
fi

# Check pnpm
if ! command -v pnpm &> /dev/null; then
    echo "⚠️  pnpm not found. Installing pnpm..."
    npm install -g pnpm
fi

echo "✅ Prerequisites check passed"

# Setup backend
echo "🔧 Setting up backend..."
cd app/backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Setup environment file
if [ ! -f ".env" ]; then
    echo "📝 Creating backend environment file..."
    cp env.example .env
    echo "⚠️  Please edit app/backend/.env with your actual values"
fi

cd ../..

# Setup frontend
echo "🔧 Setting up frontend..."
cd app/frontend

# Install dependencies
echo "📦 Installing Node.js dependencies..."
pnpm install

# Setup environment file
if [ ! -f ".env.local" ]; then
    echo "📝 Creating frontend environment file..."
    cp env.example .env.local
    echo "⚠️  Please edit app/frontend/.env.local with your actual values"
fi

cd ../..

# Setup Elastic indices
echo "🔧 Setting up Elastic indices..."
if [ -f "scripts/elastic/setup_indices.py" ]; then
    echo "📊 Creating Elastic indices..."
    python3 scripts/elastic/setup_indices.py
else
    echo "⚠️  Elastic setup script not found. Please run manually:"
    echo "   python3 scripts/elastic/setup_indices.py"
fi

# Ingest seed data
echo "📊 Ingesting seed data..."
if [ -f "scripts/embed_and_ingest.py" ]; then
    echo "📥 Ingesting compliance documents..."
    python3 scripts/embed_and_ingest.py --index cc_docs --file scripts/seed/seed_cc_docs.jsonl
    
    echo "📥 Ingesting training materials..."
    python3 scripts/embed_and_ingest.py --index cc_training --file scripts/seed/seed_cc_training.jsonl
    
    echo "📥 Ingesting incident reports..."
    python3 scripts/embed_and_ingest.py --index cc_incidents --file scripts/seed/seed_cc_incidents.jsonl
else
    echo "⚠️  Ingest script not found. Please run manually:"
    echo "   python3 scripts/embed_and_ingest.py --index cc_docs --file scripts/seed/seed_cc_docs.jsonl"
fi

echo ""
echo "🎉 Setup completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Edit environment files with your actual values:"
echo "   - app/backend/.env"
echo "   - app/frontend/.env.local"
echo ""
echo "2. Start the backend:"
echo "   cd app/backend && source venv/bin/activate && uvicorn main:app --host 0.0.0.0 --port 8080"
echo ""
echo "3. Start the frontend (in a new terminal):"
echo "   cd app/frontend && pnpm dev"
echo ""
echo "4. Open your browser to http://localhost:3000"
echo ""
echo "📚 For more information, see the README.md file"




