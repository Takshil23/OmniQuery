from typing import Dict, Any, Optional, List
import os
import tempfile
import json
from loguru import logger
import traceback
import asyncio
import uuid
import base64
from pathlib import Path

# For text-to-speech
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    logger.warning("pyttsx3 not available, TTS will use LLM description instead")

# For speech recognition
try:
    import speech_recognition as sr
    SPEECH_RECOGNITION_AVAILABLE = True
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    logger.warning("SpeechRecognition not available, will use LLM fallback")

class AccessibilityManager:
    """
    Manager for accessibility features using local tools when possible,
    with LLM fallback for enhanced descriptions.
    """
    
    def __init__(self, llm_fallback=None):
        """
        Initialize the accessibility manager
        
        Args:
            llm_fallback: LLM to use for enhanced descriptions and fallback
        """
        self.llm_fallback = llm_fallback
        
        # Initialize TTS engine if available
        self.tts_engine = None
        if TTS_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                # Configure voices and properties
                voices = self.tts_engine.getProperty('voices')
                if voices:
                    # Default to first voice
                    self.tts_engine.setProperty('voice', voices[0].id)
                # Set default properties
                self.tts_engine.setProperty('rate', 170)  # Speed
                self.tts_engine.setProperty('volume', 1.0)  # Volume
                logger.info("Text-to-speech engine initialized successfully")
            except Exception as e:
                logger.error(f"Error initializing TTS engine: {str(e)}")
                self.tts_engine = None
        
        # Initialize speech recognition if available
        self.speech_recognizer = None
        if SPEECH_RECOGNITION_AVAILABLE:
            try:
                self.speech_recognizer = sr.Recognizer()
                logger.info("Speech recognition engine initialized successfully")
            except Exception as e:
                logger.error(f"Error initializing speech recognition: {str(e)}")
                self.speech_recognizer = None
    
    async def text_to_speech(self, text: str, voice_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Convert text to speech using local TTS or fallback to description
        
        Args:
            text: Text to convert to speech
            voice_config: Configuration for voice (rate, voice, volume)
            
        Returns:
            Dict with success status and audio file path or error
        """
        try:
            # Check if TTS is available
            if self.tts_engine:
                # Configure voice if provided
                if voice_config:
                    if 'rate' in voice_config:
                        self.tts_engine.setProperty('rate', voice_config['rate'])
                    if 'volume' in voice_config:
                        self.tts_engine.setProperty('volume', voice_config['volume'])
                    if 'voice' in voice_config and voice_config['voice'] < len(self.tts_engine.getProperty('voices')):
                        voices = self.tts_engine.getProperty('voices')
                        self.tts_engine.setProperty('voice', voices[voice_config['voice']].id)
                
                # Create a temporary file for the audio
                audio_file_path = os.path.join(tempfile.gettempdir(), f"tts_{uuid.uuid4()}.mp3")
                
                # Generate speech
                self.tts_engine.save_to_file(text, audio_file_path)
                self.tts_engine.runAndWait()
                
                # Convert to base64 for web playback
                with open(audio_file_path, "rb") as audio_file:
                    audio_base64 = base64.b64encode(audio_file.read()).decode('utf-8')
                
                # Return results
                return {
                    "success": True,
                    "method": "local_tts",
                    "audio_path": audio_file_path,
                    "audio_base64": audio_base64,
                    "text": text
                }
            elif self.llm_fallback:
                # Use LLM to provide a description for TTS
                logger.info("Using LLM to enhance text for accessibility")
                prompt = f"""
                The following text needs to be optimized for text-to-speech for blind users.
                Add descriptive elements where helpful and format it for clear audio presentation.
                
                Original text: {text}
                
                Enhanced version for TTS:
                """
                
                enhanced_text = self.llm_fallback(prompt)
                
                return {
                    "success": True,
                    "method": "llm_description",
                    "enhanced_text": enhanced_text,
                    "original_text": text,
                    "note": "No local TTS available - content has been enhanced for screen reading"
                }
            else:
                return {
                    "success": False,
                    "error": "Text-to-speech not available and no LLM fallback provided",
                    "text": text
                }
        except Exception as e:
            logger.error(f"Error in text-to-speech: {str(e)}")
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": str(e),
                "text": text
            }
    
    async def speech_to_text(self, audio_file_path: str) -> Dict[str, Any]:
        """
        Convert speech to text using local whisper or speech recognition
        
        Args:
            audio_file_path: Path to the audio file
            
        Returns:
            Dict with success status and transcribed text or error
        """
        try:
            # Check if speech recognition is available
            if self.speech_recognizer:
                with sr.AudioFile(audio_file_path) as source:
                    # Adjust for ambient noise
                    self.speech_recognizer.adjust_for_ambient_noise(source)
                    # Record audio
                    audio = self.speech_recognizer.record(source)
                    # Recognize speech using Google Speech Recognition
                    text = self.speech_recognizer.recognize_google(audio)
                    
                    return {
                        "success": True,
                        "method": "local_speech_recognition",
                        "text": text,
                        "confidence": 0.9  # Google doesn't provide confidence, so estimate
                    }
            elif self.llm_fallback:
                # In a real implementation, we would upload the audio to OpenAI Whisper API
                # For now, we'll simulate this with a message
                logger.info("Local speech recognition not available, would use OpenAI Whisper API in production")
                
                return {
                    "success": True,
                    "method": "whisper_api_simulation",
                    "text": f"This would use Whisper API to transcribe {audio_file_path}",
                    "note": "Speech recognition simulation - would use API in production"
                }
            else:
                return {
                    "success": False,
                    "error": "Speech recognition not available and no LLM fallback provided"
                }
        except Exception as e:
            logger.error(f"Error in speech-to-text: {str(e)}")
            logger.error(traceback.format_exc())
            return {
                "success": False,
                "error": str(e)
            }
    
    async def optimize_content_for_blind_users(self, content: str, content_type: str) -> Dict[str, Any]:
        """
        Optimize content for blind users
        
        Args:
            content: The content to optimize
            content_type: Type of content (text, image_description, webpage, etc.)
            
        Returns:
            Dict with success status and optimized content
        """
        try:
            if self.llm_fallback:
                # Use LLM to provide enhanced descriptions for blind users
                prompt = f"""
                The following {content_type} content needs to be optimized for blind users.
                Add detailed descriptions, ensure proper formatting for screen readers,
                and provide context that might be missed without visual cues.
                
                Original content: {content}
                
                Optimized content for blind users:
                """
                
                optimized_content = self.llm_fallback(prompt)
                
                # Generate audio version if TTS is available
                audio_result = None
                if self.tts_engine:
                    audio_result = await self.text_to_speech(optimized_content)
                
                return {
                    "success": True,
                    "original_content": content,
                    "optimized_content": optimized_content,
                    "content_type": content_type,
                    "audio_result": audio_result
                }
            else:
                return {
                    "success": False,
                    "error": "LLM not available for content optimization",
                    "content": content
                }
        except Exception as e:
            logger.error(f"Error optimizing content for blind users: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "content": content
            }
    
    async def optimize_content_for_deaf_users(self, content: str, content_type: str) -> Dict[str, Any]:
        """
        Optimize content for deaf users
        
        Args:
            content: The content to optimize
            content_type: Type of content (text, video_description, audio_transcript, etc.)
            
        Returns:
            Dict with success status and optimized content
        """
        try:
            if self.llm_fallback:
                # Use LLM to provide enhanced visual descriptions for deaf users
                prompt = f"""
                The following {content_type} content needs to be optimized for deaf users.
                Enhance visual descriptions, ensure no critical information relies on audio,
                and format text for clarity without audio context.
                
                Original content: {content}
                
                Optimized content for deaf users:
                """
                
                optimized_content = self.llm_fallback(prompt)
                
                return {
                    "success": True,
                    "original_content": content,
                    "optimized_content": optimized_content,
                    "content_type": content_type,
                    "visual_cues": True
                }
            else:
                return {
                    "success": False,
                    "error": "LLM not available for content optimization",
                    "content": content
                }
        except Exception as e:
            logger.error(f"Error optimizing content for deaf users: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "content": content
            }


class BlindUserSupportAgent:
    """
    Agent that provides optimized content for blind users.
    Uses the AccessibilityManager for text-to-speech and content optimization.
    """
    
    def __init__(self, llm=None):
        """Initialize the agent with an optional LLM"""
        self.accessibility_manager = AccessibilityManager(llm_fallback=llm)
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process a query for a blind user
        
        Args:
            query: The user's query
            
        Returns:
            Dict with the optimized response
        """
        try:
            # Optimize the response for blind users
            result = await self.accessibility_manager.optimize_content_for_blind_users(query, "query")
            
            # Generate speech if not already done
            if result.get("success", False) and not result.get("audio_result"):
                audio_result = await self.accessibility_manager.text_to_speech(result.get("optimized_content", query))
                result["audio_result"] = audio_result
        
        return result
        except Exception as e:
            logger.error(f"Error processing query for blind user: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "query": query
            }
    
    async def describe_image(self, image_path: str, image_context: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate a descriptive caption for an image for blind users
        
        Args:
            image_path: Path to the image
            image_context: Optional context about the image
            
        Returns:
            Dict with the image description
        """
        # In a real implementation, this would use image recognition models or API
        # For now, we'll use a placeholder description based on the image name
        image_name = os.path.basename(image_path)
        
        # Create a simple description based on file name
        basic_description = f"An image named {image_name}"
        if image_context:
            basic_description += f" in the context of {image_context}"
        
        # Optimize the description for blind users
        result = await self.accessibility_manager.optimize_content_for_blind_users(
            basic_description, "image_description")
        
        return result
    

class DeafUserSupportAgent:
    """
    Agent that provides optimized content for deaf users.
    Uses the AccessibilityManager for content optimization with visual emphasis.
    """
    
    def __init__(self, llm=None):
        """Initialize the agent with an optional LLM"""
        self.accessibility_manager = AccessibilityManager(llm_fallback=llm)
    
    async def process_query(self, query: str) -> Dict[str, Any]:
        """
        Process a query for a deaf user
        
        Args:
            query: The user's query
            
        Returns:
            Dict with the optimized response
        """
        try:
            # Optimize the response for deaf users
            result = await self.accessibility_manager.optimize_content_for_deaf_users(query, "query")
            return result
        except Exception as e:
            logger.error(f"Error processing query for deaf user: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "query": query
            }
    
    async def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Transcribe audio content for deaf users
        
        Args:
            audio_path: Path to the audio file
            
        Returns:
            Dict with the transcription
        """
        try:
            # Transcribe the audio
            transcription_result = await self.accessibility_manager.speech_to_text(audio_path)
            
            if not transcription_result.get("success", False):
                return transcription_result
            
            # Optimize the transcription for deaf users
            transcription_text = transcription_result.get("text", f"Audio from {audio_path}")
            
            result = await self.accessibility_manager.optimize_content_for_deaf_users(
                transcription_text, "audio_transcript")
            
            # Include the original transcription result
            result["transcription_result"] = transcription_result
        
        return result 
        except Exception as e:
            logger.error(f"Error transcribing audio for deaf user: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "audio_path": audio_path
            } 