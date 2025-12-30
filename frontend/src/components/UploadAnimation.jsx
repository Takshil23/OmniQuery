import React, { useContext } from 'react';
import { motion } from 'framer-motion';
import { useTheme } from '../contexts/ThemeContext';

const UploadAnimation = ({ progress, isDarkMode }) => {
  // Define neon colors based on dark mode
  const neonColors = isDarkMode 
    ? ['#ff00ff', '#00ffff', '#ff9900', '#33ff33'] // Neon colors for dark mode
    : ['#ff66b2', '#66d9ff', '#ffcc66', '#99ff99']; // Softer colors for light mode
  
  // Random color from the neon colors
  const getRandomColor = () => {
    return neonColors[Math.floor(Math.random() * neonColors.length)];
  };

  // Animation variants for the particles
  const particleVariants = {
    initial: { 
      scale: 0,
      opacity: 0,
      y: 0
    },
    animate: {
      scale: [0, 1, 0.8, 0],
      opacity: [0, 0.8, 0.6, 0],
      y: [-20, -40, -60],
      transition: { 
        duration: 1.5,
        repeat: Infinity,
        repeatType: "loop",
        ease: "easeInOut"
      }
    }
  };

  // Generate multiple particles
  const particles = Array.from({ length: 8 }).map((_, index) => {
    const delay = index * 0.15;
    const color = getRandomColor();
    const size = Math.floor(Math.random() * 10) + 5; // Random size between 5-15px
    
    return (
      <motion.div
        key={index}
        className="absolute"
        style={{
          left: `${10 + (index * 10)}%`,
          bottom: 0,
          width: size,
          height: size,
          backgroundColor: color,
          borderRadius: '50%',
          filter: isDarkMode ? `blur(2px) drop-shadow(0 0 5px ${color})` : 'none',
        }}
        variants={particleVariants}
        initial="initial"
        animate="animate"
        transition={{
          delay,
        }}
      />
    );
  });

  // Progress bar animation
  const progressVariants = {
    initial: { width: 0 },
    animate: { 
      width: `${progress}%`,
      transition: { duration: 0.3, ease: "easeOut" }
    }
  };

  // Upload complete celebration animation
  const completeVariants = {
    initial: { scale: 0 },
    animate: { 
      scale: [0, 1.2, 1],
      transition: { duration: 0.5, ease: "backOut" }
    }
  };

  return (
    <div className="relative w-full h-16 overflow-hidden">
      {/* Progress bar */}
      <div
        className={`w-full h-2 rounded-full mb-2 ${
          isDarkMode ? 'bg-gray-800' : 'bg-gray-200'
        }`}
      >
        <motion.div
          className={`h-full rounded-full ${
            isDarkMode 
              ? 'bg-gradient-to-r from-purple-500 via-cyan-500 to-green-400' 
              : 'bg-gradient-to-r from-blue-500 via-purple-500 to-pink-500'
          }`}
          style={{ 
            boxShadow: isDarkMode ? '0 0 10px rgba(139, 92, 246, 0.5)' : 'none'
          }}
          variants={progressVariants}
          initial="initial"
          animate="animate"
        />
      </div>

      {/* Particle effects */}
      <div className="relative h-12">
        {progress < 100 ? (
          particles
        ) : (
          <motion.div
            className="absolute inset-0 flex items-center justify-center"
            variants={completeVariants}
            initial="initial"
            animate="animate"
          >
            <div 
              className={`text-3xl ${
                isDarkMode ? 'text-green-400' : 'text-green-600'
              }`}
              style={{
                filter: isDarkMode ? 'drop-shadow(0 0 8px rgba(74, 222, 128, 0.8))' : 'none',
              }}
            >
              ✅
            </div>
          </motion.div>
        )}
      </div>
    </div>
  );
};

export default UploadAnimation; 