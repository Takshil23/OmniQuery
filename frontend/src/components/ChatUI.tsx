import { useState, useRef, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Send, Mic, PlusCircle, FileText, User, Bot, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import { useTheme } from 'next-themes';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
}

interface ChatUIProps {
  initialMessages?: Message[];
  onSendMessage: (message: string) => Promise<void>;
  onFileUpload?: (file: File) => Promise<void>;
  isLoading?: boolean;
  enableVoiceInput?: boolean;
  enableTextToSpeech?: boolean;
}

export function ChatUI({
  initialMessages = [],
  onSendMessage,
  onFileUpload,
  isLoading = false,
  enableVoiceInput = false,
  enableTextToSpeech = false,
}: ChatUIProps) {
  const [messages, setMessages] = useState<Message[]>(initialMessages);
  const [inputValue, setInputValue] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Text-to-speech for the latest assistant message
  useEffect(() => {
    if (enableTextToSpeech && messages.length > 0) {
      const lastMessage = messages[messages.length - 1];
      if (lastMessage.role === 'assistant') {
        speakText(lastMessage.content);
      }
    }
  }, [messages, enableTextToSpeech]);

  const handleSendMessage = async () => {
    if (inputValue.trim() === '') return;

    const newMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      role: 'user',
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, newMessage]);
    setInputValue('');

    try {
      await onSendMessage(inputValue);

      // Simulate assistant response (this would be replaced with actual backend response)
      // This is just for the UI enhancements
      if (!isLoading) {
        setTimeout(() => {
          const assistantMessage: Message = {
            id: (Date.now() + 1).toString(),
            content: `This is a simulated response to "${inputValue}". In a real implementation, this would be the AI response from the backend.`,
            role: 'assistant',
            timestamp: new Date(),
          };
          setMessages((prev) => [...prev, assistantMessage]);
        }, 1000);
      }
    } catch (error) {
      console.error('Error sending message:', error);
      // Handle error appropriately
    }
  };

  const handleFileSelect = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && onFileUpload) {
      try {
        await onFileUpload(file);
        
        // Add a message about the uploaded file
        const newMessage: Message = {
          id: Date.now().toString(),
          content: `Uploaded file: ${file.name}`,
          role: 'user',
          timestamp: new Date(),
        };
        
        setMessages((prev) => [...prev, newMessage]);
      } catch (error) {
        console.error('Error uploading file:', error);
        // Handle error appropriately
      }
    }
  };

  const toggleVoiceRecording = () => {
    if (isRecording) {
      // Stop recording and process audio
      setIsRecording(false);
      // In a real implementation, you'd handle the recorded audio here
    } else {
      // Start recording
      setIsRecording(true);
      // In a real implementation, you'd start the recording process here
    }
  };

  const speakText = (text: string) => {
    if (!enableTextToSpeech) return;
    
    // Use browser's Speech Synthesis API
    const speechSynthesis = window.speechSynthesis;
    const utterance = new SpeechSynthesisUtterance(text);
    speechSynthesis.speak(utterance);
  };

  const getMessageVariants = (isUser: boolean) => ({
    initial: { 
      opacity: 0, 
      x: isUser ? 20 : -20,
      y: 10,
      scale: 0.95
    },
    animate: { 
      opacity: 1, 
      x: 0,
      y: 0,
      scale: 1,
      transition: { 
        type: "spring", 
        damping: 15, 
        stiffness: 200,
        duration: 0.4
      }
    },
    exit: { 
      opacity: 0, 
      y: 10, 
      transition: { duration: 0.2 } 
    }
  });

  const typingIndicatorVariants = {
    initial: { opacity: 0 },
    animate: { 
      opacity: 1,
      transition: { duration: 0.3 }
    },
    exit: { opacity: 0 }
  };

  const dotVariants = {
    initial: { y: 0 },
    animate: {
      y: [0, -5, 0],
      transition: {
        repeat: Infinity,
        repeatType: "loop" as const,
        duration: 1,
        times: [0, 0.5, 1]
      }
    }
  };

  const getFormattedTime = (timestamp: Date) => {
    return new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="flex flex-col h-full w-full">
      <div className="flex-1 overflow-y-auto p-2 md:p-4 space-y-4">
        {messages.length === 0 && !isLoading && (
          <div className="flex flex-col items-center justify-center h-full text-center px-4 py-10">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
              className="mb-6"
            >
              <div className="w-16 h-16 bg-neon-blue/10 rounded-full flex items-center justify-center mb-4 mx-auto">
                <Sparkles className="h-8 w-8 text-neon-blue" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Start a Conversation</h3>
              <p className="text-muted-foreground text-sm max-w-sm mx-auto">
                Ask OmniQuery anything about your documents, data, or just have a general conversation.
              </p>
            </motion.div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-2 max-w-lg w-full">
              {[
                "What can you tell me about this document?",
                "Summarize the key points from my files",
                "Create a study plan for me",
                "Help me analyze this data"
              ].map((suggestion, index) => (
                <motion.button
                  key={index}
                  className="border border-neon-blue/30 hover:border-neon-blue rounded-lg p-3 
                    text-left text-sm bg-black/20 hover:bg-neon-blue/10 transition-all duration-200"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.1 * index, duration: 0.3 }}
                  onClick={() => {
                    setInputValue(suggestion);
                    setTimeout(() => handleSendMessage(), 100);
                  }}
                >
                  {suggestion}
                </motion.button>
              ))}
            </div>
          </div>
        )}

        <AnimatePresence>
          {messages.map((message) => (
            <motion.div
              key={message.id}
              variants={getMessageVariants(message.role === 'user')}
              initial="initial"
              animate="animate"
              exit="exit"
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'} mb-4`}
            >
              <div className={`max-w-[85%] md:max-w-[75%] ${message.role === 'user' ? 'order-1' : 'order-0'}`}>
                <div className={`flex items-center gap-2 mb-1 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                  <div className={`h-6 w-6 rounded-full flex items-center justify-center
                    ${message.role === 'user' 
                      ? 'bg-primary text-primary-foreground' 
                      : 'bg-neon-blue/20 text-neon-blue'}`}>
                    {message.role === 'user' ? (
                      <User className="h-3 w-3" />
                    ) : (
                      <Bot className="h-3 w-3" />
                    )}
                  </div>
                  <span className="text-xs font-medium">
                    {message.role === 'user' ? 'You' : 'OmniQuery'}
                  </span>
                  <span className="text-xs opacity-70">
                    {getFormattedTime(message.timestamp)}
                  </span>
                </div>

                <div className={`relative rounded-2xl p-4 
                  ${message.role === 'user' 
                    ? 'bg-primary text-primary-foreground' 
                    : isDark 
                      ? 'bg-black border border-neon-blue/20 text-white shadow-glow-sm' 
                      : 'bg-gray-100 text-gray-800'
                  }`}>
                  {message.role === 'assistant' && (
                    <motion.div
                      className="absolute -inset-px rounded-2xl z-[-1] opacity-20 bg-neon-blue/10"
                      animate={{
                        boxShadow: ['0 0 0px rgba(0, 191, 255, 0)', '0 0 8px rgba(0, 191, 255, 0.5)', '0 0 0px rgba(0, 191, 255, 0)'],
                      }}
                      transition={{
                        duration: 2,
                        ease: "easeInOut",
                        repeat: Infinity,
                        repeatType: "loop"
                      }}
                    />
                  )}
                  <div className="whitespace-pre-wrap break-words text-sm md:text-base">
                    {message.content}
                  </div>
                  
                  {/* Accessibility controls for assistant messages */}
                  {message.role === 'assistant' && enableTextToSpeech && (
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={() => speakText(message.content)}
                      className="mt-2 text-xs"
                      aria-label="Listen to this message"
                    >
                      Listen
                    </Button>
                  )}
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
        
        {isLoading && (
          <motion.div
            variants={typingIndicatorVariants}
            initial="initial"
            animate="animate"
            exit="exit"
            className="flex justify-start"
          >
            <div className="flex max-w-[85%] md:max-w-[75%]">
              <div className="flex items-center gap-2 mb-1">
                <div className="h-6 w-6 rounded-full flex items-center justify-center bg-neon-blue/20 text-neon-blue">
                  <Bot className="h-3 w-3" />
                </div>
                <span className="text-xs font-medium">
                  OmniQuery
                </span>
              </div>
            </div>
          </motion.div>
        )}
        
        {isLoading && (
          <motion.div
            variants={typingIndicatorVariants}
            initial="initial"
            animate="animate"
            exit="exit"
            className="flex justify-start mb-4"
          >
            <div className={`rounded-2xl p-4 ${
              isDark 
                ? 'bg-black border border-neon-blue/20 text-white shadow-glow-sm' 
                : 'bg-gray-100 text-gray-800'
            }`}>
              <div className="flex space-x-2">
                <motion.div variants={dotVariants} animate="animate" className="h-2 w-2 rounded-full bg-neon-blue"></motion.div>
                <motion.div variants={dotVariants} animate="animate" transition={{ delay: 0.15 }} className="h-2 w-2 rounded-full bg-neon-blue/80"></motion.div>
                <motion.div variants={dotVariants} animate="animate" transition={{ delay: 0.3 }} className="h-2 w-2 rounded-full bg-neon-blue/60"></motion.div>
              </div>
            </div>
          </motion.div>
        )}
        
        <div ref={messagesEndRef} className="h-1" />
      </div>
      
      <div className="border-t p-2 md:p-4">
        <div className="flex flex-col md:flex-row gap-2">
          <div className="relative flex-1">
            <Input
              className="flex-1 pr-12 rounded-xl"
              placeholder="Type your message..."
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && !isLoading && handleSendMessage()}
              aria-label="Message input"
              neon
              disabled={isLoading}
            />
            <div className="absolute right-2 top-1/2 transform -translate-y-1/2 flex gap-1">
              <button
                onClick={handleFileSelect}
                className="text-gray-400 hover:text-neon-blue p-1 rounded-full transition-colors"
                aria-label="Upload file"
                disabled={isLoading}
              >
                <PlusCircle className="h-4 w-4" />
              </button>
              
              {enableVoiceInput && (
                <button
                  onClick={toggleVoiceRecording}
                  className={`p-1 rounded-full transition-colors ${
                    isRecording 
                    ? 'text-red-500 animate-pulse' 
                    : 'text-gray-400 hover:text-neon-blue'
                  }`}
                  aria-label={isRecording ? "Stop recording" : "Start voice recording"}
                  disabled={isLoading}
                >
                  <Mic className="h-4 w-4" />
                </button>
              )}
            </div>
          </div>
          
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            className="hidden"
            accept=".pdf,.doc,.docx,.mp4,.txt,image/*"
          />
          
          <Button
            onClick={handleSendMessage}
            variant="neon"
            className="accessibility-focus md:h-10 rounded-xl relative overflow-hidden"
            disabled={inputValue.trim() === '' || isLoading}
            aria-label="Send message"
            withAnimation
          >
            <span className="relative z-10 flex items-center justify-center">
              <Send className="h-4 w-4 mr-2" />
              <span className="font-medium">Send</span>
            </span>
            
            {/* Animated background effect for the button */}
            <motion.div 
              className="absolute inset-0 bg-neon-blue/10 z-0"
              animate={{
                backgroundPosition: ['0% 50%', '100% 50%', '0% 50%'],
              }}
              transition={{
                duration: 3,
                ease: "easeInOut",
                repeat: Infinity,
                repeatType: "loop"
              }}
              style={{
                backgroundSize: '200% 200%',
                backgroundImage: 'linear-gradient(90deg, rgba(0,191,255,0.1) 0%, rgba(0,191,255,0.2) 50%, rgba(0,191,255,0.1) 100%)'
              }}
            />
          </Button>
        </div>
      </div>
    </div>
  );
} 