"use client";

import React, { useState, useEffect } from 'react';
import Image from 'next/image';
import { motion } from 'framer-motion';
import { cn } from '@/lib/utils';

interface OmniAvatarProps {
  size?: 'sm' | 'md' | 'lg' | 'xl' | '2xl';
  border?: boolean;
  pulse?: boolean;
  glow?: boolean;
  animate?: boolean;
  speaking?: boolean;
  emotion?: 'neutral' | 'happy' | 'thinking' | 'surprised';
  className?: string;
  src?: string;
  alt?: string;
  name?: string;
  onClick?: () => void;
}

export function OmniAvatar({
  size = 'md',
  border = false,
  pulse = false,
  glow = false,
  animate = false,
  speaking = false,
  emotion = 'neutral',
  className = "",
  src = "/omni-avatar.png",
  alt = "OmniQuery AI Assistant",
  onClick
}: OmniAvatarProps) {
  const [isHovered, setIsHovered] = useState(false);
  const [mounted, setMounted] = useState(false);
  
  // Add mounted state to prevent hydration issues with animations
  useEffect(() => {
    setMounted(true);
  }, []);
  
  // Determine the source based on emotion if different emotions are available
  const avatarSrc = emotion === 'neutral' ? src : `/omni-avatar-${emotion}.png`;
  
  // Define size classes
  const sizeClasses = {
    sm: { container: 'h-8 w-8', image: 'h-8 w-8' },
    md: { container: 'h-12 w-12', image: 'h-12 w-12' },
    lg: { container: 'h-16 w-16', image: 'h-16 w-16' },
    xl: { container: 'h-24 w-24', image: 'h-24 w-24' },
    '2xl': { container: 'h-32 w-32', image: 'h-32 w-32' }
  };

  // Get the correct dimensions based on size
  const dimensions = {
    sm: { width: 32, height: 32 },
    md: { width: 48, height: 48 },
    lg: { width: 64, height: 64 },
    xl: { width: 96, height: 96 },
    '2xl': { width: 128, height: 128 }
  };
  
  // Animation variants
  const containerVariants = {
    initial: { 
      scale: 0.95, 
      opacity: 0.9 
    },
    animate: { 
      scale: 1, 
      opacity: 1,
      transition: {
        duration: 0.3
      }
    },
    hover: { 
      scale: 1.05,
      boxShadow: "0 0 15px 2px rgba(0, 191, 255, 0.5)",
      transition: {
        duration: 0.2
      }
    },
    speaking: {
      scale: [1, 1.02, 1],
      rotate: [0, 1, 0, -1, 0],
      transition: {
        repeat: Infinity,
        duration: 2
      }
    }
  };
  
  const glowVariants = {
    initial: {
      opacity: 0.2
    },
    animate: {
      opacity: [0.2, 0.4, 0.2],
      scale: [1, 1.15, 1],
      transition: {
        repeat: Infinity,
        duration: 3
      }
    },
    speaking: {
      opacity: [0.3, 0.5, 0.3],
      scale: [1, 1.2, 1],
      transition: {
        repeat: Infinity,
        duration: 1.5
      }
    }
  };

  if (!mounted) {
    // Static version for initial render to prevent hydration mismatch
    return (
      <div 
        className={cn(
          "relative rounded-full overflow-hidden", 
          sizeClasses[size].container,
          border && "border-2 border-neon-blue",
          glow && "shadow-glow",
          pulse && "animate-pulse",
          className
        )}
      >
        <Image
          src={avatarSrc}
          alt={alt}
          width={dimensions[size].width}
          height={dimensions[size].height}
          className={cn("object-cover", sizeClasses[size].image)}
          priority
        />
      </div>
    );
  }

  return (
    <motion.div 
      className={cn(
        "relative rounded-full overflow-hidden", 
        sizeClasses[size].container,
        border && "border-2 border-neon-blue",
        className
      )}
      initial="initial"
      animate={speaking ? "speaking" : animate ? "animate" : "initial"}
      whileHover={onClick ? "hover" : undefined}
      variants={containerVariants}
      onHoverStart={() => setIsHovered(true)}
      onHoverEnd={() => setIsHovered(false)}
      onClick={onClick}
      style={{ cursor: onClick ? 'pointer' : 'default' }}
    >
      <Image
        src={avatarSrc}
        alt={alt}
        width={dimensions[size].width}
        height={dimensions[size].height}
        className={cn(
          "object-cover",
          sizeClasses[size].image
        )}
        priority
      />
      
      {/* Speaking overlay effect */}
      {speaking && (
        <motion.div 
          className="absolute inset-0 bg-gradient-to-b from-transparent to-neon-blue/20 rounded-full"
          animate={{ opacity: [0, 0.3, 0] }}
          transition={{ repeat: Infinity, duration: 1.5 }}
        />
      )}
      
      {/* Hover effect */}
      {isHovered && (
        <motion.div
          className="absolute inset-0 bg-neon-blue/10 rounded-full"
          initial={{ opacity: 0 }}
          animate={{ opacity: 0.3 }}
          exit={{ opacity: 0 }}
        />
      )}
      
      {/* Glow effect */}
      {glow && (
        <motion.div 
          className="absolute -inset-2 rounded-full bg-neon-blue/10 z-[-1]"
          variants={glowVariants}
          initial="initial"
          animate={speaking ? "speaking" : "animate"}
        />
      )}
    </motion.div>
  );
} 