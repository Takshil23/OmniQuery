import argparse
import os
from sqlalchemy import create_engine, Column, String, DateTime, Boolean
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
    role = Column(String, default="user")  # user or admin
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

def set_admin(email: str):
    """
    Promote a user to the admin role.
    """
    database_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@db:5432/omniquery")
    
    logger.info(f"Connecting to database at {database_url}")
    
    try:
        engine = create_engine(database_url)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            logger.error(f"User with email '{email}' not found.")
            return
            
        if user.role == "admin":
            logger.warning(f"User '{email}' is already an admin.")
            return
            
        user.role = "admin"
        db.commit()
        
        logger.success(f"Successfully promoted user '{email}' to admin.")
        
    except Exception as e:
        logger.error(f"An error occurred: {e}")
    finally:
        if 'db' in locals() and db:
            db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Promote a user to admin.")
    parser.add_argument("email", type=str, help="Email address of the user to promote.")
    
    args = parser.parse_args()
    
    set_admin(args.email) 