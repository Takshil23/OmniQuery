import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useTheme } from '../contexts/ThemeContext';
import LLMSelector from './LLMSelector';

const ChatInterface = () => {
  const { isDarkMode } = useTheme();
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [selectedModel, setSelectedModel] = useState('gemini');
  const [sessionId, setSessionId] = useState(null);
  const ws = useRef(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    const newSessionId = `session_${Date.now()}_${Math.floor(Math.random() * 1000)}`;
    setSessionId(newSessionId);
    const token = localStorage.getItem('token');
    if (!token) {
      // Handle unauthenticated user, maybe redirect to login
      console.error("No auth token found");
      return;
    }

    const wsUrl = `ws://localhost:8000/api/chat/ws/${newSessionId}?token=${token}`;
    ws.current = new WebSocket(wsUrl);

    ws.current.onopen = () => console.log("WebSocket connected");
    ws.current.onclose = () => console.log("WebSocket disconnected");

    ws.current.onmessage = (event) => {
      const receivedMessage = JSON.parse(event.data);
      setMessages((prev) => [...prev, receivedMessage]);
      setIsLoading(false);
    };

    return () => {
      ws.current.close();
    };
  }, []);

  // Scroll to bottom of messages
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleInputChange = (e) => {
    setInput(e.target.value);
  };

  const handleModelChange = (model) => {
    setSelectedModel(model);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || !ws.current || ws.current.readyState !== WebSocket.OPEN) return;

    const userMessage = { role: 'user', content: input };
    setMessages((prev) => [...prev, userMessage]);
    
    ws.current.send(JSON.stringify({
      content: input,
      model_name: selectedModel
    }));
    
    setInput('');
    setIsLoading(true);
  };

  return (
    <div className={`flex flex-col h-[80vh] w-full max-w-4xl mx-auto rounded-lg overflow-hidden
      ${isDarkMode ? 'bg-gray-900 border border-gray-700' : 'bg-white border border-gray-200'}`}>
      
      {/* Model Selector */}
      <div className={`p-4 border-b ${isDarkMode ? 'border-gray-700' : 'border-gray-200'}`}>
        <LLMSelector onModelChange={handleModelChange} defaultModel={selectedModel} />
      </div>
      
      {/* Chat Messages */}
      <div className={`flex-1 p-4 overflow-y-auto ${isDarkMode ? 'bg-gray-900' : 'bg-gray-50'}`}>
        <AnimatePresence>
          {messages.length === 0 ? (
            <motion.div 
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              className={`flex flex-col items-center justify-center h-full text-center
                ${isDarkMode ? 'text-gray-400' : 'text-gray-500'}`}
            >
              <svg className="w-16 h-16 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} 
                  d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
              </svg>
              <p className="text-lg font-medium">Start a conversation</p>
              <p className="mt-1 text-sm">Select your preferred AI model and ask a question</p>
            </motion.div>
          ) : (
            messages.map((message, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
                className={`mb-4 ${message.role === 'user' ? 'flex justify-end' : 'flex justify-start'}`}
              >
                <div className={`max-w-[80%] rounded-lg p-3 ${
                  message.role === 'user'
                    ? isDarkMode 
                      ? 'bg-blue-600 text-white' 
                      : 'bg-blue-500 text-white'
                    : isDarkMode
                      ? message.isError 
                        ? 'bg-red-900 text-red-100' 
                        : 'bg-gray-800 text-gray-100'
                      : message.isError
                        ? 'bg-red-100 text-red-800' 
                        : 'bg-white text-gray-800 border border-gray-200'
                }`}>
                  <div className="whitespace-pre-wrap">{message.content}</div>
                  
                  {/* Model tag for assistant messages */}
                  {message.role === 'assistant' && message.model && (
                    <div className={`mt-2 text-xs flex items-center ${
                      isDarkMode ? 'text-gray-400' : 'text-gray-500'
                    }`}>
                      <span className={`w-2 h-2 rounded-full mr-1 ${getModelColor(message.model)}`}></span>
                      <span>{getModelDisplayName(message.model)}</span>
                    </div>
                  )}
                </div>
              </motion.div>
            ))
          )}
          {isLoading && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="flex justify-start mb-4"
            >
              <div className={`rounded-lg p-4 ${
                isDarkMode ? 'bg-gray-800 text-gray-100' : 'bg-white text-gray-800 border border-gray-200'
              }`}>
                <motion.div 
                  className="flex space-x-2"
                  animate={{ opacity: [0.4, 1, 0.4] }}
                  transition={{ duration: 1.5, repeat: Infinity }}
                >
                  <div className={`w-2 h-2 rounded-full ${getModelColor(selectedModel)}`}></div>
                  <div className={`w-2 h-2 rounded-full ${getModelColor(selectedModel)}`}></div>
                  <div className={`w-2 h-2 rounded-full ${getModelColor(selectedModel)}`}></div>
                </motion.div>
              </div>
            </motion.div>
          )}
          <div ref={messagesEndRef} />
        </AnimatePresence>
      </div>
      
      {/* Input Area */}
      <form onSubmit={handleSubmit} className={`p-4 border-t ${isDarkMode ? 'border-gray-700' : 'border-gray-200'}`}>
        <div className="flex">
          <input
            type="text"
            className={`flex-1 p-2 rounded-l-lg border-y border-l focus:outline-none
              ${isDarkMode 
                ? 'bg-gray-800 border-gray-700 text-gray-100 focus:ring-1 focus:ring-blue-500' 
                : 'bg-white border-gray-300 text-gray-800 focus:ring-1 focus:ring-blue-400'
              }`}
            placeholder="Type your message..."
            value={input}
            onChange={handleInputChange}
            disabled={isLoading}
          />
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            type="submit"
            disabled={isLoading}
            className={`px-4 py-2 rounded-r-lg font-medium text-white
              ${isDarkMode ? 'bg-blue-600 hover:bg-blue-700' : 'bg-blue-500 hover:bg-blue-600'}
              ${isLoading ? 'opacity-50 cursor-not-allowed' : ''}
            `}
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
            </svg>
          </motion.button>
        </div>
      </form>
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

// Helper function to get display name
function getModelDisplayName(modelId) {
  switch (modelId) {
    case 'gemini':
      return 'Gemini 1.5';
    case 'groq':
      return 'Groq (LLaMA 3)';
    case 'openai':
      return 'OpenAI GPT';
    case 'claude':
      return 'Claude';
    default:
      return modelId;
  }
}

export default ChatInterface; 