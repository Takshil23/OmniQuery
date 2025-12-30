"""
Simplified agent modules for handling AI-powered tasks in the application.
Only includes the basic CrewManager for response generation.
"""

from loguru import logger

# Import main manager
try:
    from app.agents.crew_manager import CrewManager
except ImportError as e:
    logger.error(f"Failed to import CrewManager: {str(e)}")
    class CrewManager:
        async def process_message(self, message, session_id, premium_model=False, model_name="gemini"):
            return "AI agents unavailable. Please check server configuration."

# Import specialized agents with fallbacks
try:
    from app.agents.summarizer_agent import SummarizerAgent
except ImportError:
    logger.warning("SummarizerAgent not available")
    class SummarizerAgent:
        pass

try:
    from app.agents.reminder_agent import ReminderAgent
except ImportError:
    logger.warning("ReminderAgent not available")
    class ReminderAgent:
        pass

try:
    from app.agents.file_processor_agent import FileProcessorAgent
except ImportError:
    logger.warning("FileProcessorAgent not available")
    class FileProcessorAgent:
        pass

try:
    from app.agents.study_planner_agent import StudyPlannerAgent
except ImportError:
    logger.warning("StudyPlannerAgent not available")
    class StudyPlannerAgent:
        pass

try:
    from app.agents.feedback_collector_agent import FeedbackCollectorAgent
except ImportError:
    logger.warning("FeedbackCollectorAgent not available")
    class FeedbackCollectorAgent:
        pass

__all__ = [
    "CrewManager",
    "SummarizerAgent",
    "ReminderAgent",
    "FileProcessorAgent",
    "StudyPlannerAgent",
    "FeedbackCollectorAgent"
] 