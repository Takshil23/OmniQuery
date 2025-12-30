# Check if Docker is installed
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "Docker is not installed. Please install Docker first."
    exit 1
}

# Check if Docker Compose is installed
if (-not (Get-Command docker-compose -ErrorAction SilentlyContinue)) {
    Write-Host "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
}

Write-Host "🔄 Pulling GROBID image..."
docker pull lfoppiano/grobid:0.8.1

Write-Host "🔄 Building and starting services..."
docker-compose up -d --build

Write-Host "⏳ Waiting for services to start..."
Start-Sleep -Seconds 10

# Check if Python is installed
if (Get-Command python -ErrorAction SilentlyContinue) {
    if (Test-Path backend\scripts\check_services.py) {
        python backend\scripts\check_services.py
    } else {
        Write-Host "❌ Service check script not found. You can manually check:"
        Write-Host "   - Backend: http://localhost:8000/health"
        Write-Host "   - GROBID: http://localhost:8070/api/isalive"
    }
} else {
    Write-Host "⚠️ Python not found, skipping service check."
    Write-Host "  You can manually check services at:"
    Write-Host "   - Backend: http://localhost:8000/health"
    Write-Host "   - GROBID: http://localhost:8070/api/isalive"
}

Write-Host ""
Write-Host "🚀 OmniQuery backend should be running at: http://localhost:8000"
Write-Host "📘 GROBID service should be running at: http://localhost:8070"
Write-Host ""
$stopMessage = "To stop the services, run: docker-compose down"
Write-Host $stopMessage 