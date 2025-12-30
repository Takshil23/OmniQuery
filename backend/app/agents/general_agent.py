from typing import Dict, Any, Optional
from loguru import logger

from app.agents.base_agent import BaseAgent

class GeneralAgent(BaseAgent):
    """
    A general-purpose agent that handles common chat interactions.
    This is the default agent for handling user messages that don't require specialized processing.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "GeneralAgent"
    
    async def process_message(self, message: str, model_name: str = "gemini") -> str:
        """
        Process a user message and generate an appropriate response.
        
        Args:
            message: The user message to process
            model_name: The LLM to use for processing
            
        Returns:
            The agent's response to the message
        """
        self._log_action("Processing message", {"message": message[:50] + "..." if len(message) > 50 else message})
        
        # Get the appropriate LLM based on the model name
        llm = self.get_llm(model_name)
        
        # For simple greeting patterns, we can respond without calling the LLM
        if message.lower() in ["hello", "hi", "hey", "greetings"]:
            return f"Hello! I'm OmniQuery's AI assistant. How can I help you today?"
        
        if "help" in message.lower() and len(message) < 10:
            return "I'm your AI assistant that can help answer questions, process files, solve math problems, and more. What would you like to know?"
        
        # For all other messages, use the LLM to generate a response
        try:
            # Format prompt for the LLM with instructions to act as a helpful assistant
            prompt = f"""You are a helpful AI assistant from OmniQuery.
            
            Respond to the following user message in a helpful, concise, and friendly manner:
            
            User: {message}
            
            Your response:"""
            
            # Get response from LLM
            response = llm.predict(prompt)
            
            # Clean up the response if needed
            if response.startswith("Your response:"):
                response = response.replace("Your response:", "").strip()
                
            return response
            
        except Exception as e:
            logger.error(f"Error processing message with {model_name}: {str(e)}")
            return "I'm sorry, I encountered an error while processing your request. Please try again or contact support if the issue persists." 