from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import uuid

from app.models.chat import ChatSession, ChatMessage
from app.schemas.chat import ChatSessionCreate, ChatSessionUpdate, MessageCreate


class ChatService:
    @staticmethod
    async def create_session(db: Session, user_id: uuid.UUID, data: ChatSessionCreate) -> ChatSession:
        """Create a new chat session"""
        db_session = ChatSession(
            id=uuid.uuid4(),
            user_id=user_id,
            title=data.title
        )
        db.add(db_session)
        db.commit()
        db.refresh(db_session)
        return db_session

    @staticmethod
    async def get_session(db: Session, session_id: uuid.UUID) -> Optional[ChatSession]:
        """Get a chat session by ID"""
        return db.query(ChatSession).filter(ChatSession.id == session_id).first()

    @staticmethod
    async def get_sessions_by_user(db: Session, user_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[ChatSession]:
        """Get all chat sessions for a user"""
        return db.query(ChatSession)\
            .filter(ChatSession.user_id == user_id)\
            .order_by(ChatSession.updated_at.desc())\
            .offset(skip)\
            .limit(limit)\
            .all()

    @staticmethod
    async def update_session(db: Session, session_id: uuid.UUID, data: ChatSessionUpdate) -> Optional[ChatSession]:
        """Update a chat session"""
        db_session = await ChatService.get_session(db, session_id)
        if db_session:
            for key, value in data.dict(exclude_unset=True).items():
                setattr(db_session, key, value)
            db_session.updated_at = datetime.now()
            db.commit()
            db.refresh(db_session)
        return db_session

    @staticmethod
    async def delete_session(db: Session, session_id: uuid.UUID) -> bool:
        """Delete a chat session"""
        db_session = await ChatService.get_session(db, session_id)
        if db_session:
            db.delete(db_session)
            db.commit()
            return True
        return False

    @staticmethod
    async def create_message(db: Session, data: dict) -> ChatMessage:
        """Create a new chat message"""
        db_message = ChatMessage(**data)
        db.add(db_message)
        db.commit()
        db.refresh(db_message)
        return db_message

    @staticmethod
    async def get_messages_by_session(db: Session, session_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[ChatMessage]:
        """Get all messages for a chat session"""
        return db.query(ChatMessage)\
            .filter(ChatMessage.session_id == session_id)\
            .order_by(ChatMessage.created_at)\
            .offset(skip)\
            .limit(limit)\
            .all() 