from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.sql import func
import uuid

from app.db.base_class import Base

class AgentLog(Base):
    """
    Model for storing agent activity logs.
    """
    __tablename__ = "agent_logs"
    
    id = Column(PostgreSQLUUID, primary_key=True, default=uuid.uuid4)
    agent_name = Column(String, nullable=False, index=True)
    task_summary = Column(String, nullable=False)
    details = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True) 