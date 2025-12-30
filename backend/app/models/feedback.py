from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.db.base_class import Base

class Feedback(Base):
    """
    Model for storing user feedback.
    """
    __tablename__ = "feedback"
    
    id = Column(PostgreSQLUUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(PostgreSQLUUID, ForeignKey("users.id"), nullable=True)  # Can be anonymous
    message = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    reviewed = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", backref="feedback") 