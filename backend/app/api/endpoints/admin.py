from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import psutil
from datetime import datetime, timedelta

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.chat import ChatSession, ChatMessage
from app.schemas.user import UserResponse, UserCreate, UserUpdate
from app.schemas.admin import SystemStatus, UserStats, StorageInfo, AgentStatusResponse, AgentLogResponse, AgentStatus
from app.auth.password import get_password_hash
from app.models.agent_log import AgentLog
from app.agents import CrewManager, SummarizerAgent, ReminderAgent, FileProcessorAgent, StudyPlannerAgent, FeedbackCollectorAgent
from sqlalchemy import and_

router = APIRouter()

# Helper function to check if user is admin
def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access admin resources"
        )
    return current_user

@router.get("/users", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """
    Get all users (admin only).
    """
    users = db.query(User).offset(skip).limit(limit).all()
    return users

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """
    Get a specific user by ID (admin only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/users", response_model=UserResponse)
async def create_user(
    user_create: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """
    Create a new user (admin only).
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_create.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    db_user = User(
        email=user_create.email,
        password_hash=get_password_hash(user_create.password),
        name=user_create.name,
        role=user_create.role or "user"
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """
    Update a user (admin only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update fields
    update_data = user_update.dict(exclude_unset=True)
    if "password" in update_data:
        update_data["password_hash"] = get_password_hash(update_data.pop("password"))
    
    for key, value in update_data.items():
        setattr(user, key, value)
    
    db.commit()
    db.refresh(user)
    return user

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """
    Delete a user (admin only).
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check not deleting self
    if str(user.id) == str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    db.delete(user)
    db.commit()
    return None

@router.get("/system/status", response_model=SystemStatus)
async def get_system_status(
    current_user: User = Depends(get_admin_user)
):
    """
    Get system status information (admin only).
    """
    # CPU usage
    cpu_percent = psutil.cpu_percent(interval=1)
    
    # Memory usage
    memory = psutil.virtual_memory()
    
    # Disk usage
    disk = psutil.disk_usage('/')
    
    # Get database file size if using SQLite
    db_path = os.getenv("DATABASE_URL", "").replace("sqlite:///", "")
    db_size = 0
    if db_path and os.path.exists(db_path):
        db_size = os.path.getsize(db_path)
    
    # System uptime
    uptime = datetime.now() - datetime.fromtimestamp(psutil.boot_time())
    
    return SystemStatus(
        cpu_usage=cpu_percent,
        memory_total=memory.total,
        memory_used=memory.used,
        memory_percent=memory.percent,
        disk_total=disk.total,
        disk_used=disk.used,
        disk_percent=disk.percent,
        database_size=db_size,
        uptime_seconds=uptime.total_seconds()
    )

@router.get("/stats/users", response_model=UserStats)
async def get_user_stats(
    days: Optional[int] = Query(30, description="Number of days to include in stats"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """
    Get user statistics (admin only).
    """
    # Total users
    total_users = db.query(User).count()
    
    # New users in last N days
    date_cutoff = datetime.now() - timedelta(days=days)
    new_users = db.query(User).filter(User.created_at >= date_cutoff).count()
    
    # Active users (users with chat sessions in last N days)
    active_users = db.query(ChatSession) \
        .filter(ChatSession.created_at >= date_cutoff) \
        .distinct(ChatSession.user_id) \
        .count()
    
    # Total chat sessions
    total_sessions = db.query(ChatSession).count()
    
    # Total messages
    total_messages = db.query(ChatMessage).count()
    
    # Average messages per session
    avg_messages = 0
    if total_sessions > 0:
        avg_messages = total_messages / total_sessions
    
    return UserStats(
        total_users=total_users,
        new_users=new_users,
        active_users=active_users,
        total_sessions=total_sessions,
        total_messages=total_messages,
        avg_messages_per_session=avg_messages
    )

@router.get("/storage", response_model=StorageInfo)
async def get_storage_info(
    current_user: User = Depends(get_admin_user)
):
    """
    Get storage usage information (admin only).
    """
    # Check uploads directory
    uploads_path = os.path.join("uploads")
    uploads_size = 0
    uploads_count = 0
    
    if os.path.exists(uploads_path):
        for root, dirs, files in os.walk(uploads_path):
            uploads_count += len(files)
            for file in files:
                file_path = os.path.join(root, file)
                uploads_size += os.path.getsize(file_path)
    
    # Check logs directory
    logs_path = os.path.join("logs")
    logs_size = 0
    logs_count = 0
    
    if os.path.exists(logs_path):
        for root, dirs, files in os.walk(logs_path):
            logs_count += len(files)
            for file in files:
                file_path = os.path.join(root, file)
                logs_size += os.path.getsize(file_path)
    
    return StorageInfo(
        uploads_size=uploads_size,
        uploads_count=uploads_count,
        logs_size=logs_size,
        logs_count=logs_count,
        total_size=uploads_size + logs_size
    )

@router.get("/agents/status", response_model=AgentStatusResponse)
async def get_agents_status(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """
    List all available agents and their status.
    """
    # Instantiate agents
    agents = {
        "FileProcessorAgent": FileProcessorAgent(),
        "SummarizerAgent": SummarizerAgent(),
        "FeedbackCollectorAgent": FeedbackCollectorAgent(),
        "ReminderAgent": ReminderAgent(),
        "StudyPlannerAgent": StudyPlannerAgent(),
    }
    # Query logs for last_active and total_tasks
    agent_status = {}
    for name, agent in agents.items():
        last_log = db.query(AgentLog).filter(AgentLog.agent_name == name).order_by(AgentLog.timestamp.desc()).first()
        total_tasks = db.query(AgentLog).filter(AgentLog.agent_name == name).count()
        status = "active" if last_log and (last_log.timestamp is not None) else "idle"
        last_active = last_log.timestamp if last_log else None
        agent_status[name] = AgentStatus(
            status=status,
            last_active=last_active,
            total_tasks=total_tasks
        )
    return AgentStatusResponse(agents=agent_status)

@router.get("/agents/logs", response_model=List[AgentLogResponse])
async def get_agents_logs(
    agent_name: Optional[str] = Query(None),
    days: Optional[int] = Query(7),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_user)
):
    """
    Get recent activity logs for agents (with optional filters).
    """
    query = db.query(AgentLog)
    if agent_name:
        query = query.filter(AgentLog.agent_name == agent_name)
    if days:
        from datetime import datetime, timedelta
        since = datetime.utcnow() - timedelta(days=days)
        query = query.filter(AgentLog.timestamp >= since)
    logs = query.order_by(AgentLog.timestamp.desc()).limit(100).all()
    return [AgentLogResponse.from_orm(log) for log in logs] 