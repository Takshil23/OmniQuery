from typing import Dict, Any, Optional
import re
from loguru import logger

from app.agents.base_agent import BaseAgent

class MathAgent(BaseAgent):
    """
    An agent specialized in handling mathematical questions and computations.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "MathAgent"
    
    async def process_message(self, message: str, model_name: str = "gemini") -> str:
        """
        Process a math-related query and generate a response.
        
        Args:
            message: The user's math query
            model_name: The LLM to use for processing
            
        Returns:
            The agent's response containing the math solution
        """
        self._log_action("Processing math query", {"query": message[:50] + "..." if len(message) > 50 else message})
        
        # Get the appropriate LLM
        llm = self.get_llm(model_name)
        
        # For simple calculations, we can try to solve them directly
        simple_calc = self._try_simple_calculation(message)
        if simple_calc:
            return simple_calc
        
        # For more complex problems, use the LLM with specific math instructions
        try:
            # Format prompt for solving math problems
            prompt = f"""You are a mathematical problem-solving AI assistant.
            
            Solve the following math problem step by step, showing your work and explaining the reasoning.
            If there are calculations, perform them accurately.
            End with a clear final answer.
            
            Problem: {message}
            
            Solution:"""
            
            # Get response from LLM
            response = llm.predict(prompt)
            
            # Clean up the response if needed
            if response.startswith("Solution:"):
                response = response.replace("Solution:", "").strip()
                
            return response
            
        except Exception as e:
            logger.error(f"Error processing math query with {model_name}: {str(e)}")
            return "I'm sorry, I encountered an error while solving this math problem. Please try rephrasing or simplifying your question."
    
    def _try_simple_calculation(self, query: str) -> Optional[str]:
        """
        Attempt to solve simple arithmetic calculations directly.
        
        Args:
            query: The user's math query
            
        Returns:
            A string containing the result if successful, None otherwise
        """
        # Clean the query to extract arithmetic expressions
        # Remove words and keep only math expressions
        cleaned_query = re.sub(r'[a-zA-Z]', '', query)
        cleaned_query = re.sub(r'what is|calculate|compute|find|solve', '', cleaned_query, flags=re.IGNORECASE)
        cleaned_query = cleaned_query.strip()
        
        # Check if we have a simple arithmetic expression
        if re.match(r'^[\d\s\+\-\*\/\(\)\.\%\^\d]+$', cleaned_query):
            try:
                # Convert ^ to ** for Python exponentiation
                cleaned_query = cleaned_query.replace('^', '**')
                
                # Evaluate the expression safely
                result = eval(cleaned_query, {"__builtins__": {}}, {})
                return f"The result of {cleaned_query.replace('**', '^')} is {result}"
            except:
                # If evaluation fails, return None to fall back to the LLM
                return None
        
        return None 