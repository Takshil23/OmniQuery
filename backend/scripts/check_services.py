#!/usr/bin/env python3
import requests
import time
import sys
from loguru import logger

def check_backend_health():
    """Check if the backend is healthy"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            logger.info("✅ Backend is healthy")
            return True
        else:
            logger.error(f"❌ Backend health check failed with status code: {response.status_code}")
            return False
    except requests.RequestException as e:
        logger.error(f"❌ Failed to connect to backend: {e}")
        return False

def check_grobid_health():
    """Check if GROBID is healthy"""
    try:
        response = requests.get("http://localhost:8070/api/isalive", timeout=5)
        if response.status_code == 200:
            logger.info("✅ GROBID is healthy")
            return True
        else:
            logger.error(f"❌ GROBID health check failed with status code: {response.status_code}")
            return False
    except requests.RequestException as e:
        logger.error(f"❌ Failed to connect to GROBID: {e}")
        return False

def main():
    """Main function to check all services"""
    logger.info("Checking OmniQuery services...")
    
    # Wait a bit for services to start up
    time.sleep(2)
    
    backend_healthy = check_backend_health()
    grobid_healthy = check_grobid_health()
    
    if backend_healthy and grobid_healthy:
        logger.info("🚀 All services are up and running!")
        return 0
    else:
        logger.error("❌ Some services are not running correctly")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 