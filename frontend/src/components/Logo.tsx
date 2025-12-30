"use client";

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { cn } from '@/lib/utils';
import { motion, Variants } from 'framer-motion';

interface LogoProps {
  className?: string;
  size?: 'sm' | 'md' | 'lg';
  withText?: boolean;
}

export function Logo({ className = "", size = 'md', withText = true }: LogoProps) {
  // Track theme changes and interactions
  const [isDarkMode, setIsDarkMode] = useState(true);
  const [isThemeChanging, setIsThemeChanging] = useState(false);
  const [isHovered, setIsHovered] = useState(false);
  const [hasInteracted, setHasInteracted] = useState(false);
  
  // Size mapping for different display options
  const sizeClasses = {
    sm: 'h-6',
    md: 'h-8',
    lg: 'h-10',
  };
  
  // Dimensions for the logo image
  const dimensions = {
    sm: { width: 100, height: 30 },
    md: { width: 133, height: 40 },
    lg: { width: 167, height: 50 },
  };
  
  // Play a random animation occasionally
  useEffect(() => {
    // Only play if we haven't interacted yet
    if (!hasInteracted) {
      const timer = setTimeout(() => {
        setIsHovered(true);
        
        // Reset after animation completes
        setTimeout(() => {
          setIsHovered(false);
        }, 1500);
      }, 5000 + Math.random() * 10000); // Random time between 5-15 seconds
      
      return () => clearTimeout(timer);
    }
  }, [isHovered, hasInteracted]);
  
  // Track theme changes
  useEffect(() => {
    // Check initial theme
    const isDark = document.documentElement.classList.contains('dark');
    setIsDarkMode(isDark);
    
    // Set up observer to watch for theme changes
    const observer = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        if (mutation.attributeName === 'class') {
          const isDark = document.documentElement.classList.contains('dark');
          if (isDark !== isDarkMode) {
            // Theme is changing
            setIsThemeChanging(true);
            setIsDarkMode(isDark);
            
            // Reset animation after a short delay
            setTimeout(() => {
              setIsThemeChanging(false);
            }, 1000);
          }
        }
      });
    });
    
    observer.observe(document.documentElement, { attributes: true });
    
    return () => observer.disconnect();
  }, [isDarkMode]);

  // Set up animation variants
  const logoVariants: Variants = {
    initial: { 
      scale: 1,
      rotate: 0,
      filter: "drop-shadow(0 0 0px rgba(0, 191, 255, 0))"
    },
    themeChange: {
      filter: [
        "drop-shadow(0 0 3px rgba(0, 191, 255, 0.5))", 
        "drop-shadow(0 0 8px rgba(0, 191, 255, 0.8))",
        "drop-shadow(0 0 3px rgba(0, 191, 255, 0.5))"
      ],
      scale: [1, 1.05, 1],
      transition: { duration: 0.8 }
    },
    hover: {
      scale: [1, 1.08, 1.05],
      rotate: [0, -3, 3, -2, 0],
      filter: "drop-shadow(0 0 5px rgba(0, 191, 255, 0.7))",
      transition: { 
        duration: 0.8,
        ease: "easeInOut"
      }
    },
    idle: {
      scale: [1, 1.02, 1],
      rotate: [0, 1, 0, -1, 0],
      filter: "drop-shadow(0 0 3px rgba(0, 191, 255, 0.3))",
      transition: { 
        duration: 2,
        repeat: Infinity,
        repeatType: "reverse",
        ease: "easeInOut"
      }
    }
  };

  // Determine current animation state
  const currentAnimation = isThemeChanging 
    ? "themeChange" 
    : isHovered 
      ? "hover" 
      : hasInteracted 
        ? "initial" 
        : "idle";

  return (
    <Link 
      href="/" 
      className={cn("flex items-center gap-2", className)}
      onMouseEnter={() => {
        setIsHovered(true);
        setHasInteracted(true);
      }}
      onMouseLeave={() => {
        setIsHovered(false);
      }}
      onClick={() => {
        setIsHovered(true);
        setHasInteracted(true);
        // Reset after animation
        setTimeout(() => setIsHovered(false), 800);
      }}
    >
      <motion.div 
        className={cn(
          "relative", 
          sizeClasses[size],
          isThemeChanging && "transition-all duration-500"
        )}
        initial="initial"
        animate={currentAnimation}
        variants={logoVariants}
      >
        <Image 
          src="/logo.png" 
          width={dimensions[size].width}
          height={dimensions[size].height}
          alt="OmniQuery Logo"
          className={cn(
            "object-contain h-full w-auto transition-all duration-300",
            isDarkMode ? "brightness-105" : "brightness-100"
          )}
          priority
        />
      </motion.div>
      
      {withText && (
        <motion.span 
          className={cn(
            "text-xl font-bold bg-gradient-to-r from-primary to-neon-blue inline-block text-transparent bg-clip-text",
            isThemeChanging && "animate-pulse"
          )}
          animate={isHovered ? {
            scale: [1, 1.05, 1],
            transition: { duration: 0.5 }
          } : {}}
        >
          OmniQuery
        </motion.span>
      )}
    </Link>
  );
} 