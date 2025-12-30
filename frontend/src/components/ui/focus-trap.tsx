"use client"

import * as React from "react"
import { createFocusTrap, FocusTargetOrFalse } from "focus-trap"

interface FocusTrapProps extends React.HTMLAttributes<HTMLDivElement> {
  active?: boolean
  initialFocus?: FocusTargetOrFalse | (() => HTMLElement)
}

export function FocusTrap({
  active = true,
  initialFocus = false,
  children,
  className,
  ...props
}: FocusTrapProps) {
  const containerRef = React.useRef<HTMLDivElement>(null)
  const focusTrapRef = React.useRef<ReturnType<typeof createFocusTrap>>()

  React.useEffect(() => {
    if (containerRef.current && active) {
      focusTrapRef.current = createFocusTrap(containerRef.current, {
        initialFocus,
        escapeDeactivates: true,
        clickOutsideDeactivates: true,
      })
      focusTrapRef.current.activate()

      return () => {
        focusTrapRef.current?.deactivate()
      }
    }
  }, [active, initialFocus])

  return (
    <div ref={containerRef} className={className} {...props}>
      {children}
    </div>
  )
} 