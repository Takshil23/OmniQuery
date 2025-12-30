from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.db.base_class import Base

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(PostgreSQLUUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(PostgreSQLUUID, ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(PostgreSQLUUID, primary_key=True, default=uuid.uuid4)
    session_id = Column(PostgreSQLUUID, ForeignKey("chat_sessions.id"), nullable=False)
    user_id = Column(PostgreSQLUUID, ForeignKey("users.id"), nullable=True)  # Null for AI responses
    content = Column(Text, nullable=False)
    role = Column(String, nullable=False)  # user or assistant
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")
    user = relationship("User", backref="messages") 