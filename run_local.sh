#!/bin/bash

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "pip3 is not installed. Please install pip3 first."
    exit 1
fi

# Check if Docker is installed for GROBID
if ! command -v docker &> /dev/null; then
    echo "⚠️ Docker is not installed. GROBID functionality will not be available."
    GROBID_AVAILABLE=false
else
    GROBID_AVAILABLE=true
fi

# Create a virtual environment
echo "🔄 Creating a virtual environment..."
python3 -m venv backend/venv

# Activate the virtual environment
echo "🔄 Activating virtual environment..."
source backend/venv/bin/activate

# Install dependencies
echo "🔄 Installing dependencies..."
pip install -r backend/requirements_merged.txt

# Start GROBID if Docker is available
if [ "$GROBID_AVAILABLE" = true ]; then
    echo "🔄 Starting GROBID service..."
    docker pull lfoppiano/grobid:0.8.1
    docker run -d -p 8070:8070 --name omniquery-grobid lfoppiano/grobid:0.8.1
fi

# Start the backend
echo "🔄 Starting the backend..."
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 