'use client'

import { ThemeProvider } from 'next-themes'
import { ReactNode, useState, useEffect } from 'react'
import { TooltipProvider } from '@/components/ui/tooltip'
import { AccessibilityProvider } from '@/contexts/accessibility-context'
import { LoadingProvider } from '@/contexts/LoadingContext'

// ClientOnly component to prevent hydration issues
function ClientOnly({ children }: { children: ReactNode }) {
  const [mounted, setMounted] = useState(false)
  
  useEffect(() => {
    setMounted(true)
  }, [])
  
  if (!mounted) return null
  
  return <>{children}</>
}

export function Providers({ children }: { children: ReactNode }) {
  const [mounted, setMounted] = useState(false)

  // Prevent hydration errors by only rendering client-side components after mount
  useEffect(() => {
    setMounted(true)
  }, [])

  if (!mounted) {
    return (
      <div className="hidden">
        {/* Render just the children without any client-side wrappers to avoid hydration issues */}
        {children}
      </div>
    )
  }
  
  return (
    <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
      <AccessibilityProvider>
        <TooltipProvider>
          <LoadingProvider>
            {children}
          </LoadingProvider>
        </TooltipProvider>
      </AccessibilityProvider>
    </ThemeProvider>
  )
} 