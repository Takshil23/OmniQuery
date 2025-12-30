import os
from sqlalchemy import create_engine, Column, String, DateTime, Boolean, MetaData
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.sql import func
import uuid
from loguru import logger

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(PostgreSQLUUID, primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    name = Column(String)
    avatar_url = Column(String, nullable=True)
    role = Column(String, default="user")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

def init_db():
    """
    Initialize the database and create tables.
    """
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@db:5432/omniquery")
    
    logger.info(f"Connecting to database at {database_url}")
    
    try:
        engine = create_engine(database_url)
        
        logger.info("Creating tables...")
        Base.metadata.create_all(bind=engine)
        logger.success("Tables created successfully.")
        
    except Exception as e:
        logger.error(f"An error occurred: {e}")

if __name__ == "__main__":
    init_db() 