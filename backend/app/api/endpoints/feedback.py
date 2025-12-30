from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.feedback import Feedback
from app.schemas.admin import FeedbackCreate, FeedbackResponse

router = APIRouter()

@router.post("/", response_model=FeedbackResponse)
async def create_feedback(
    feedback: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    """
    Submit feedback. Authentication is optional - anonymous feedback is allowed.
    """
    db_feedback = Feedback(
        user_id=current_user.id if current_user else None,
        message=feedback.message,
        reviewed=False
    )
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback

@router.get("/", response_model=List[FeedbackResponse])
async def get_user_feedback(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all feedback submitted by the current user.
    """
    feedback_items = db.query(Feedback).filter(Feedback.user_id == current_user.id).all()
    return feedback_items 