from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class SystemStatus(BaseModel):
    """System health and resource usage information"""
    cpu_usage: float
    memory_total: int
    memory_used: int
    memory_percent: float
    disk_total: int
    disk_used: int
    disk_percent: float
    database_size: int
    uptime_seconds: float

class UserStats(BaseModel):
    """User activity statistics"""
    total_users: int
    new_users: int
    active_users: int
    total_sessions: int
    total_messages: int
    avg_messages_per_session: float

class StorageInfo(BaseModel):
    """Storage usage information"""
    uploads_size: int
    uploads_count: int
    logs_size: int
    logs_count: int
    total_size: int

class AgentLogBase(BaseModel):
    """Base model for agent log entries"""
    agent_name: str
    task_summary: str
    
class AgentLogCreate(AgentLogBase):
    """Model for creating agent log entries"""
    pass

class AgentLogResponse(AgentLogBase):
    """Model for agent log responses"""
    id: str
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None
    
    class Config:
        orm_mode = True

class FeedbackBase(BaseModel):
    """Base model for feedback entries"""
    message: str
    
class FeedbackCreate(FeedbackBase):
    """Model for creating feedback entries"""
    pass
    
class FeedbackResponse(FeedbackBase):
    """Model for feedback responses"""
    id: str
    user_id: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime] = None
    reviewed: bool = False
    
    class Config:
        orm_mode = True

class FileBase(BaseModel):
    """Base model for file entries"""
    filename: str
    file_type: str
    
class FileCreate(FileBase):
    """Model for creating file entries"""
    url: str
    
class FileResponse(FileBase):
    """Model for file responses"""
    id: str
    user_id: str
    url: str
    created_at: datetime
    
    class Config:
        orm_mode = True

class AgentStatus(BaseModel):
    status: str
    last_active: Optional[datetime] = None
    total_tasks: int = 0

class AgentStatusResponse(BaseModel):
    agents: Dict[str, AgentStatus] 