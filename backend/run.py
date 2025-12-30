import uvicorn
import os
from loguru import logger

logger.add("logs/backend_startup.log", rotation="10 MB")

logger.info("Starting backend application")

def load_env_manual(file_path=".env"):
    try:
        with open(file_path, 'r', encoding='utf-8-sig') as f:
            for line in f:
                if line.strip() and not line.startswith('#'):
                    key, value = line.strip().split('=', 1)
                    os.environ[key] = value
                    logger.info(f"Loaded env var: {key}")
        logger.info(".env file loaded manually")
    except Exception as e:
        logger.error(f"Error loading .env file manually: {e}")

if __name__ == "__main__":
    try:
        load_env_manual()
        port = int(os.getenv("PORT", 8000))
        logger.info(f"Port set to {port}")
        
        logger.info("Starting Uvicorn server")
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=port,
            reload=True
        )
    except Exception as e:
        logger.error(f"Error starting Uvicorn: {e}") 