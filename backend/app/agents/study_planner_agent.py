from typing import Dict, List, Optional
from datetime import datetime, timedelta
from loguru import logger
import json

from app.agents.base_agent import BaseAgent

class StudyPlannerAgent(BaseAgent):
    """
    Agent for creating personalized study or work plans based on user goals and constraints.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "StudyPlannerAgent"
        # Store user study preferences (in production, use a database)
        self.user_preferences: Dict[str, Dict] = {}
    
    async def create_study_plan(self, message: str, model_name: str = "gemini") -> str:
        """
        Create a personalized study plan based on user input.
        
        Args:
            message: The user message containing study plan request
            model_name: The LLM to use for plan creation
            
        Returns:
            A formatted study plan
        """
        logger.info(f"Creating study plan with {model_name}")
        
        try:
            # Get LLM based on model name
            llm = self.get_llm(model_name)
            
            # Extract study plan parameters
            params_prompt = f"""
            Extract the following information from the user's request for a study plan:
            1. Subject/Topic: What they want to study
            2. Duration: How long they want to study for (days/weeks)
            3. Daily Time Available: How many hours per day
            4. Goals: What they hope to achieve
            5. Prior Knowledge: How much they already know (beginner/intermediate/advanced)
            
            Format your response as JSON:
            {{
                "subject": "extracted subject",
                "duration": "extracted duration (in days/weeks)",
                "daily_time": "extracted hours",
                "goals": "extracted goals",
                "prior_knowledge": "beginner/intermediate/advanced"
            }}
            
            If any information is missing, make a reasonable assumption.
            
            Message: {message}
            JSON:
            """
            
            params_result = llm.predict(params_prompt)
            
            # Parse the extracted parameters
            # In production code, use proper JSON parsing
            try:
                params = json.loads(params_result.strip())
            except:
                # Fallback extraction if JSON parsing fails
                lines = params_result.strip().split('\n')
                params = {
                    "subject": next((line.split('subject": "')[1].split('"')[0] for line in lines if '"subject":' in line), "General topic"),
                    "duration": next((line.split('duration": "')[1].split('"')[0] for line in lines if '"duration":' in line), "1 week"),
                    "daily_time": next((line.split('daily_time": "')[1].split('"')[0] for line in lines if '"daily_time":' in line), "1 hour"),
                    "goals": next((line.split('goals": "')[1].split('"')[0] for line in lines if '"goals":' in line), "Learn the basics"),
                    "prior_knowledge": next((line.split('prior_knowledge": "')[1].split('"')[0] for line in lines if '"prior_knowledge":' in line), "beginner")
                }
            
            # Store user preferences for future reference
            user_id = "default"  # In production, this would be the actual user ID
            self.user_preferences[user_id] = params
            
            # Generate the study plan
            plan_prompt = f"""
            Create a detailed study plan for {params["subject"]} with the following parameters:
            - Overall duration: {params["duration"]}
            - Daily study time: {params["daily_time"]}
            - Goals: {params["goals"]}
            - Prior knowledge level: {params["prior_knowledge"]}
            
            The plan should include:
            1. An overview of what will be learned
            2. A day-by-day breakdown of topics
            3. Recommended resources (books, websites, courses)
            4. Short daily goals and achievements
            5. Suggestions for practice exercises or projects
            
            Format the plan in a clear, structured way with headings and bullet points.
            """
            
            study_plan = llm.predict(plan_prompt)
            
            # Format the response
            return f"📚 Study Plan for {params['subject']} ({params['duration']})\n\n{study_plan}"
            
        except Exception as e:
            logger.error(f"Error in StudyPlannerAgent: {str(e)}")
            return f"I'm sorry, but I encountered an error while creating your study plan: {str(e)}"
    
    async def update_study_plan(self, user_id: str, progress_update: str) -> str:
        """
        Update an existing study plan based on user progress.
        This would be implemented in a real application.
        """
        # Check if user has existing preferences
        if user_id not in self.user_preferences:
            return "I don't have any existing study plans for you. Please create a new one."
        
        # In a real implementation, this would update the plan based on progress
        return "Study plan updated based on your progress!"
    
    async def adjust_study_plan(self, plan_id: str, updates: Dict) -> Dict:
        """
        Adjust an existing study plan based on user feedback or progress.
        
        Args:
            plan_id: The ID of the plan to update
            updates: Dict containing the updates to apply
            
        Returns:
            Dict containing the updated plan
        """
        logger.info(f"Adjusting study plan {plan_id}")
        
        # In a real implementation, this would fetch and update the plan from a database
        # For now, we'll simulate the process
        
        return {
            "success": True,
            "message": f"Study plan {plan_id} has been updated",
            "updates_applied": list(updates.keys()),
            "error": None
        }
    
    async def generate_daily_tasks(self, plan_id: str, date: datetime) -> Dict:
        """
        Generate daily study tasks based on the overall plan.
        
        Args:
            plan_id: The ID of the study plan
            date: The date to generate tasks for
            
        Returns:
            Dict containing the tasks for the day
        """
        logger.info(f"Generating tasks for plan {plan_id} on {date.strftime('%Y-%m-%d')}")
        
        # In a real implementation, this would use the study plan to generate appropriate tasks
        # For now, we'll simulate the process
        
        daily_tasks = [
            {"time": "Morning", "duration": "30 minutes", "task": "Review previous material"},
            {"time": "Afternoon", "duration": "1 hour", "task": "Study new concepts"},
            {"time": "Evening", "duration": "30 minutes", "task": "Practice exercises"}
        ]
        
        return {
            "success": True,
            "plan_id": plan_id,
            "date": date.strftime("%Y-%m-%d"),
            "tasks": daily_tasks,
            "total_duration_hours": 2,
            "error": None
        }
    
    async def track_progress(self, plan_id: str, completed_tasks: List[str], 
                           difficulty_feedback: Dict) -> Dict:
        """
        Track user progress through the study plan and adjust if needed.
        
        Args:
            plan_id: The ID of the study plan
            completed_tasks: List of completed task IDs
            difficulty_feedback: User feedback on difficulty of tasks
            
        Returns:
            Dict containing progress stats and recommendations
        """
        logger.info(f"Tracking progress for plan {plan_id}")
        
        # In a real implementation, this would analyze progress and make recommendations
        # For now, we'll simulate the process
        
        # Simulate calculating progress
        total_tasks = 10  # Would come from the actual plan
        progress_percent = len(completed_tasks) / total_tasks * 100
        
        # Generate recommendations based on difficulty feedback
        recommendations = []
        for task_id, difficulty in difficulty_feedback.items():
            if difficulty == "too_easy":
                recommendations.append(f"Consider more advanced material for {task_id}")
            elif difficulty == "too_hard":
                recommendations.append(f"Consider reviewing prerequisites for {task_id}")
        
        return {
            "success": True,
            "plan_id": plan_id,
            "progress_percent": progress_percent,
            "completed_tasks": len(completed_tasks),
            "total_tasks": total_tasks,
            "recommendations": recommendations,
            "error": None
        } 