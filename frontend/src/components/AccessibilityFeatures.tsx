"use client";

import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Volume2, Mic, MicOff, Volume, VolumeX } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

interface AccessibilityFeaturesProps {
  onTextToSpeech: (text: string) => void;
  onVoiceInput: (text: string) => void;
  isListening?: boolean;
  isSpeaking?: boolean;
}

export function AccessibilityFeatures({
  onTextToSpeech,
  onVoiceInput,
  isListening = false,
  isSpeaking = false
}: AccessibilityFeaturesProps) {
  // Speech recognition
  const [listening, setListening] = useState(isListening);
  const [transcript, setTranscript] = useState('');
  const [isRecognitionSupported, setIsRecognitionSupported] = useState(false);
  
  // Speech synthesis
  const [speaking, setSpeaking] = useState(isSpeaking);
  const [isSynthesisSupported, setIsSynthesisSupported] = useState(false);
  
  // References
  const recognitionRef = useRef<any>(null);
  const synthesisRef = useRef<SpeechSynthesis | null>(null);
  
  // Initialize speech recognition
  useEffect(() => {
    // Check for browser support
    if (typeof window !== 'undefined') {
      // Speech Recognition
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      
      if (SpeechRecognition) {
        setIsRecognitionSupported(true);
        
        const recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';
        
        recognition.onresult = (event: any) => {
          let interimTranscript = '';
          let finalTranscript = '';
          
          for (let i = event.resultIndex; i < event.results.length; i++) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
              finalTranscript += transcript;
            } else {
              interimTranscript += transcript;
            }
          }
          
          if (finalTranscript) {
            setTranscript(finalTranscript);
            onVoiceInput(finalTranscript);
          }
        };
        
        recognition.onerror = (event: any) => {
          console.error('Speech recognition error', event.error);
          setListening(false);
        };
        
        recognition.onend = () => {
          // Only restart if we're still supposed to be listening
          if (listening) {
            recognition.start();
          }
        };
        
        recognitionRef.current = recognition;
      }
      
      // Speech Synthesis
      if (typeof window.speechSynthesis !== 'undefined') {
        setIsSynthesisSupported(true);
        synthesisRef.current = window.speechSynthesis;
      }
    }
    
    return () => {
      // Cleanup
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
      
      if (synthesisRef.current) {
        synthesisRef.current.cancel();
      }
    };
  }, [onVoiceInput]);
  
  // Toggle speech recognition
  const toggleListening = useCallback(() => {
    if (!isRecognitionSupported || !recognitionRef.current) return;
    
    if (!listening) {
      recognitionRef.current.start();
      setListening(true);
    } else {
      recognitionRef.current.stop();
      setListening(false);
    }
  }, [listening, isRecognitionSupported]);
  
  // Text-to-speech function
  const speakText = useCallback((text: string) => {
    if (!isSynthesisSupported || !synthesisRef.current) return;
    
    // Cancel any ongoing speech
    synthesisRef.current.cancel();
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;
    
    // Use a better voice if available
    const voices = synthesisRef.current.getVoices();
    const preferredVoice = voices.find(voice => 
      voice.name.includes('Google') || 
      voice.name.includes('Premium') ||
      voice.name.includes('Neural')
    );
    
    if (preferredVoice) {
      utterance.voice = preferredVoice;
    }
    
    utterance.onstart = () => setSpeaking(true);
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    
    synthesisRef.current.speak(utterance);
    onTextToSpeech(text);
  }, [isSynthesisSupported, onTextToSpeech]);
  
  // Stop speaking
  const stopSpeaking = useCallback(() => {
    if (synthesisRef.current) {
      synthesisRef.current.cancel();
      setSpeaking(false);
    }
  }, []);
  
  // Sync with parent component state
  useEffect(() => {
    setListening(isListening);
  }, [isListening]);
  
  useEffect(() => {
    setSpeaking(isSpeaking);
  }, [isSpeaking]);
  
  return (
    <div className="flex items-center gap-2">
      {/* Voice Input Button */}
      {isRecognitionSupported && (
        <motion.button
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
          onClick={toggleListening}
          className={`p-2 rounded-full ${
            listening 
              ? 'bg-neon-blue text-black' 
              : 'bg-gray-800 text-gray-400 hover:text-neon-blue'
          }`}
          aria-label={listening ? 'Stop voice input' : 'Start voice input'}
          title={listening ? 'Stop voice input' : 'Start voice input'}
        >
          {listening ? (
            <div className="relative">
              <Mic size={20} />
              <span className="absolute top-0 right-0 w-2 h-2 bg-red-500 rounded-full animate-pulse" />
            </div>
          ) : (
            <MicOff size={20} />
          )}
        </motion.button>
      )}
      
      {/* Text-to-Speech Button */}
      {isSynthesisSupported && (
        <motion.button
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
          onClick={stopSpeaking}
          className={`p-2 rounded-full ${
            speaking 
              ? 'bg-neon-blue text-black' 
              : 'bg-gray-800 text-gray-400 hover:text-neon-blue'
          }`}
          aria-label={speaking ? 'Stop reading' : 'Text-to-speech enabled'}
          title={speaking ? 'Stop reading' : 'Text-to-speech enabled'}
        >
          {speaking ? (
            <div className="relative">
              <Volume2 size={20} />
              <AnimatePresence>
                {speaking && (
                  <motion.span
                    className="absolute inset-0 rounded-full"
                    initial={{ opacity: 0.2, scale: 1 }}
                    animate={{ opacity: 0, scale: 1.5 }}
                    exit={{ opacity: 0 }}
                    transition={{ repeat: Infinity, duration: 1.5 }}
                  />
                )}
              </AnimatePresence>
            </div>
          ) : (
            <Volume size={20} />
          )}
        </motion.button>
      )}
      
      {/* Transcript display (optional, could be hidden) */}
      {listening && transcript && (
        <div className="bg-gray-800 text-neon-blue p-2 rounded-md text-xs max-w-xs truncate">
          {transcript}
        </div>
      )}
    </div>
  );
}

// Add global types for Speech Recognition
declare global {
  interface Window {
    SpeechRecognition: any;
    webkitSpeechRecognition: any;
  }
} 