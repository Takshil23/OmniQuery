import React from 'react';
import ChatInterface from '../components/ChatInterface';
import { motion } from 'framer-motion';
import { useTheme } from '../contexts/ThemeContext';

const ChatPage = () => {
  const { isDarkMode } = useTheme();

  return (
    <div className="w-full max-w-7xl mx-auto">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="mb-8 text-center">
          <motion.h1 
            className={`text-4xl font-bold mb-2 ${isDarkMode ? 'text-white' : 'text-gray-800'}`}
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2, duration: 0.5 }}
          >
            OmniQuery AI Chat
          </motion.h1>
          <motion.p 
            className={`text-lg ${isDarkMode ? 'text-gray-300' : 'text-gray-600'}`}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.4, duration: 0.5 }}
          >
            Choose your AI model and start a conversation
          </motion.p>
        </div>
        
        <ChatInterface />
      </motion.div>
    </div>
  );
};

export default ChatPage; 