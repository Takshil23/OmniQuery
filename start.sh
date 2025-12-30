#!/bin/bash

# Start the application using Docker Compose
echo "Starting OmniQuery using Docker Compose..."

# Build the images
docker-compose build

# Start the services
docker-compose up -d

echo "Application is running!"
echo "API: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Default admin user:"
echo "Email: admin@example.com"
echo "Password: admin123"
echo ""
echo "Default test user:"
echo "Email: test@example.com"
echo "Password: test123"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down" 