"use client";

import React, { useState, useEffect, useRef } from 'react';
import Image from 'next/image';
import { motion, AnimatePresence } from 'framer-motion';
import { Volume2 } from 'lucide-react';

interface WelcomeMessageProps {
  message?: string;
  avatar?: string;
  voiceEnabled?: boolean;
}

export function WelcomeMessage({
  message = "Welcome to OmniQuery! I'm your AI assistant. How can I help you today?",
  avatar = "/omni-avatar.png",
  voiceEnabled = true
}: WelcomeMessageProps) {
  const [isVisible, setIsVisible] = useState(true);
  const [hasSpoken, setHasSpoken] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [voicesLoaded, setVoicesLoaded] = useState(false);
  const speechSynthesisRef = useRef<SpeechSynthesis | null>(null);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      speechSynthesisRef.current = window.speechSynthesis;
      
      // Load voices - they might not be immediately available
      const loadVoices = () => {
        const voices = speechSynthesisRef.current?.getVoices() || [];
        if (voices.length > 0) {
          setVoicesLoaded(true);
        }
      };
      
      // Try to load voices immediately
      loadVoices();
      
      // Add event listener for when voices change/load
      speechSynthesisRef.current?.addEventListener('voiceschanged', loadVoices);
      
      // Auto-dismiss after 10 seconds
      const timer = setTimeout(() => {
        setIsVisible(false);
      }, 10000);
      
      return () => {
        if (speechSynthesisRef.current) {
          speechSynthesisRef.current.cancel();
          speechSynthesisRef.current.removeEventListener('voiceschanged', loadVoices);
        }
        clearTimeout(timer);
      };
    }
  }, []);

  useEffect(() => {
    // Speak welcome message after voices are loaded
    if (voiceEnabled && isVisible && !hasSpoken && speechSynthesisRef.current && voicesLoaded) {
      // Small delay to ensure voices are fully loaded
      const timer = setTimeout(() => {
        speakWelcomeMessage();
      }, 500);
      
      return () => clearTimeout(timer);
    }
  }, [voiceEnabled, isVisible, hasSpoken, voicesLoaded]);

  const getFemaleVoice = () => {
    if (!speechSynthesisRef.current) return null;
    
    const voices = speechSynthesisRef.current.getVoices();
    console.log("Available voices:", voices.map(v => v.name));
    
    // First priority: specifically named female voices
    const explicitFemaleVoice = voices.find(voice => 
      (voice.name.includes('female') || 
       voice.name.includes('Female') || 
       voice.name.includes('Samantha') || 
       voice.name.includes('Ava') ||
       voice.name.includes('Joanna') ||
       voice.name.includes('Kendra') ||
       voice.name.includes('Siri') ||
       voice.name.includes('Karen') ||
       voice.name.includes('Lisa') ||
       voice.name.includes('Google UK English Female')) &&
      voice.lang.includes('en')
    );
    
    if (explicitFemaleVoice) return explicitFemaleVoice;
    
    // Second priority: Microsoft voices tend to be better quality
    const microsoftVoice = voices.find(voice => 
      voice.name.includes('Microsoft') && 
      !voice.name.toLowerCase().includes('male') &&
      voice.lang.includes('en')
    );
    
    if (microsoftVoice) return microsoftVoice;
    
    // Third priority: Try to find any voice that's not explicitly male
    const nonMaleVoice = voices.find(voice => 
      !voice.name.toLowerCase().includes('male') &&
      voice.lang.includes('en')
    );
    
    return nonMaleVoice || voices[0]; // Fallback to the first available voice
  };

  const speakWelcomeMessage = () => {
    if (!speechSynthesisRef.current) return;
    
    // Cancel any ongoing speech
    speechSynthesisRef.current.cancel();
    
    const utterance = new SpeechSynthesisUtterance(message);
    
    // Set a female voice if available
    const femaleVoice = getFemaleVoice();
    
    if (femaleVoice) {
      console.log("Using voice:", femaleVoice.name);
      utterance.voice = femaleVoice;
    }
    
    // Adjust for more natural female voice
    utterance.pitch = 1.2;  // Slightly higher pitch
    utterance.rate = 0.9;   // Slightly slower for clarity
    utterance.volume = 1.0; // Full volume
    
    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => {
      setIsSpeaking(false);
      setHasSpoken(true);
    };
    utterance.onerror = (e) => {
      console.error("Speech synthesis error:", e);
      setIsSpeaking(false);
      setHasSpoken(true);
    };
    
    speechSynthesisRef.current.speak(utterance);
  };

  const handleDismiss = () => {
    if (speechSynthesisRef.current) {
      speechSynthesisRef.current.cancel();
    }
    setIsVisible(false);
  };

  return (
    <AnimatePresence>
      {isVisible && (
        <motion.div
          className="fixed bottom-8 right-8 z-50 flex items-start gap-4 bg-black/80 border border-neon-blue/30 p-4 rounded-lg shadow-glow max-w-md"
          initial={{ opacity: 0, y: 20, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 10, scale: 0.9 }}
          transition={{ type: "spring", stiffness: 300, damping: 25 }}
        >
          <div className="relative">
            <motion.div
              initial={{ scale: 0.9 }}
              animate={{ 
                scale: [1, 1.05, 1],
                rotate: isSpeaking ? [0, 1, 0, -1, 0] : [0, 0, 0] 
              }}
              transition={{ 
                repeat: Infinity, 
                duration: 3, 
                repeatType: "reverse" 
              }}
            >
              <Image
                src={avatar}
                alt="OmniQuery Assistant"
                width={140}
                height={140}
                className="rounded-full border-2 border-neon-blue shadow-glow"
                priority
              />
              
              {/* Animated overlay for speaking effect */}
              {isSpeaking && (
                <motion.div 
                  className="absolute inset-0 rounded-full bg-gradient-to-b from-transparent to-neon-blue/20"
                  animate={{ opacity: [0, 0.3, 0] }}
                  transition={{ repeat: Infinity, duration: 1.5 }}
                />
              )}
            </motion.div>
            
            {/* Animated speaking indicator */}
            {isSpeaking && (
              <motion.div 
                className="absolute -bottom-2 -right-2 bg-neon-blue rounded-full p-2"
                animate={{ 
                  opacity: [1, 0.6, 1],
                  scale: [1, 1.1, 1]
                }}
                transition={{ repeat: Infinity, duration: 1 }}
              >
                <Volume2 size={18} className="text-black" />
              </motion.div>
            )}
            
            {/* Decorative glow effect */}
            <motion.div
              className="absolute -inset-3 rounded-full bg-neon-blue/5 z-[-1]"
              animate={{ 
                scale: [1, 1.1, 1],
                opacity: [0.5, 0.8, 0.5] 
              }}
              transition={{ repeat: Infinity, duration: 4 }}
            />
          </div>
          
          <div className="flex-1">
            <div className="flex items-start justify-between">
              <h3 className="font-semibold text-neon-blue mb-1">OmniAssistant</h3>
              <button 
                onClick={handleDismiss}
                className="text-gray-400 hover:text-white text-xs"
              >
                Dismiss
              </button>
            </div>
            
            <p className="text-sm text-gray-200">{message}</p>
            
            <motion.div 
              className="mt-2 flex gap-2"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 1 }}
            >
              <button 
                onClick={speakWelcomeMessage}
                className="text-xs text-neon-blue hover:text-white flex items-center gap-1"
              >
                <Volume2 size={12} /> 
                {isSpeaking ? "Speaking..." : "Play voice"}
              </button>
            </motion.div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
} 