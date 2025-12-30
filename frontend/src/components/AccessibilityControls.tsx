"use client";

import React, { useState, useEffect, useRef } from "react";
import { Volume2, VolumeX, Mic, MicOff, SunMoon, Eye } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";

// ClientOnly component to prevent hydration issues with Radix UI components
function ClientOnly({ children }: { children: React.ReactNode }) {
  const [mounted, setMounted] = useState(false)
  
  useEffect(() => {
    setMounted(true)
  }, [])
  
  if (!mounted) return null
  
  return <>{children}</>
}

interface AccessibilityControlsProps {
  position?: "fixed" | "absolute" | "relative";
  className?: string;
}

const AccessibilityControls: React.FC<AccessibilityControlsProps> = ({
  position = "fixed",
  className = "",
}) => {
  const [isNarratorEnabled, setIsNarratorEnabled] = useState(false);
  const [isVoiceInputEnabled, setIsVoiceInputEnabled] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isControlsOpen, setIsControlsOpen] = useState(false);
  const [voiceSpeed, setVoiceSpeed] = useState(1);
  const [highContrast, setHighContrast] = useState(false);
  
  const speechSynthesisRef = useRef<SpeechSynthesis | null>(null);
  const recognitionRef = useRef<any>(null);
  const controlsRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    // Initialize speech synthesis
    if (typeof window !== "undefined") {
      speechSynthesisRef.current = window.speechSynthesis;
      
      // Initialize speech recognition if available in browser
      if (window.SpeechRecognition || window.webkitSpeechRecognition) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        recognitionRef.current = new SpeechRecognition();
        recognitionRef.current.continuous = true;
        recognitionRef.current.interimResults = true;
        
        recognitionRef.current.onresult = (event: any) => {
          const transcript = Array.from(event.results)
            .map((result: any) => result[0])
            .map((result) => result.transcript)
            .join("");
          
          if (event.results[0].isFinal) {
            processVoiceCommand(transcript);
          }
        };
        
        recognitionRef.current.onend = () => {
          if (isListening) {
            recognitionRef.current.start();
          }
        };
      }
    }
    
    // Cleanup on unmount
    return () => {
      if (speechSynthesisRef.current) {
        speechSynthesisRef.current.cancel();
      }
      if (recognitionRef.current) {
        recognitionRef.current.stop();
      }
    };
  }, [isListening]);
  
  useEffect(() => {
    // Apply high contrast mode
    if (highContrast) {
      document.documentElement.classList.add("high-contrast");
    } else {
      document.documentElement.classList.remove("high-contrast");
    }
  }, [highContrast]);
  
  // Close controls when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (controlsRef.current && !controlsRef.current.contains(event.target as Node)) {
        setIsControlsOpen(false);
      }
    };
    
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  const toggleNarrator = () => {
    setIsNarratorEnabled((prev) => !prev);
    speak(isNarratorEnabled ? "Narrator disabled" : "Narrator enabled");
  };

  const toggleVoiceInput = () => {
    setIsVoiceInputEnabled((prev) => !prev);
    
    if (!isVoiceInputEnabled && recognitionRef.current) {
      setIsListening(true);
      recognitionRef.current.start();
      speak("Voice input enabled");
    } else if (recognitionRef.current) {
      setIsListening(false);
      recognitionRef.current.stop();
      speak("Voice input disabled");
    }
  };

  const speak = (text: string) => {
    if (speechSynthesisRef.current) {
      speechSynthesisRef.current.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = voiceSpeed;
      speechSynthesisRef.current.speak(utterance);
    }
  };

  const processVoiceCommand = (command: string) => {
    const lowerCommand = command.toLowerCase().trim();
    
    // Handle common voice commands
    if (lowerCommand.includes("open guide") || lowerCommand.includes("show guide")) {
      speak("Opening guide");
      // Dispatch a custom event to open the guide
      window.dispatchEvent(new CustomEvent("omniguide:open"));
    } else if (lowerCommand.includes("close guide") || lowerCommand.includes("hide guide")) {
      speak("Closing guide");
      window.dispatchEvent(new CustomEvent("omniguide:close"));
    } else if (lowerCommand.includes("go to chat") || lowerCommand.includes("open chat")) {
      speak("Navigating to chat");
      window.location.href = "/chat";
    } else if (lowerCommand.includes("increase voice speed") || lowerCommand.includes("faster voice")) {
      setVoiceSpeed(Math.min(voiceSpeed + 0.2, 2));
      speak(`Voice speed increased to ${voiceSpeed.toFixed(1)}`);
    } else if (lowerCommand.includes("decrease voice speed") || lowerCommand.includes("slower voice")) {
      setVoiceSpeed(Math.max(voiceSpeed - 0.2, 0.5));
      speak(`Voice speed decreased to ${voiceSpeed.toFixed(1)}`);
    } else if (lowerCommand.includes("turn on high contrast") || lowerCommand.includes("enable high contrast")) {
      setHighContrast(true);
      speak("High contrast mode enabled");
    } else if (lowerCommand.includes("turn off high contrast") || lowerCommand.includes("disable high contrast")) {
      setHighContrast(false);
      speak("High contrast mode disabled");
    }
  };

  const positionClasses = {
    fixed: "fixed bottom-4 right-4 z-50",
    absolute: "absolute bottom-4 right-4",
    relative: "relative",
  };

  return (
    <div className={`${positionClasses[position]} ${className}`} ref={controlsRef}>
      {/* Accessibility Button */}
      <TooltipProvider>
        <Tooltip>
          <TooltipTrigger asChild>
            <Button
              variant="outline"
              size="icon"
              className="rounded-full bg-primary/10 hover:bg-primary/20"
              onClick={() => setIsControlsOpen(!isControlsOpen)}
            >
              <Eye className="h-5 w-5" />
              <span className="sr-only">Accessibility Controls</span>
            </Button>
          </TooltipTrigger>
          <TooltipContent side="left">
            <p>Accessibility Controls</p>
          </TooltipContent>
        </Tooltip>
      </TooltipProvider>

      {/* Controls Panel */}
      {isControlsOpen && (
        <div className="absolute bottom-12 right-0 w-64 p-4 rounded-lg bg-background border shadow-lg">
          <h3 className="font-medium mb-4">Accessibility Options</h3>
          
          <div className="space-y-4">
            {/* Narrator Toggle */}
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                {isNarratorEnabled ? <Volume2 className="h-4 w-4" /> : <VolumeX className="h-4 w-4" />}
                <Label htmlFor="narrator">Narrator</Label>
              </div>
              <Switch
                id="narrator"
                checked={isNarratorEnabled}
                onCheckedChange={toggleNarrator}
              />
            </div>
            
            {/* Voice Input Toggle */}
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                {isListening ? <Mic className="h-4 w-4 text-green-500" /> : <MicOff className="h-4 w-4" />}
                <Label htmlFor="voice-input">Voice Input</Label>
              </div>
              <Switch
                id="voice-input"
                checked={isVoiceInputEnabled}
                onCheckedChange={toggleVoiceInput}
              />
            </div>
            
            {/* Voice Speed */}
            {isNarratorEnabled && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <Label htmlFor="voice-speed">Voice Speed</Label>
                  <span className="text-xs">{voiceSpeed.toFixed(1)}x</span>
                </div>
                <Slider
                  id="voice-speed"
                  min={0.5}
                  max={2}
                  step={0.1}
                  value={[voiceSpeed]}
                  onValueChange={(value: number[]) => setVoiceSpeed(value[0])}
                />
              </div>
            )}
            
            {/* High Contrast Mode */}
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <SunMoon className="h-4 w-4" />
                <Label htmlFor="high-contrast">High Contrast</Label>
              </div>
              <Switch
                id="high-contrast"
                checked={highContrast}
                onCheckedChange={setHighContrast}
              />
            </div>
          </div>
          
          <div className="mt-4 pt-2 border-t text-xs text-muted-foreground">
            <p>Try voice commands like "Open guide" or "Go to chat"</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default AccessibilityControls; 