from fastapi import APIRouter
from app.api.endpoints import auth, users, ai, feedback, chat, admin

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users.router, prefix="/users", tags=["Users"])
# api_router.include_router(files.router, prefix="/files", tags=["Files"])
api_router.include_router(ai.router, prefix="/ai", tags=["AI Agents"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(admin.router, prefix="/admin", tags=["Admin"]) 