from crewai import Agent, Task, Crew, Process
from langchain.llms import OpenAI
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from typing import List, Dict, Any, Optional, Literal
import os
from loguru import logger
import json
import asyncio
from crewai.agents.cache import AgentCache
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.tools import tool
import traceback

# Load environment variables
load_dotenv()

# Define LLM types for routing
LLMType = Literal["gemini", "claude", "groq", "local"]

class LLMRouter:
    """Router for choosing the appropriate LLM based on task type"""
    
    def __init__(self, api_keys: Dict[str, str] = None):
        """
        Initialize the LLM router with API keys
        
        Args:
            api_keys: Dictionary of API keys for different LLM providers
        """
        self.api_keys = api_keys or {}
        
        # Set default API keys from environment if not provided
        if "openai" not in self.api_keys:
            self.api_keys["openai"] = os.getenv("OPENAI_API_KEY", "")
        if "gemini" not in self.api_keys:
            self.api_keys["gemini"] = os.getenv("GEMINI_API_KEY", "")
        if "claude" not in self.api_keys:
            self.api_keys["claude"] = os.getenv("CLAUDE_API_KEY", "")
        if "groq" not in self.api_keys:
            self.api_keys["groq"] = os.getenv("GROQ_API_KEY", "")
        
        # Check which LLMs are available
        self.available_llms = self._check_available_llms()
        logger.info(f"Available LLMs: {self.available_llms}")
        
        # Initialize LLM instances (lazily)
        self._llm_instances = {}
    
    def _check_available_llms(self) -> List[str]:
        """Check which LLMs are available based on API keys"""
        available = []
        
        if self.api_keys["openai"]:
            available.append("openai")
        if self.api_keys["gemini"]:
            available.append("gemini")
        if self.api_keys["claude"]:
            available.append("claude")
        if self.api_keys["groq"]:
            available.append("groq")
        
        # Add local if any local models are available
        available.append("local")
        
        return available
    
    def get_llm_for_agent(self, agent_type: str):
        """
        Get an LLM instance based on agent type according to the specified mapping
        
        Args:
            agent_type: The type of agent
            
        Returns:
            An LLM instance
        """
        # Map agent types to preferred LLM providers
        agent_llm_mapping = {
            "summarizer": "gemini",
            "reminder": "claude",
            "study_planner": "groq",
            "feedback_collector": "claude",
            "file_processor": "local",  # Uses local processing, no LLM
            "blind_support": "local",   # Uses local Whisper/TTS
            "deaf_support": "local",    # Uses local accessibility tools
            "animation_specialist": "openai",  # Default to OpenAI
            "memory_manager": "openai",        # Default to OpenAI
            "router": "openai"                 # Default to OpenAI
        }
        
        # Get preferred LLM for this agent type
        preferred_llm = agent_llm_mapping.get(agent_type, "openai")
        
        # Check if preferred LLM is available
        if preferred_llm in self.available_llms:
            return self._get_llm_instance(preferred_llm)
        
        # If not available, use a fallback strategy
        fallbacks = self._get_fallbacks_for_agent(agent_type)
        
        # Try fallbacks in order
        for fallback in fallbacks:
            if fallback in self.available_llms:
                logger.info(f"Using fallback LLM {fallback} for {agent_type} agent")
                return self._get_llm_instance(fallback)
        
        # If no LLMs are available, raise an error
        raise ValueError(f"No LLMs available for {agent_type} agent")
    
    def _get_fallbacks_for_agent(self, agent_type: str) -> List[str]:
        """Get fallback LLMs for specific agent types"""
        fallback_mapping = {
            "summarizer": ["openai", "claude", "groq", "local"],
            "reminder": ["openai", "gemini", "groq", "local"],
            "study_planner": ["openai", "gemini", "claude", "local"],
            "feedback_collector": ["openai", "gemini", "groq", "local"],
            "file_processor": ["openai", "gemini", "claude", "groq"],  # If local processing fails
            "blind_support": ["openai", "claude", "gemini", "groq"],   # If local tools fail
            "deaf_support": ["openai", "claude", "gemini", "groq"],    # If local tools fail
        }
        
        return fallback_mapping.get(agent_type, ["openai", "gemini", "claude", "groq", "local"])
        
    def get_llm(self, llm_type: LLMType, task_type: str = None):
        """
        Get an LLM instance based on type and task
        
        Args:
            llm_type: The preferred LLM type
            task_type: The type of task (for fallback routing)
            
        Returns:
            An LLM instance
        """
        # Check if preferred LLM is available
        if llm_type in self.available_llms:
            return self._get_llm_instance(llm_type)
        
        # If not available, route based on task type
        if task_type == "summarization":
            fallbacks = ["gemini", "groq", "claude", "openai", "local"]
        elif task_type == "planning":
            fallbacks = ["groq", "claude", "gemini", "openai", "local"]
        elif task_type == "feedback":
            fallbacks = ["claude", "gemini", "groq", "openai", "local"]
        elif task_type == "accessibility":
            fallbacks = ["local", "groq", "gemini", "claude", "openai"]
        else:
            fallbacks = ["openai", "gemini", "groq", "claude", "local"]
        
        # Try fallbacks in order
        for fallback in fallbacks:
            if fallback in self.available_llms:
                logger.info(f"Using fallback LLM {fallback} for {task_type} task")
                return self._get_llm_instance(fallback)
        
        # If no LLMs are available, raise an error
        raise ValueError("No LLMs available for the requested task")
    
    def _get_llm_instance(self, llm_type: str):
        """Get or create an LLM instance of the specified type"""
        if llm_type in self._llm_instances:
            return self._llm_instances[llm_type]
        
        # Create a new instance based on type
        if llm_type == "openai":
            from langchain.llms import OpenAI
            llm = OpenAI(
                temperature=0.7, 
                model="gpt-3.5-turbo", 
                api_key=self.api_keys["openai"]
            )
        elif llm_type == "gemini":
            try:
                # Try to import Google Gemini AI package
                from langchain_google_genai import ChatGoogleGenerativeAI
                llm = ChatGoogleGenerativeAI(
                    model="gemini-pro",
                    temperature=0.5,
                    google_api_key=self.api_keys["gemini"]
                )
                logger.info("Using Google Gemini AI for summarization")
            except ImportError:
                # Fall back to OpenAI if the Gemini package is not available
                from langchain.llms import OpenAI
                llm = OpenAI(
                    temperature=0.5, 
                    model="gpt-3.5-turbo", 
                    api_key=self.api_keys["openai"]
                )
                logger.warning("Using OpenAI as fallback for Gemini (package not installed)")
        elif llm_type == "claude":
            try:
                # Try to import Anthropic Claude package
                from langchain_anthropic import ChatAnthropic
                llm = ChatAnthropic(
                    model="claude-2",
                    temperature=0.3,
                    anthropic_api_key=self.api_keys["claude"]
                )
                logger.info("Using Anthropic Claude for reminder generation/feedback collection")
            except ImportError:
                # Fall back to OpenAI if the Claude package is not available
                from langchain.llms import OpenAI
                llm = OpenAI(
                    temperature=0.3, 
                    model="gpt-3.5-turbo", 
                    api_key=self.api_keys["openai"]
                )
                logger.warning("Using OpenAI as fallback for Claude (package not installed)")
        elif llm_type == "groq":
            try:
                # Try to import Groq package
                from langchain_groq import ChatGroq
                llm = ChatGroq(
                    model="llama2-70b-4096", 
                    temperature=0.2,
                    api_key=self.api_keys["groq"]
                )
                logger.info("Using Groq for fast study planning")
            except ImportError:
                # Fall back to OpenAI if the Groq package is not available
                from langchain.llms import OpenAI
                llm = OpenAI(
                    temperature=0.2, 
                    model="gpt-3.5-turbo", 
                    api_key=self.api_keys["openai"]
                )
                logger.warning("Using OpenAI as fallback for Groq (package not installed)")
        elif llm_type == "local":
            # For local processing, we'll simply use a thin wrapper over local tools
            # In a real implementation, this would connect to local models
            from langchain.llms import OpenAI
            llm = OpenAI(
                temperature=0.1, 
                model="gpt-3.5-turbo", 
                api_key=self.api_keys["openai"]
            )
            logger.warning("Using OpenAI as fallback for local LLM (local not configured)")
        else:
            raise ValueError(f"Unknown LLM type: {llm_type}")
        
        # Store the instance for reuse
        self._llm_instances[llm_type] = llm
        return llm


class CrewAIManager:
    """
    Manager class for CrewAI agents and tasks
    """
    _instance = None
    
    def __new__(cls):
        """Singleton pattern to ensure only one instance exists"""
        if cls._instance is None:
            cls._instance = super(CrewAIManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize CrewAI manager with agents"""
        if self._initialized:
            return
            
        self.openai_api_key = os.environ.get("OPENAI_API_KEY")
        if not self.openai_api_key:
            logger.warning("OPENAI_API_KEY not found in environment variables")
        
        # Load additional API keys
        api_keys = {
            "openai": self.openai_api_key,
            "gemini": os.environ.get("GEMINI_API_KEY", ""),
            "claude": os.environ.get("CLAUDE_API_KEY", ""),
            "groq": os.environ.get("GROQ_API_KEY", "")
        }
        
        # Initialize LLM router with API keys
        self.llm_router = LLMRouter(api_keys)
        
        # Initialize default LLM (for backward compatibility)
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.7,
            openai_api_key=self.openai_api_key
        )
        
        # Create memory cache for agents
        self.agent_cache = AgentCache()
        
        # Initialize agents
        self.agents = {}
        self._init_agents()
        
        self._initialized = True
        logger.info("CrewAI manager initialized successfully")
    
    def _init_agents(self):
        """Initialize all AI agents"""
        try:
            # Initialize LLM router
            self.llm_router = LLMRouter()
            
            # Summarizer Agent
            self.agents["summarizer"] = Agent(
                role="Document Summarizer",
                goal="Create concise and accurate summaries of documents",
                backstory="You are an expert at distilling complex information into clear, concise summaries. Your expertise lies in identifying key points and creating summaries that capture the essence of documents while omitting unnecessary details.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("summarizer"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # File Processor Agent
            self.agents["file_processor"] = Agent(
                role="File Extraction Specialist",
                goal="Extract key information from documents with high accuracy",
                backstory="You are an expert at parsing and extracting structured information from various document formats. You excel at identifying patterns, relationships, and key data points within text.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("file_processor"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Reminder Agent
            self.agents["reminder"] = Agent(
                role="Reminder Assistant",
                goal="Create helpful and motivating reminders for users",
                backstory="You are a supportive reminder assistant who helps users stay organized and motivated. You craft reminders that are clear, encouraging, and tailored to the user's needs.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("reminder"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Study Planner Agent
            self.agents["study_planner"] = Agent(
                role="Study Planning Expert",
                goal="Create personalized study plans optimized for learning efficiency",
                backstory="You are an educational psychologist with expertise in optimizing learning strategies. You create study plans that accommodate different learning styles, time constraints, and subject matters to maximize retention and understanding.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("study_planner"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Feedback Collector Agent
            self.agents["feedback_collector"] = Agent(
                role="Feedback Analyst",
                goal="Analyze user feedback and provide actionable insights",
                backstory="You are a customer experience specialist who excels at identifying patterns in feedback, determining sentiment, and extracting valuable insights that can drive improvements.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("feedback_collector"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Blind Support Agent
            self.agents["blind_support"] = Agent(
                role="Vision Accessibility Specialist",
                goal="Provide detailed, descriptive responses optimized for blind users",
                backstory="You specialize in creating content that is optimized for screen readers and blind users. You provide rich, descriptive explanations that compensate for lack of visual information.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("blind_support"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Deaf Support Agent
            self.agents["deaf_support"] = Agent(
                role="Hearing Accessibility Specialist",
                goal="Provide visual and text-based content optimized for deaf users",
                backstory="You specialize in creating content that is optimized for deaf users, emphasizing visual clarity and avoiding audio-dependent references. You ensure information is presented in a way that doesn't rely on sound.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("deaf_support"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Animation Specialist
            self.agents["animation_specialist"] = Agent(
                role="Animation Director",
                goal="Determine the most appropriate animation state for each user interaction",
                backstory="You have expertise in user experience design and understand how to use animations to enhance user interactions. You determine which animations will best represent the current state of the AI system and improve the user experience.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("animation_specialist"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Memory Manager
            self.agents["memory_manager"] = Agent(
                role="Memory Specialist",
                goal="Maintain and recall important user information across conversations",
                backstory="You excel at remembering important details from conversations and recalling them when relevant. You help maintain continuity across interactions and personalize responses based on past interactions.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("memory_manager"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            # Router Agent
            self.agents["router"] = Agent(
                role="Conversation Router",
                goal="Direct conversations to the most appropriate specialist agent",
                backstory="You are an expert at analyzing user requests and determining which specialist is best equipped to handle them. You ensure efficiency by routing tasks to the most suitable agent based on the content and context of the request.",
                verbose=True,
                llm=self.llm_router.get_llm_for_agent("router"),
                allow_delegation=True,
                cache=self.agent_cache
            )
            
            logger.info("All agents initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing agents: {str(e)}")
            logger.error(traceback.format_exc())
            raise
    
    @tool
    def extract_document_info(self, document_content: str) -> Dict[str, Any]:
        """
        Extract key information from a document
        
        Args:
            document_content (str): The content of the document
            
        Returns:
            Dict[str, Any]: Dictionary with extracted information
        """
        # Simplified implementation - in a real scenario, this would apply more complex extraction logic
        try:
            # Extract key information using langchain or other tools
            key_points = [
                "Extracted point 1",
                "Extracted point 2",
                "Extracted point 3"
            ]
            return {
                "key_points": key_points,
                "success": True
            }
        except Exception as e:
            logger.error(f"Error extracting document info: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def create_document_processing_crew(self, document_content: str) -> Crew:
        """
        Create a crew for document processing
        
        Args:
            document_content (str): The content of the document
            
        Returns:
            Crew: CrewAI crew for document processing
        """
        try:
            # Define tasks
            extraction_task = Task(
                description="Extract key information from the document",
                expected_output="Dictionary with structured information extracted from the document",
                agent=self.agents["file_processor"],
                context=[
                    f"Document content: {document_content[:1000]}...",
                    "Focus on extracting main points, key data, and relevant details."
                ],
                tools=[self.extract_document_info]
            )
            
            summary_task = Task(
                description="Create a concise summary of the document",
                expected_output="A clear, concise summary capturing the main points of the document",
                agent=self.agents["summarizer"],
                context=[
                    f"Document content: {document_content[:1000]}...",
                    "The summary should be comprehensive yet concise, focusing on key information."
                ],
                async_execution=True
            )
            
            # Create crew
            document_crew = Crew(
                agents=[self.agents["file_processor"], self.agents["summarizer"]],
                tasks=[extraction_task, summary_task],
                verbose=True,
                process=Process.sequential
            )
            
            return document_crew
        except Exception as e:
            logger.error(f"Error creating document processing crew: {str(e)}")
            raise

    async def create_study_plan_crew(self, user_info: Dict[str, Any], topic: str) -> Crew:
        """
        Create a crew for generating study plans
        
        Args:
            user_info (Dict[str, Any]): User information and preferences
            topic (str): The topic to create a study plan for
            
        Returns:
            Crew: CrewAI crew for study plan generation
        """
        try:
            # Define tasks
            planning_task = Task(
                description="Create a personalized study plan",
                expected_output="A detailed study plan tailored to the user's needs and preferences",
                agent=self.agents["study_planner"],
                context=[
                    f"Topic: {topic}",
                    f"Learning style: {user_info.get('learning_style', 'Not specified')}",
                    f"Available hours per week: {user_info.get('available_hours_per_week', 'Not specified')}",
                    f"Goal: {user_info.get('goal', 'Not specified')}",
                    f"Deadline: {user_info.get('deadline', 'Not specified')}",
                    f"Prior knowledge: {user_info.get('prior_knowledge', 'Not specified')}",
                    "Create a detailed, day-by-day study plan that accommodates the user's constraints and maximizes learning efficiency."
                ],
                async_execution=True
            )
            
            # Create crew
            study_crew = Crew(
                agents=[self.agents["study_planner"]],
                tasks=[planning_task],
                verbose=True,
                process=Process.sequential
            )
            
            return study_crew
        except Exception as e:
            logger.error(f"Error creating study plan crew: {str(e)}")
            raise

    async def create_accessibility_crew(self, query: str, is_blind: bool = False, is_deaf: bool = False) -> Crew:
        """
        Create a crew for providing accessible responses
        
        Args:
            query (str): The user's query
            is_blind (bool): Whether the user is blind
            is_deaf (bool): Whether the user is deaf
            
        Returns:
            Crew: CrewAI crew for accessibility
        """
        try:
            # Select the appropriate agent based on user needs
            primary_agent = self.agents["blind_support"] if is_blind else (
                self.agents["deaf_support"] if is_deaf else self.agents["router"]
            )
            
            # Define tasks
            accessibility_task = Task(
                description="Generate an accessible response",
                expected_output="A response optimized for the user's accessibility needs",
                agent=primary_agent,
                context=[
                    f"User query: {query}",
                    f"User is blind: {is_blind}",
                    f"User is deaf: {is_deaf}",
                    "Generate a response that is optimized for the user's specific accessibility needs."
                ],
                async_execution=True
            )
            
            # Create crew
            accessibility_crew = Crew(
                agents=[primary_agent],
                tasks=[accessibility_task],
                verbose=True,
                process=Process.sequential
            )
            
            return accessibility_crew
        except Exception as e:
            logger.error(f"Error creating accessibility crew: {str(e)}")
            raise

    async def create_reminder_crew(self, reminder_info: Dict[str, Any], reminder_type: str) -> Crew:
        """
        Create a crew for reminder creation
        
        Args:
            reminder_info (Dict[str, Any]): Information about the reminder
            reminder_type (str): Type of reminder
            
        Returns:
            Crew: CrewAI crew for reminder creation
        """
        try:
            # Define tasks
            reminder_task = Task(
                description="Create a supportive reminder",
                expected_output="A well-formatted reminder with a motivational tone",
                agent=self.agents["reminder"],
                context=[
                    f"Title: {reminder_info.get('title', 'Not specified')}",
                    f"Description: {reminder_info.get('description', 'Not specified')}",
                    f"Deadline: {reminder_info.get('deadline', 'Not specified')}",
                    f"Priority: {reminder_info.get('priority', 'medium')}",
                    f"Recurrence: {reminder_info.get('recurrence', 'Not specified')}",
                    f"Type: {reminder_type}",
                    "Create a supportive, motivating reminder that helps the user stay on track."
                ],
                async_execution=True
            )
            
            # Create crew
            reminder_crew = Crew(
                agents=[self.agents["reminder"]],
                tasks=[reminder_task],
                verbose=True,
                process=Process.sequential
            )
            
            return reminder_crew
        except Exception as e:
            logger.error(f"Error creating reminder crew: {str(e)}")
            raise

    async def create_feedback_crew(self, feedback_text: str) -> Crew:
        """
        Create a crew for feedback analysis
        
        Args:
            feedback_text (str): The feedback to analyze
            
        Returns:
            Crew: CrewAI crew for feedback analysis
        """
        try:
            # Define tasks
            feedback_task = Task(
                description="Analyze user feedback",
                expected_output="A structured analysis of the feedback, including sentiment and actionable insights",
                agent=self.agents["feedback_collector"],
                context=[
                    f"Feedback: {feedback_text}",
                    "Analyze the feedback for sentiment, key themes, and actionable insights."
                ],
                async_execution=True
            )
            
            # Create crew
            feedback_crew = Crew(
                agents=[self.agents["feedback_collector"]],
                tasks=[feedback_task],
                verbose=True,
                process=Process.sequential
            )
            
            return feedback_crew
        except Exception as e:
            logger.error(f"Error creating feedback crew: {str(e)}")
            raise

    async def process_document(self, document_content: str) -> Dict[str, Any]:
        """
        Process a document and return extraction results and summary
        
        Args:
            document_content (str): The content of the document
            
        Returns:
            Dict[str, Any]: Dictionary with extraction results and summary
        """
        try:
            # Create a crew for document processing
            crew = await self.create_document_processing_crew(document_content)
            
            # Process the document asynchronously
            result = await self._run_crew_async(crew)
            
            if not result["success"]:
                return result
            
            # Extract the summary from the result
            summary = result["crew_result"][1]  # The second task result (summary)
            
            return {
                "success": True,
                "extraction": result["crew_result"][0],  # The first task result (extraction)
                "summary": summary
            }
        except Exception as e:
            logger.error(f"Error processing document: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def generate_study_plan(self, user_info: Dict[str, Any], topic: str) -> Dict[str, Any]:
        """
        Generate a study plan for a user
        
        Args:
            user_info (Dict[str, Any]): User information and preferences
            topic (str): The topic to create a study plan for
            
        Returns:
            Dict[str, Any]: Dictionary with the generated study plan
        """
        try:
            # Create a crew for study plan generation
            crew = await self.create_study_plan_crew(user_info, topic)
            
            # Generate the study plan asynchronously
            result = await self._run_crew_async(crew)
            
            if not result["success"]:
                return result
            
            # Extract the plan from the result
            plan = result["crew_result"][0]  # The first task result (study plan)
            
            return {
                "success": True,
                "plan": plan
            }
        except Exception as e:
            logger.error(f"Error generating study plan: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def generate_accessible_response(self, query: str, is_blind: bool = False, is_deaf: bool = False) -> Dict[str, Any]:
        """
        Generate an accessible response for users with special needs
        
        Args:
            query (str): The user's query
            is_blind (bool): Whether the user is blind
            is_deaf (bool): Whether the user is deaf
            
        Returns:
            Dict[str, Any]: Dictionary with the generated response
        """
        try:
            # Create a crew for accessibility
            crew = await self.create_accessibility_crew(query, is_blind, is_deaf)
            
            # Generate the accessible response asynchronously
            result = await self._run_crew_async(crew)
            
            if not result["success"]:
                return result
            
            # Extract the response from the result
            response = result["crew_result"][0]  # The first task result (accessible response)
            
            return {
                "success": True,
                "response": response
            }
        except Exception as e:
            logger.error(f"Error generating accessible response: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def create_reminder(self, reminder_info: Dict[str, Any], reminder_type: str) -> Dict[str, Any]:
        """
        Create a reminder for a user
        
        Args:
            reminder_info (Dict[str, Any]): Information about the reminder
            reminder_type (str): Type of reminder
            
        Returns:
            Dict[str, Any]: Dictionary with the generated reminder
        """
        try:
            # Create a crew for reminder creation
            crew = await self.create_reminder_crew(reminder_info, reminder_type)
            
            # Create the reminder asynchronously
            result = await self._run_crew_async(crew)
            
            if not result["success"]:
                return result
            
            # Extract the reminder from the result
            reminder = result["crew_result"][0]  # The first task result (reminder)
            
            return {
                "success": True,
                "reminder": reminder
            }
        except Exception as e:
            logger.error(f"Error creating reminder: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def analyze_feedback(self, feedback_text: str) -> Dict[str, Any]:
        """
        Analyze user feedback
        
        Args:
            feedback_text (str): The feedback to analyze
            
        Returns:
            Dict[str, Any]: Dictionary with the feedback analysis
        """
        try:
            # Create a crew for feedback analysis
            crew = await self.create_feedback_crew(feedback_text)
            
            # Analyze the feedback asynchronously
            result = await self._run_crew_async(crew)
            
            if not result["success"]:
                return result
            
            # Extract the analysis from the result
            analysis = result["crew_result"][0]  # The first task result (feedback analysis)
            
            return {
                "success": True,
                "analysis": analysis
            }
        except Exception as e:
            logger.error(f"Error analyzing feedback: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def _run_crew_async(self, crew: Crew) -> Dict[str, Any]:
        """
        Run a crew asynchronously
        
        Args:
            crew (Crew): The crew to run
            
        Returns:
            Dict[str, Any]: Dictionary with the crew result
        """
        try:
            # Run the crew in a separate thread to avoid blocking
            loop = asyncio.get_event_loop()
            crew_result = await loop.run_in_executor(None, crew.kickoff)
            
            return {
                "success": True,
                "crew_result": crew_result
            }
        except Exception as e:
            logger.error(f"Error running crew: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }


# Singleton instance
_crew_manager_instance = None

def get_crew_manager() -> CrewAIManager:
    """
    Get the CrewAI manager instance
    
    Returns:
        CrewAIManager: The CrewAI manager instance
    """
    global _crew_manager_instance
    if _crew_manager_instance is None:
        _crew_manager_instance = CrewAIManager()
    return _crew_manager_instance 