import React, { useState, useEffect } from 'react';
import { useTheme } from '../contexts/ThemeContext';
import { motion } from 'framer-motion';

const LLMSelector = ({ onModelChange, defaultModel = "gemini" }) => {
  const { isDarkMode } = useTheme();
  const [selectedModel, setSelectedModel] = useState(defaultModel);
  const [isOpen, setIsOpen] = useState(false);

  // Update parent component when model changes
  useEffect(() => {
    if (onModelChange) {
      onModelChange(selectedModel);
    }
  }, [selectedModel, onModelChange]);

  const handleModelSelect = (model) => {
    setSelectedModel(model);
    setIsOpen(false);
  };

  const models = [
    { id: "gemini", name: "Gemini 1.5 (Default)", isPro: false },
    { id: "groq", name: "Groq (LLaMA 3)", isPro: false },
    { id: "openai", name: "OpenAI (Pro)", isPro: true },
    { id: "claude", name: "Claude (Pro)", isPro: true },
  ];

  return (
    <div className="relative">
      {/* Dropdown Trigger Button */}
      <motion.button
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        onClick={() => setIsOpen(!isOpen)}
        className={`flex items-center justify-between w-64 px-4 py-2 rounded-lg border 
        ${isDarkMode 
          ? 'bg-gray-800 border-gray-700 text-gray-100 hover:bg-gray-700' 
          : 'bg-white border-gray-300 text-gray-800 hover:bg-gray-50'
        }`}
      >
        <span className="flex items-center">
          <span className={`w-2 h-2 rounded-full mr-2 ${getModelColor(selectedModel)}`}></span>
          {models.find(m => m.id === selectedModel)?.name || "Select Model"}
        </span>
        <svg 
          className={`w-4 h-4 ml-2 transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} 
          fill="none" 
          viewBox="0 0 24 24" 
          stroke="currentColor"
        >
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
        </svg>
      </motion.button>

      {/* Dropdown Menu */}
      {isOpen && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -10 }}
          className={`absolute z-10 w-64 mt-1 rounded-lg shadow-lg overflow-hidden 
          ${isDarkMode ? 'bg-gray-800 border border-gray-700' : 'bg-white border border-gray-200'}`}
        >
          <ul>
            {models.map((model) => (
              <li key={model.id}>
                <button
                  onClick={() => handleModelSelect(model.id)}
                  className={`flex items-center w-full px-4 py-2 text-left transition-colors 
                  ${selectedModel === model.id 
                    ? (isDarkMode ? 'bg-gray-700' : 'bg-gray-100') 
                    : ''
                  } 
                  ${isDarkMode 
                    ? 'text-gray-100 hover:bg-gray-700' 
                    : 'text-gray-800 hover:bg-gray-50'
                  }`}
                >
                  <span className={`w-2 h-2 rounded-full mr-2 ${getModelColor(model.id)}`}></span>
                  <span className="flex-grow">{model.name}</span>
                  {model.isPro && (
                    <span className={`text-xs px-2 py-0.5 rounded 
                      ${isDarkMode 
                        ? 'bg-purple-900 text-purple-300' 
                        : 'bg-purple-100 text-purple-800'
                      }`}>
                      PRO
                    </span>
                  )}
                </button>
              </li>
            ))}
          </ul>
        </motion.div>
      )}
    </div>
  );
};

// Helper function to get color based on model
function getModelColor(modelId) {
  switch (modelId) {
    case 'gemini':
      return 'bg-blue-500';
    case 'groq':
      return 'bg-green-500';
    case 'openai':
      return 'bg-purple-500';
    case 'claude':
      return 'bg-yellow-500';
    default:
      return 'bg-gray-500';
  }
}

export default LLMSelector; 