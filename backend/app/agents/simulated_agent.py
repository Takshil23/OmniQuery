import asyncio
import random
from typing import Dict, Any, List
import json
from loguru import logger
try:
    from app.agents.base_agent import BaseAgent
except ImportError:
    logger.warning("BaseAgent not available, using a minimal implementation")
    class BaseAgent:
        def __init__(self):
            self.name = "BaseAgent"

class SimulatedAgent(BaseAgent):
    """
    Simulated agent for development without real API keys.
    Returns pre-defined responses based on the message content.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "SimulatedAgent"
        logger.info("Initializing simulated agent for development")
        
        # Pre-defined responses for different types of queries
        self.responses = self._load_simulated_responses()
    
    def _load_simulated_responses(self) -> Dict[str, List[str]]:
        """Load simulated responses for different query types"""
        try:
            # In a real implementation, this might load from a JSON file
            return {
                "greeting": [
                    "Hello! I'm a simulated AI assistant for development purposes.",
                    "Hi there! I'm running in simulation mode since no API keys are configured.",
                    "Welcome! I'm a development-mode AI assistant."
                ],
                "question": [
                    "That's an interesting question. In a real environment, I would connect to an LLM to generate a thoughtful response.",
                    "Great question! With API keys configured, I would provide an accurate answer from a real language model.",
                    "I would need to consult an actual language model for this, but I'm running in simulation mode right now."
                ],
                "task": [
                    "I understand you want me to help with this task. In a production environment, I would connect to an AI service to assist you properly.",
                    "I see you need help with a task. With proper API configuration, I would leverage a real LLM to provide assistance.",
                    "This looks like something I could help with using a real language model, but I'm currently in simulation mode."
                ],
                "fallback": [
                    "I'm currently running in simulation mode. With valid API keys, I would provide much more helpful responses.",
                    "As a simulated assistant, my responses are limited. Configure API keys for full functionality.",
                    "I'm a placeholder assistant for development. For real assistance, please configure the necessary API keys."
                ]
            }
        except Exception as e:
            logger.error(f"Error loading simulated responses: {str(e)}")
            return {
                "fallback": ["I'm running in simulation mode. Configure API keys for real functionality."]
            }
    
    async def process_message(self, message: str) -> str:
        """
        Process a user message and return a simulated response.
        
        Args:
            message: The user's message
            
        Returns:
            A pre-defined response based on the message content
        """
        logger.info(f"Processing message in simulation mode: {message[:30]}...")
        
        # Add a small delay to simulate processing time
        await asyncio.sleep(0.5)
        
        # Determine the type of message
        message_lower = message.lower()
        response_type = "fallback"
        
        if any(greeting in message_lower for greeting in ["hello", "hi", "hey", "greetings"]):
            response_type = "greeting"
        elif any(question in message_lower for question in ["?", "what", "how", "why", "when", "where", "who", "explain"]):
            response_type = "question"
        elif any(task in message_lower for task in ["can you", "please", "help", "assist", "create", "generate", "write"]):
            response_type = "task"
        
        # Select a random response from the appropriate category
        possible_responses = self.responses.get(response_type, self.responses["fallback"])
        response = random.choice(possible_responses)
        
        # Add a clarification that this is a simulated response
        response += "\n\n[Note: This is a simulated response. Configure API keys for actual AI responses.]"
        
        return response 