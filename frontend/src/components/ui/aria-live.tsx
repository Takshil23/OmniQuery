"use client"

import * as React from "react"

interface AriaLiveProps extends React.HTMLAttributes<HTMLDivElement> {
  message: string
  priority?: "polite" | "assertive"
}

export function AriaLive({
  message,
  priority = "polite",
  className,
  ...props
}: AriaLiveProps) {
  return (
    <div
      role="status"
      aria-live={priority}
      className={className}
      {...props}
    >
      {message}
    </div>
  )
} 