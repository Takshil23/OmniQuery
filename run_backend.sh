#!/bin/bash

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "🔄 Pulling GROBID image..."
docker pull lfoppiano/grobid:0.8.1

echo "🔄 Building and starting services..."
docker-compose up -d --build

echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are running
if command -v python3 &> /dev/null; then
    if [ -f backend/scripts/check_services.py ]; then
        python3 backend/scripts/check_services.py
    else
        echo "❌ Service check script not found. You can manually check:"
        echo "   - Backend: http://localhost:8000/health"
        echo "   - GROBID: http://localhost:8070/api/isalive"
    fi
else
    echo "⚠️ Python not found, skipping service check."
    echo "  You can manually check services at:"
    echo "   - Backend: http://localhost:8000/health"
    echo "   - GROBID: http://localhost:8070/api/isalive"
fi

echo ""
echo "🚀 OmniQuery backend should be running at: http://localhost:8000"
echo "📘 GROBID service should be running at: http://localhost:8070"
echo ""
echo "To stop the services, run: docker-compose down" 