"use client";

import * as React from "react";
import { cn } from "@/lib/utils";

export interface InputProps
  extends React.InputHTMLAttributes<HTMLInputElement> {
  neon?: boolean;
  error?: string;
  ariaLabel?: string;
}

const Input = React.forwardRef<HTMLInputElement, InputProps>(
  ({ className, type, neon = false, error, ariaLabel, ...props }, ref) => {
    const baseClasses = "flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50";
    const neonClasses = "bg-black border-neon-blue/50 focus:border-neon-blue text-white placeholder:text-gray-400 focus:animate-pulse-glow focus:outline-none focus:ring-neon-blue";
    const errorClasses = "border-red-500 focus:border-red-500 focus:ring-red-500";
    
    const inputId = props.id || `input-${React.useId()}`;
    const errorId = error ? `${inputId}-error` : undefined;
    
    return (
      <div className="w-full">
        <input
          type={type}
          className={cn(
            baseClasses,
            neon && neonClasses,
            error && errorClasses,
            className
          )}
          ref={ref}
          id={inputId}
          aria-label={ariaLabel}
          aria-invalid={error ? "true" : "false"}
          aria-describedby={errorId}
          {...props}
        />
        {error && (
          <div 
            id={errorId}
            className="mt-1 text-sm text-red-500" 
            role="alert"
          >
            {error}
          </div>
        )}
      </div>
    );
  }
);
Input.displayName = "Input";

export { Input }; 