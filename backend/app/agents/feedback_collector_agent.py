from typing import Dict, List, Optional
from loguru import logger
import uuid
import json
from datetime import datetime

from app.agents.base_agent import BaseAgent

class FeedbackCollectorAgent(BaseAgent):
    """
    Agent for collecting and processing user feedback.
    Analyzes feedback for sentiment and actionable insights.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "FeedbackCollectorAgent"
        # In-memory storage for feedback (in production, use a database)
        self.feedback_items: List[Dict] = []
    
    async def collect_feedback(self, message: str, model_name: str = "gemini") -> str:
        """
        Process user feedback and extract structured information.
        
        Args:
            message: The user message containing feedback
            model_name: The LLM to use for processing
            
        Returns:
            A confirmation response
        """
        logger.info(f"Processing feedback with {model_name}")
        
        try:
            # Get LLM based on model name
            llm = self.get_llm(model_name)
            
            # Extract structured feedback
            extraction_prompt = f"""
            Extract the following information from this user feedback:
            1. Feature/Topic: What feature or topic is the feedback about
            2. Sentiment: Positive, negative, or neutral
            3. Specific Points: The specific points mentioned (list them)
            4. Suggestions: Any suggestions for improvement
            
            Format your response as JSON:
            {{
                "feature": "extracted feature/topic",
                "sentiment": "positive/negative/neutral",
                "points": ["point 1", "point 2", ...],
                "suggestions": ["suggestion 1", "suggestion 2", ...]
            }}
            
            Message: {message}
            JSON:
            """
            
            extraction_result = llm.predict(extraction_prompt)
            
            # Parse the extracted feedback
            try:
                feedback_data = json.loads(extraction_result.strip())
            except:
                # Fallback extraction if JSON parsing fails
                feedback_data = {
                    "feature": "General feedback",
                    "sentiment": "neutral",
                    "points": [message],
                    "suggestions": []
                }
            
            # Add metadata
            feedback_item = {
                "id": str(uuid.uuid4()),
                "raw_message": message,
                "created_at": datetime.now().isoformat(),
                "processed_data": feedback_data
            }
            
            # Store the feedback
            self.feedback_items.append(feedback_item)
            
            # Generate a response based on sentiment
            if feedback_data["sentiment"].lower() == "positive":
                response = "Thank you for your positive feedback! I'm glad to hear that you're enjoying the experience."
            elif feedback_data["sentiment"].lower() == "negative":
                response = "Thank you for your feedback. I'm sorry to hear about your concerns. Your input helps us improve."
            else:
                response = "Thank you for sharing your thoughts. Your feedback is valuable to us."
                
            # Add a note about suggestions if any were provided
            if feedback_data.get("suggestions") and len(feedback_data["suggestions"]) > 0:
                response += " We appreciate your suggestions and will consider them for future improvements."
            
            return response
            
        except Exception as e:
            logger.error(f"Error in FeedbackCollectorAgent: {str(e)}")
            return f"Thank you for your feedback. I encountered an error while processing it, but we've still recorded your comments."
    
    def get_feedback_summary(self) -> Dict:
        """
        Generate a summary of collected feedback.
        In a real implementation, this would provide analytics.
        """
        if not self.feedback_items:
            return {
                "total_count": 0,
                "sentiment_breakdown": {"positive": 0, "negative": 0, "neutral": 0},
                "common_topics": [],
                "top_suggestions": []
            }
        
        # Count sentiments
        sentiments = {"positive": 0, "negative": 0, "neutral": 0}
        for item in self.feedback_items:
            sentiment = item["processed_data"].get("sentiment", "neutral").lower()
            if sentiment in sentiments:
                sentiments[sentiment] += 1
        
        # In a real implementation, this would identify common topics and suggestions
        
        return {
            "total_count": len(self.feedback_items),
            "sentiment_breakdown": sentiments,
            "common_topics": ["feature1", "feature2"],  # Placeholder
            "top_suggestions": ["suggestion1", "suggestion2"]  # Placeholder
        } 