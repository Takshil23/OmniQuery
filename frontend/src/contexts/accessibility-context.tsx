"use client"

import * as React from "react"
import { createContext, useContext, useState, useEffect, useCallback } from "react"

interface AccessibilityContextType {
  highContrast: boolean
  setHighContrast: (value: boolean) => void
  reducedMotion: boolean
  setReducedMotion: (value: boolean) => void
  voiceInput: boolean
  setVoiceInput: (value: boolean) => void
  narrator: boolean
  setNarrator: (value: boolean) => void
  voiceSpeed: number
  setVoiceSpeed: (value: number) => void
  speak: (text: string) => void
  stopSpeaking: () => void
}

const AccessibilityContext = createContext<AccessibilityContextType | undefined>(undefined)

export function AccessibilityProvider({ children }: { children: React.ReactNode }) {
  const [highContrast, setHighContrast] = useState(false)
  const [reducedMotion, setReducedMotion] = useState(false)
  const [voiceInput, setVoiceInput] = useState(false)
  const [narrator, setNarrator] = useState(false)
  const [voiceSpeed, setVoiceSpeed] = useState(1.0)
  const [recognition, setRecognition] = useState<SpeechRecognition | null>(null)
  const [utterance, setUtterance] = useState<SpeechSynthesisUtterance | null>(null)

  // Initialize speech recognition
  useEffect(() => {
    if (typeof window !== 'undefined' && 'webkitSpeechRecognition' in window) {
      const speechRecognition = new (window as any).webkitSpeechRecognition()
      speechRecognition.continuous = true
      speechRecognition.interimResults = true
      setRecognition(speechRecognition)
    }
  }, [])

  // Handle voice input
  useEffect(() => {
    if (recognition) {
      if (voiceInput) {
        recognition.start()
      } else {
        recognition.stop()
      }

      recognition.onresult = (event: SpeechRecognitionEvent) => {
        const transcript = Array.from(event.results)
          .map(result => result[0].transcript)
          .join('')
        // Handle the transcript (you can dispatch an event or update state)
        console.log('Voice input:', transcript)
      }
    }
  }, [voiceInput, recognition])

  // Speech synthesis setup
  const speak = useCallback((text: string) => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      const synth = window.speechSynthesis
      const utterance = new SpeechSynthesisUtterance(text)
      
      // Wait for voices to be loaded
      const getVoices = () => {
        const voices = synth.getVoices()
        const femaleVoice = voices.find(voice => 
          voice.name.includes('female') || 
          voice.name.includes('Female') ||
          voice.name.includes('Microsoft Zira') ||
          voice.name.includes('Zira') ||
          voice.name.includes('Google US English Female')
        )
        
        if (femaleVoice) {
          utterance.voice = femaleVoice
        }
        
        utterance.rate = voiceSpeed
        utterance.pitch = 1.0
        utterance.volume = 1.0
        
        synth.speak(utterance)
        setUtterance(utterance)
      }

      // If voices are already loaded, use them
      if (synth.getVoices().length > 0) {
        getVoices()
      } else {
        // Wait for voices to be loaded
        synth.onvoiceschanged = getVoices
      }
    }
  }, [voiceSpeed])

  const stopSpeaking = useCallback(() => {
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel()
    }
  }, [])

  // Apply high contrast mode
  useEffect(() => {
    if (highContrast) {
      document.documentElement.classList.add('high-contrast')
    } else {
      document.documentElement.classList.remove('high-contrast')
    }
  }, [highContrast])

  // Apply reduced motion
  useEffect(() => {
    if (reducedMotion) {
      document.documentElement.style.setProperty('--animation-duration', '0ms')
    } else {
      document.documentElement.style.removeProperty('--animation-duration')
    }
  }, [reducedMotion])

  return (
    <AccessibilityContext.Provider
      value={{
        highContrast,
        setHighContrast,
        reducedMotion,
        setReducedMotion,
        voiceInput,
        setVoiceInput,
        narrator,
        setNarrator,
        voiceSpeed,
        setVoiceSpeed,
        speak,
        stopSpeaking,
      }}
    >
      {children}
    </AccessibilityContext.Provider>
  )
}

export function useAccessibility() {
  const context = useContext(AccessibilityContext)
  if (context === undefined) {
    throw new Error("useAccessibility must be used within an AccessibilityProvider")
  }
  return context
} 