from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
import os
from loguru import logger

# Get database URL from environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./omniquery.db")

# Configure engine based on database type
if DATABASE_URL.startswith("sqlite"):
    # SQLite settings (for development)
    engine = create_engine(
        DATABASE_URL, connect_args={"check_same_thread": False}
    )
    logger.info(f"Using SQLite database at {DATABASE_URL}")
else:
    # PostgreSQL or other database settings (for production)
    engine = create_engine(DATABASE_URL)
    logger.info(f"Using database at {DATABASE_URL.split('@')[1] if '@' in DATABASE_URL else DATABASE_URL}")

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """
    Dependency function that yields a SQLAlchemy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 