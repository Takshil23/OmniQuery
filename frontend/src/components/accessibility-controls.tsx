"use client"

import * as React from "react"
import { Switch } from "@/components/ui/switch"
import { Label } from "@/components/ui/label"
import { Slider } from "@/components/ui/slider"
import { useAccessibility } from "@/contexts/accessibility-context"

export function AccessibilityControls() {
  const {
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
  } = useAccessibility()

  return (
    <div className="space-y-4 p-4">
      <div className="flex items-center space-x-2">
        <Switch
          id="high-contrast"
          checked={highContrast}
          onCheckedChange={setHighContrast}
          aria-label="High Contrast Mode"
        />
        <Label htmlFor="high-contrast">High Contrast</Label>
      </div>

      <div className="flex items-center space-x-2">
        <Switch
          id="reduced-motion"
          checked={reducedMotion}
          onCheckedChange={setReducedMotion}
          aria-label="Reduced Motion"
        />
        <Label htmlFor="reduced-motion">Reduced Motion</Label>
      </div>

      <div className="flex items-center space-x-2">
        <Switch
          id="voice-input"
          checked={voiceInput}
          onCheckedChange={setVoiceInput}
          aria-label="Voice Input"
        />
        <Label htmlFor="voice-input">Voice Input</Label>
      </div>

      <div className="flex items-center space-x-2">
        <Switch
          id="narrator"
          checked={narrator}
          onCheckedChange={setNarrator}
          aria-label="Screen Reader"
        />
        <Label htmlFor="narrator">Screen Reader</Label>
      </div>

      <div className="space-y-2">
        <Label htmlFor="voice-speed">Voice Speed: {voiceSpeed.toFixed(1)}x</Label>
        <Slider
          id="voice-speed"
          min={0.5}
          max={2}
          step={0.1}
          value={[voiceSpeed]}
          onValueChange={([value]: number[]) => setVoiceSpeed(value)}
          aria-label="Voice Speed"
        />
      </div>
    </div>
  )
} 