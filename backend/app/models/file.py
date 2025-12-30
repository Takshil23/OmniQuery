from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.db.base_class import Base

class UserFile(Base):
    """
    Model for storing user uploaded files.
    """
    __tablename__ = "user_files"
    
    id = Column(PostgreSQLUUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(PostgreSQLUUID, ForeignKey("users.id"), nullable=False)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    url = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", backref="files") 