from typing import Dict, Any, Optional
import os
from loguru import logger
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
except ImportError:
    logger.warning("langchain_google_genai not available")
    ChatGoogleGenerativeAI = None

try:
    from langchain_anthropic import ChatAnthropic
except ImportError:
    logger.warning("langchain_anthropic not available")
    ChatAnthropic = None

try:
    from langchain_groq import ChatGroq
except ImportError:
    logger.warning("langchain_groq not available")
    ChatGroq = None

try:
    from langchain.llms.openai import OpenAI
except ImportError:
    try:
        from langchain_openai import OpenAI
    except ImportError:
        logger.warning("OpenAI modules not available")
        OpenAI = None

class BaseAgent:
    """
    Base class for all AI agents in the application.
    Provides common functionality like LLM access.
    """
    
    def __init__(self):
        self.name = "BaseAgent"
        # Initialize API keys from environment
        self.api_keys = {
            "gemini": os.getenv("GEMINI_API_KEY", "dummy-key-for-development"),
            "openai": os.getenv("OPENAI_API_KEY", "dummy-key-for-development"),
            # Support both CLAUDE_API_KEY and older ANTHROPIC_API_KEY env var for compatibility
            "claude": os.getenv("CLAUDE_API_KEY", os.getenv("ANTHROPIC_API_KEY", "dummy-key-for-development")),
            "groq": os.getenv("GROQ_API_KEY", "dummy-key-for-development"),
        }
        # Default Claude model (can be overridden via env var CLAUDE_MODEL)
        self.claude_model = os.getenv("CLAUDE_MODEL", "haiku-4.5")
        # Default LLM for the app (can be set to 'claude', 'openai', 'gemini', etc.)
        self.default_llm = os.getenv("DEFAULT_LLM", "gemini")
    
    def get_llm(self, model_name: str = "gemini"):
        """
        Get the LLM based on the selected model.
        Default is Gemini.
        
        Args:
            model_name: Name of the model to use ('gemini', 'openai', 'claude', 'groq')
            
        Returns:
            An initialized LLM instance
        """
        # Allow overriding the global default LLM via env var DEFAULT_LLM
        if not model_name or model_name == "gemini":
            model_name = self.default_llm

        logger.info(f"Initializing LLM: {model_name}")
        
        try:
            if model_name == "openai" and OpenAI is not None:
                return OpenAI(api_key=self.api_keys["openai"])
            elif (model_name == "claude" or model_name.startswith("claude")) and ChatAnthropic is not None:
                # Allow explicit model selection via model_name like 'claude-haiku-4.5'
                # or via env var CLAUDE_MODEL (preferred). Fall back to self.claude_model.
                chosen_model = self.claude_model
                if model_name != "claude" and model_name.startswith("claude-"):
                    # extract portion after first dash: 'claude-haiku-4.5' -> 'haiku-4.5'
                    try:
                        chosen_model = model_name.split("-", 1)[1]
                    except Exception:
                        chosen_model = self.claude_model
                # Pass the selected model to the Anthropic client if supported
                try:
                    return ChatAnthropic(api_key=self.api_keys["claude"], model=chosen_model)
                except TypeError:
                    # If the ChatAnthropic constructor does not accept a model parameter,
                    # fall back to passing only the api key.
                    return ChatAnthropic(api_key=self.api_keys["claude"])
            elif model_name == "groq" and ChatGroq is not None:
                return ChatGroq(api_key=self.api_keys["groq"])
            elif ChatGoogleGenerativeAI is not None:  # Default to Gemini
                return ChatGoogleGenerativeAI(
                    model="gemini-1.5-pro",
                    google_api_key=self.api_keys["gemini"],
                    temperature=0.7
                )
            else:
                logger.warning("No LLM modules available, returning None")
                return None
        except Exception as e:
            logger.error(f"Error initializing LLM {model_name}: {str(e)}")
            # Fall back to simulation mode
            logger.info("Falling back to simulation mode")
            return None 

    async def process_message(self, message: str, model_name: str = "gemini") -> str:
        """
        Process a user message and generate an appropriate response.
        To be implemented by specific agent subclasses.
        
        Args:
            message: The user message to process
            model_name: The LLM to use for processing
            
        Returns:
            The agent's response to the message
        """
        raise NotImplementedError("Subclasses must implement process_message")
        
    def _log_action(self, action: str, details: Optional[Dict[str, Any]] = None):
        """
        Log an agent action with optional details.
        
        Args:
            action: The action being performed
            details: Optional dictionary of action details
        """
        log_message = f"{self.name} - {action}"
        if details:
            log_message += f": {details}"
        logger.info(log_message) 