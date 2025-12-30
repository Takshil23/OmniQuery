import logging
from sqlalchemy.orm import Session
import uuid

from app.db.base_class import Base
from app.db.session import engine
from app.models.user import User
from app.models.file import UserFile
from app.models.chat import ChatSession, ChatMessage
from app.models.agent_log import AgentLog
from app.models.feedback import Feedback
from app.auth.password import get_password_hash

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db() -> None:
    """
    Initialize the database tables and create initial data.
    """
    # Create tables
    Base.metadata.create_all(bind=engine)
    logger.info("Created tables")


def create_initial_data(db: Session) -> None:
    """
    Create initial data for the application.
    This is used for development and testing.
    """
    # Create test user if not exists
    user = db.query(User).filter(User.email == "test@example.com").first()
    if not user:
        admin_user = User(
            id=uuid.uuid4(),
            email="admin@example.com",
            password_hash=get_password_hash("admin123"),
            name="Admin User",
            role="admin",
        )
        
        test_user = User(
            id=uuid.uuid4(),
            email="test@example.com",
            password_hash=get_password_hash("test123"),
            name="Test User",
            role="user",
        )
        
        db.add(admin_user)
        db.add(test_user)
        db.commit()
        logger.info("Created sample users")
        
        # Create test chat sessions and messages
        session = ChatSession(
            user_id=test_user.id,
            title="Getting Started",
        )
        db.add(session)
        db.commit()
        
        messages = [
            ChatMessage(
                session_id=session.id,
                user_id=test_user.id,
                content="Hello, I'm new to OmniQuery. What can you help me with?",
                role="user",
            ),
            ChatMessage(
                session_id=session.id,
                content="Welcome to OmniQuery! I can help you with document analysis, create summaries, set reminders, generate study plans, and much more. What would you like to explore today?",
                role="assistant",
            ),
        ]
        
        for message in messages:
            db.add(message)
        
        db.commit()
        logger.info("Created sample chat data")
        
        # Create sample agent logs
        agent_logs = [
            AgentLog(
                agent_name="SummarizerAgent",
                task_summary="Summarized document about artificial intelligence",
                details={"document_id": str(uuid.uuid4()), "word_count": 1250, "success": True}
            ),
            AgentLog(
                agent_name="ReminderAgent",
                task_summary="Set reminder for project deadline",
                details={"user_id": str(test_user.id), "reminder_date": "2023-06-15T14:00:00Z"}
            ),
            AgentLog(
                agent_name="FileProcessorAgent",
                task_summary="Extracted text from PDF resume",
                details={"file_id": str(uuid.uuid4()), "pages": 2, "extraction_method": "PyPDF2"}
            ),
        ]
        
        for log in agent_logs:
            db.add(log)
            
        db.commit()
        logger.info("Created sample agent logs")
        
        # Create sample feedback
        feedback_items = [
            Feedback(
                user_id=test_user.id,
                message="The chat interface is very intuitive and easy to use!",
                reviewed=True
            ),
            Feedback(
                user_id=test_user.id,
                message="Would love to see more document types supported.",
                reviewed=False
            ),
            Feedback(
                message="Anonymous feedback - app crashes when uploading large files.",
                reviewed=False
            ),
        ]
        
        for feedback in feedback_items:
            db.add(feedback)
            
        db.commit()
        logger.info("Created sample feedback")
        
        # Create sample files
        files = [
            UserFile(
                user_id=test_user.id,
                filename="resume.pdf",
                file_type="pdf",
                url="https://res.cloudinary.com/demo/image/upload/sample.pdf"
            ),
            UserFile(
                user_id=test_user.id,
                filename="presentation.pptx",
                file_type="pptx",
                url="https://res.cloudinary.com/demo/raw/upload/sample.pptx"
            ),
            UserFile(
                user_id=admin_user.id,
                filename="report.docx",
                file_type="docx",
                url="https://res.cloudinary.com/demo/raw/upload/sample.docx"
            ),
        ]
        
        for file in files:
            db.add(file)
            
        db.commit()
        logger.info("Created sample files")


if __name__ == "__main__":
    init_db()
    # For direct script execution, would need to create a session:
    # from app.db.session import SessionLocal
    # db = SessionLocal()
    # create_initial_data(db)
    # db.close() 