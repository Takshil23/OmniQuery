from typing import Dict, List, Optional
from datetime import datetime, timedelta
import uuid
from loguru import logger

from app.agents.base_agent import BaseAgent

class ReminderAgent(BaseAgent):
    """
    Agent for storing and reminding users about tasks and goals.
    Uses vector memory to store and retrieve reminders.
    """
    
    def __init__(self):
        super().__init__()
        self.name = "ReminderAgent"
        # In-memory storage for reminders (in production, use a database)
        self.reminders: Dict[str, List[Dict]] = {}
    
    async def manage_reminder(self, message: str, model_name: str = "gemini") -> str:
        """
        Process a reminder-related message.
        Can create new reminders or retrieve existing ones.
        
        Args:
            message: The user message containing reminder information
            model_name: The LLM to use for processing
            
        Returns:
            A response confirming the action taken
        """
        logger.info(f"Processing reminder with {model_name}")
        
        try:
            # Get LLM based on model name
            llm = self.get_llm(model_name)
            
            # Determine the intent (create or retrieve)
            intent_prompt = f"""
            Analyze this message and determine if the user wants to:
            1. CREATE a new reminder
            2. RETRIEVE existing reminders
            3. DELETE a reminder
            
            Return only CREATE, RETRIEVE, or DELETE.
            
            Message: {message}
            Intent:
            """
            
            intent = llm.predict(intent_prompt).strip().upper()
            
            if "CREATE" in intent:
                return await self._create_reminder(message, llm)
            elif "DELETE" in intent:
                return await self._delete_reminder(message, llm)
            elif "RETRIEVE" in intent:
                return await self._retrieve_reminders(message, llm)
            else:
                return "I'm not sure what you'd like to do with reminders. You can ask me to remind you about something, or ask about your existing reminders."
        
        except Exception as e:
            logger.error(f"Error in ReminderAgent: {str(e)}")
            return f"I'm sorry, but I encountered an error while processing your reminder: {str(e)}"
    
    async def _create_reminder(self, message: str, llm) -> str:
        """Extract reminder details and store a new reminder"""
        
        extraction_prompt = f"""
        Extract the following details from this reminder request:
        1. Task: What the user wants to be reminded about
        2. Due date/time: When the reminder should trigger (extract as specific datetime if possible)
        3. Priority: High, medium, or low (default to medium if not specified)
        
        Format your response as JSON:
        {{
            "task": "extracted task",
            "due_date": "YYYY-MM-DD HH:MM or description",
            "priority": "high/medium/low"
        }}
        
        Message: {message}
        JSON:
        """
        
        extraction_result = llm.predict(extraction_prompt)
        
        # In production code, you would properly parse the JSON
        # For simplicity, we'll extract key details manually
        lines = extraction_result.strip().split('\n')
        task = next((line.split('task": "')[1].split('"')[0] for line in lines if '"task":' in line), "Untitled task")
        due_date = next((line.split('due_date": "')[1].split('"')[0] for line in lines if '"due_date":' in line), "Not specified")
        priority = next((line.split('priority": "')[1].split('"')[0] for line in lines if '"priority":' in line), "medium")
        
        # Generate a unique ID for the reminder
        reminder_id = str(uuid.uuid4())
        
        # Store the reminder (in production, this would go to a database)
        user_id = "default"  # In production, this would be the actual user ID
        if user_id not in self.reminders:
            self.reminders[user_id] = []
        
        self.reminders[user_id].append({
            "id": reminder_id,
            "task": task,
            "due_date": due_date,
            "priority": priority,
            "created_at": datetime.now().isoformat(),
            "completed": False
        })
        
        return f"✅ I've set a reminder for you: \"{task}\" due {due_date} (Priority: {priority})"
    
    async def _retrieve_reminders(self, message: str, llm) -> str:
        """Retrieve and format existing reminders"""
        
        user_id = "default"  # In production, this would be the actual user ID
        
        if user_id not in self.reminders or not self.reminders[user_id]:
            return "You don't have any reminders set up yet. Would you like to create one?"
        
        # Format reminders
        reminder_list = ""
        for i, reminder in enumerate(self.reminders[user_id], 1):
            status = "✅ Done" if reminder.get("completed") else "⏳ Pending"
            reminder_list += f"{i}. {reminder['task']} - Due: {reminder['due_date']} - Priority: {reminder['priority']} - Status: {status}\n"
        
        return f"Here are your reminders:\n\n{reminder_list}"
    
    async def _delete_reminder(self, message: str, llm) -> str:
        """Delete a reminder based on description or ID"""
        
        # Extract which reminder to delete
        extraction_prompt = f"""
        The user wants to delete a reminder. Extract which reminder they're referring to.
        It could be by index number, description, or some other identifier.
        
        Message: {message}
        
        Extracted identifier:
        """
        
        identifier = llm.predict(extraction_prompt).strip()
        
        user_id = "default"  # In production, this would be the actual user ID
        
        if user_id not in self.reminders or not self.reminders[user_id]:
            return "You don't have any reminders to delete."
        
        # Try to find the reminder by description match
        deleted = False
        for i, reminder in enumerate(self.reminders[user_id]):
            if identifier.lower() in reminder["task"].lower() or identifier == str(i+1):
                deleted_task = reminder["task"]
                self.reminders[user_id].remove(reminder)
                deleted = True
                break
        
        if deleted:
            return f"✅ Deleted reminder: \"{deleted_task}\""
        else:
            reminder_options = "\n".join([f"{i+1}. {r['task']}" for i, r in enumerate(self.reminders[user_id])])
            return f"I couldn't find a reminder matching '{identifier}'. Here are your current reminders:\n{reminder_options}\nPlease specify which one to delete."
    
    async def create_reminder(self, user_id: str, text: str, remind_at: datetime, 
                             repeat: Optional[str] = None) -> Dict:
        """
        Create a new reminder for a user.
        
        Args:
            user_id: ID of the user creating the reminder
            text: Content of the reminder
            remind_at: When to send the reminder
            repeat: Optional repeat schedule (daily, weekly, monthly)
            
        Returns:
            Dict containing the created reminder details
        """
        logger.info(f"Creating reminder for user {user_id}: {text}")
        
        # Generate a simple reminder ID
        reminder_id = f"rem_{len(self.reminders) + 1}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        # Create the reminder object
        reminder = {
            "id": reminder_id,
            "user_id": user_id,
            "text": text,
            "created_at": datetime.now(),
            "remind_at": remind_at,
            "repeat": repeat,
            "is_completed": False
        }
        
        # Store the reminder
        if user_id not in self.reminders:
            self.reminders[user_id] = []
        self.reminders[user_id].append(reminder)
        
        return {
            "success": True,
            "reminder_id": reminder_id,
            "reminder": reminder,
            "error": None
        }
    
    async def get_reminders(self, user_id: str, include_completed: bool = False) -> Dict:
        """
        Get all reminders for a user.
        
        Args:
            user_id: ID of the user
            include_completed: Whether to include completed reminders
            
        Returns:
            Dict containing the list of reminders
        """
        logger.info(f"Getting reminders for user {user_id}")
        
        user_reminders = self.reminders.get(user_id, [])
        
        if not include_completed:
            user_reminders = [r for r in user_reminders if not r["is_completed"]]
        
        return {
            "success": True,
            "reminders": user_reminders,
            "count": len(user_reminders),
            "error": None
        }
    
    async def update_reminder(self, user_id: str, reminder_id: str, 
                             updates: Dict) -> Dict:
        """
        Update an existing reminder.
        
        Args:
            user_id: ID of the user
            reminder_id: ID of the reminder to update
            updates: Dict containing fields to update
            
        Returns:
            Dict containing the updated reminder
        """
        logger.info(f"Updating reminder {reminder_id} for user {user_id}")
        
        user_reminders = self.reminders.get(user_id, [])
        reminder_index = next((i for i, r in enumerate(user_reminders) 
                              if r["id"] == reminder_id), None)
        
        if reminder_index is None:
            return {
                "success": False,
                "error": f"Reminder with ID {reminder_id} not found"
            }
        
        # Update the reminder
        for key, value in updates.items():
            if key in user_reminders[reminder_index]:
                user_reminders[reminder_index][key] = value
        
        return {
            "success": True,
            "reminder": user_reminders[reminder_index],
            "error": None
        }
    
    async def delete_reminder(self, user_id: str, reminder_id: str) -> Dict:
        """
        Delete a reminder.
        
        Args:
            user_id: ID of the user
            reminder_id: ID of the reminder to delete
            
        Returns:
            Dict containing the result of the operation
        """
        logger.info(f"Deleting reminder {reminder_id} for user {user_id}")
        
        user_reminders = self.reminders.get(user_id, [])
        reminder_index = next((i for i, r in enumerate(user_reminders) 
                              if r["id"] == reminder_id), None)
        
        if reminder_index is None:
            return {
                "success": False,
                "error": f"Reminder with ID {reminder_id} not found"
            }
        
        # Remove the reminder
        deleted_reminder = user_reminders.pop(reminder_index)
        
        return {
            "success": True,
            "deleted_reminder": deleted_reminder,
            "error": None
        }
    
    async def check_due_reminders(self) -> Dict:
        """
        Check for reminders that are due to be sent.
        This would typically be called by a scheduler.
        
        Returns:
            Dict containing due reminders grouped by user
        """
        logger.info("Checking for due reminders")
        
        now = datetime.now()
        due_reminders = {}
        
        for user_id, reminders in self.reminders.items():
            user_due = []
            for reminder in reminders:
                if not reminder["is_completed"] and reminder["remind_at"] <= now:
                    user_due.append(reminder)
                    
                    # Handle repeating reminders
                    if reminder["repeat"]:
                        if reminder["repeat"] == "daily":
                            reminder["remind_at"] = reminder["remind_at"] + timedelta(days=1)
                        elif reminder["repeat"] == "weekly":
                            reminder["remind_at"] = reminder["remind_at"] + timedelta(days=7)
                        elif reminder["repeat"] == "monthly":
                            # Simple approximation of a month
                            reminder["remind_at"] = reminder["remind_at"] + timedelta(days=30)
            
            if user_due:
                due_reminders[user_id] = user_due
        
        return {
            "success": True,
            "due_reminders": due_reminders,
            "count": sum(len(reminders) for reminders in due_reminders.values()),
            "error": None
        } 