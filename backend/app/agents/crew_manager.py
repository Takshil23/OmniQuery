from typing import List, Dict, Optional
import os
from loguru import logger
try:
    from app.agents.simulated_agent import SimulatedAgent
except ImportError:
    logger.error("SimulatedAgent import failed")
    class SimulatedAgent:
        async def process_message(self, message):
            return "Simulated agent not available. Check imports."

from app.services.vector_store import search_documents, add_document_to_store

class CrewManager:
    """
    Manager for AI agent orchestration using CrewAI.
    In development mode with dummy API keys, it uses SimulatedAgent instead.
    """
    
    def __init__(self):
        # Initialize API keys from environment
        self.api_keys = {
            "gemini": os.getenv("GEMINI_API_KEY", "dummy-key-for-development"),
            "openai": os.getenv("OPENAI_API_KEY", "dummy-key-for-development"),
            "claude": os.getenv("CLAUDE_API_KEY", "dummy-key-for-development"),
            "groq": os.getenv("GROQ_API_KEY", "dummy-key-for-development"),
        }
        
        # Check if all API keys are dummy values
        self.simulation_mode = all(key == "dummy-key-for-development" for key in self.api_keys.values())
        
        # In simulation mode, only initialize simulated agent
        if self.simulation_mode:
            logger.info("Initializing in simulation mode - no real API keys available")
            self.simulated_agent = SimulatedAgent()
        else:
            # Initialize real agents
            try:
                logger.info("Initializing with real API keys")
                self._initialize_real_agents()
            except ImportError as e:
                logger.warning(f"Error initializing real agents: {str(e)}. Falling back to simulation mode.")
                self.simulation_mode = True
                self.simulated_agent = SimulatedAgent()
        
        # Session context storage
        self.session_contexts: Dict[str, Dict] = {}
    
    def _initialize_real_agents(self):
        """Initialize real agent implementations if available"""
        try:
            # Only import these if we're not in simulation mode to avoid errors
            try:
                from app.agents.summarizer_agent import SummarizerAgent
                self.summarizer = SummarizerAgent()
            except ImportError:
                logger.warning("SummarizerAgent not available")
                self.summarizer = None
                
            try:
                from app.agents.reminder_agent import ReminderAgent
                self.reminder = ReminderAgent()
            except ImportError:
                logger.warning("ReminderAgent not available")
                self.reminder = None
                
            try:
                from app.agents.file_processor_agent import FileProcessorAgent
                self.file_processor = FileProcessorAgent()
            except ImportError:
                logger.warning("FileProcessorAgent not available")
                self.file_processor = None
                
            try:
                from app.agents.study_planner_agent import StudyPlannerAgent
                self.study_planner = StudyPlannerAgent()
            except ImportError:
                logger.warning("StudyPlannerAgent not available")
                self.study_planner = None
                
            try:
                from app.agents.feedback_collector_agent import FeedbackCollectorAgent
                self.feedback_collector = FeedbackCollectorAgent()
            except ImportError:
                logger.warning("FeedbackCollectorAgent not available")
                self.feedback_collector = None
                
        except Exception as e:
            logger.error(f"Error initializing real agents: {str(e)}")
            raise
    
    async def process_message(self, message: str, session_id: str, premium_model: bool = False, model_name: str = "gemini"):
        """
        Process a user message and generate an AI response.
        If in simulation mode, uses the simulated agent regardless of model requests.
        """
        # Get or create session context
        context = self.session_contexts.get(session_id, {})
        if not context:
            context = {"history": [], "model": model_name}
            self.session_contexts[session_id] = context
        
        # Add message to history
        context["history"].append({"role": "user", "content": message})
        
        # In simulation mode, always use simulated agent
        if self.simulation_mode:
            logger.info(f"Processing message in simulation mode for session {session_id}")
            try:
                result = await self.simulated_agent.process_message(message)
            except Exception as e:
                logger.error(f"Error in simulated agent: {str(e)}")
                result = "I'm sorry, there was an error processing your request."
        else:
            # If premium model is selected, override model_name
            if premium_model and model_name == "gemini":
                if context.get("premium_model"):
                    model_name = context.get("premium_model", "openai")
                else:
                    model_name = "openai"  # Default premium model
            
            # Store model preference
            context["model"] = model_name
            
            # Determine intent of the message
            intent = self._determine_intent(message)
            
            # Generate response based on intent and message
            logger.info(f"Processing message for session {session_id} with intent: {intent} using model: {model_name}")
            try:
                result = await self._generate_response(message, intent, context, model_name)
            except Exception as e:
                logger.error(f"Error generating response: {str(e)}")
                result = "I'm sorry, there was an error processing your request."
        
        # Add response to history
        context["history"].append({"role": "assistant", "content": result})
        
        return result
    
    def _determine_intent(self, message: str) -> str:
        """
        Determine the intent of the user message.
        """
        message_lower = message.lower()
        
        if any(keyword in message_lower for keyword in ["summarize", "summary", "recap"]):
            return "summarize"
        elif any(keyword in message_lower for keyword in ["remind", "reminder", "schedule", "appointment"]):
            return "reminder"
        elif any(keyword in message_lower for keyword in ["process file", "extract text", "analyze document"]):
            return "process_file"
        elif any(keyword in message_lower for keyword in ["study plan", "learning path", "course", "learn"]):
            return "study_plan"
        elif any(keyword in message_lower for keyword in ["feedback", "improve", "suggestion"]):
            return "feedback"
        else:
            return "general"
    
    async def _generate_response(self, message: str, intent: str, context: Dict, model_name: str) -> str:
        """
        Generate a response based on the message intent using the appropriate agent.
        """
        # Create a task based on the intent
        try:
            if intent == "summarize" and hasattr(self, 'summarizer') and self.summarizer:
                result = await self.summarizer.summarize_content(message, model_name)
            elif intent == "reminder" and hasattr(self, 'reminder') and self.reminder:
                result = await self.reminder.manage_reminder(message, model_name)
            elif intent == "process_file" and hasattr(self, 'file_processor') and self.file_processor:
                result = await self.file_processor.process_file(message, model_name)
            elif intent == "study_plan" and hasattr(self, 'study_planner') and self.study_planner:
                result = await self.study_planner.create_study_plan(message, model_name)
            elif intent == "feedback" and hasattr(self, 'feedback_collector') and self.feedback_collector:
                result = await self.feedback_collector.collect_feedback(message, model_name)
            else:
                # For general queries, use a basic response
                # In production, you might want a dedicated general chat agent
                response = f"I'm your AI assistant using {model_name}. "
                
                if "hello" in message.lower() or "hi" in message.lower():
                    response += "Hello! How can I assist you today?"
                elif "help" in message.lower():
                    response += "I'm here to help with your questions, summarize content, create reminders, and more."
                else:
                    response += f"I understand you're asking about '{message}'. How can I provide more specific assistance?"
                
                result = response
        except Exception as e:
            logger.error(f"Error generating specialized response: {str(e)}")
            # Fall back to simulated response in case of errors
            try:
                result = await self.simulated_agent.process_message(message)
            except Exception as sim_err:
                logger.error(f"Error in fallback simulated agent: {str(sim_err)}")
                result = "I'm sorry, I encountered an error processing your request."
        
        return result
    
    async def process_message_with_context(self, message: str, session_id: str, conversation_context: str, premium_model: bool = False, model_name: str = "gemini"):
        """
        Process a user message with conversation context and generate an AI response.
        This provides ChatGPT-like memory and context awareness.
        """
        # Get or create session context
        context = self.session_contexts.get(session_id, {})
        if not context:
            context = {"history": [], "model": model_name}
            self.session_contexts[session_id] = context
        
        # Add message to history
        context["history"].append({"role": "user", "content": message})
        
        # In simulation mode, always use simulated agent
        if self.simulation_mode:
            logger.info(f"Processing message with context in simulation mode for session {session_id}")
            try:
                # Even in simulation, we can use the context to provide better responses
                enhanced_message = f"Context:\n{conversation_context}\n\nCurrent message: {message}"
                result = await self.simulated_agent.process_message(enhanced_message)
            except Exception as e:
                logger.error(f"Error in simulated agent: {str(e)}")
                result = "I'm sorry, there was an error processing your request."
        else:
            # If premium model is selected, override model_name
            if premium_model and model_name == "gemini":
                if context.get("premium_model"):
                    model_name = context.get("premium_model", "openai")
                else:
                    model_name = "openai"  # Default premium model
            
            # Store model preference
            context["model"] = model_name
            
            # Determine intent of the message
            intent = self._determine_intent(message)
            
            # Generate response based on intent and message with context
            logger.info(f"Processing message with context for session {session_id} with intent: {intent} using model: {model_name}")
            try:
                result = await self._generate_response_with_context(message, intent, context, model_name, conversation_context)
            except Exception as e:
                logger.error(f"Error generating response with context: {str(e)}")
                result = "I'm sorry, there was an error processing your request."
        
        # Add response to history
        context["history"].append({"role": "assistant", "content": result})
        
        return result
    
    async def _generate_response_with_context(self, message: str, intent: str, context: Dict, model_name: str, conversation_context: str) -> str:
        """
        Generate a response based on the message intent using the appropriate agent with conversation context.
        """
        # Create a task based on the intent
        try:
            # First, try to find relevant documents using RAG
            relevant_docs = search_documents(message, k=3)
            rag_context = ""
            if relevant_docs:
                rag_context = "\n\nRelevant documents:\n" + "\n".join([f"- {doc['document'][:200]}..." for doc in relevant_docs])
            
            if intent == "summarize" and hasattr(self, 'summarizer') and self.summarizer:
                # For summarization, include context to understand what to summarize
                enhanced_message = f"Based on our conversation:\n{conversation_context}{rag_context}\n\nPlease summarize: {message}"
                result = await self.summarizer.summarize_content(enhanced_message, model_name)
            elif intent == "reminder" and hasattr(self, 'reminder') and self.reminder:
                # For reminders, context helps understand the user's schedule and preferences
                enhanced_message = f"Given our conversation context:\n{conversation_context}{rag_context}\n\nReminder request: {message}"
                result = await self.reminder.manage_reminder(enhanced_message, model_name)
            elif intent == "process_file" and hasattr(self, 'file_processor') and self.file_processor:
                result = await self.file_processor.process_file(message, model_name)
            elif intent == "study_plan" and hasattr(self, 'study_planner') and self.study_planner:
                # For study plans, context helps understand previous learning goals
                enhanced_message = f"Based on our previous discussion:\n{conversation_context}{rag_context}\n\nStudy plan request: {message}"
                result = await self.study_planner.create_study_plan(enhanced_message, model_name)
            elif intent == "feedback" and hasattr(self, 'feedback_collector') and self.feedback_collector:
                result = await self.feedback_collector.collect_feedback(message, model_name)
            else:
                # For general queries, use context to provide more personalized responses
                # Get the appropriate LLM
                llm = self._get_llm_for_context(model_name)
                
                if llm:
                    # Create a context-aware prompt with RAG
                    context_prompt = f"""You are a helpful AI assistant. Use the conversation context and relevant documents to provide relevant and personalized responses.

Conversation Context:
{conversation_context}{rag_context}

Current User Message: {message}

Please respond in a helpful, contextual manner, taking into account the conversation history and any relevant documents. If the user is referring to something from earlier in the conversation, acknowledge that context in your response.

Response:"""
                    
                    result = llm.predict(context_prompt)
                else:
                    # Fallback response
                    response = f"I'm your AI assistant using {model_name}. "
                    
                    if "hello" in message.lower() or "hi" in message.lower():
                        response += "Hello! How can I assist you today?"
                    elif "help" in message.lower():
                        response += "I'm here to help with your questions, summarize content, create reminders, and more."
                    else:
                        response += f"I understand you're asking about '{message}'. How can I provide more specific assistance?"
                    
                    result = response
        except Exception as e:
            logger.error(f"Error generating specialized response with context: {str(e)}")
            # Fall back to simulated response in case of errors
            try:
                enhanced_message = f"Context:\n{conversation_context}\n\nCurrent message: {message}"
                result = await self.simulated_agent.process_message(enhanced_message)
            except Exception as sim_err:
                logger.error(f"Error in fallback simulated agent: {str(sim_err)}")
                result = "I'm sorry, I encountered an error processing your request."
        
        return result
    
    def _get_llm_for_context(self, model_name: str):
        """
        Get LLM instance for context-aware responses.
        """
        try:
            if model_name == "openai" and OpenAI is not None:
                return OpenAI(api_key=self.api_keys["openai"])
            elif model_name == "claude" and ChatAnthropic is not None:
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
                logger.warning("No LLM modules available for context processing")
                return None
        except Exception as e:
            logger.error(f"Error initializing LLM {model_name} for context: {str(e)}")
            return None 