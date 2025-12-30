"use client";

import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, ChevronRight, UserPlus, LogIn, MessageSquare, FileUp, Brain, Settings, Layout, LayoutGrid, Volume2, VolumeX, Info } from 'lucide-react';
import { Button } from '@/components/ui/button';
import Image from 'next/image';
import Link from 'next/link';

interface OmniGuideModalProps {
  isOpen: boolean;
  onClose: () => void;
}

interface Section {
  id: string;
  title: string;
  icon: React.ReactNode;
  content: React.ReactNode;
  avatar: string;
}

// Define the guide steps/sections
const sections: Section[] = [
  {
    id: 'welcome',
    title: 'Welcome to OmniQuery',
    icon: <Info className="h-5 w-5" />,
    content: (
      <div>
        <h2 className="text-2xl font-bold mb-4">Welcome to OmniQuery!</h2>
        <p className="mb-4">
          OmniQuery is your AI-powered assistant for seamless interactions. Explore this guide to learn about all the features.
        </p>
        <Image
          src="/omni-avatar-happy.png"
          alt="OmniQuery Assistant Happy"
          width={200}
          height={200}
          className="mx-auto my-8"
        />
        <p className="text-sm opacity-80 mt-6">
          Navigate through this guide using the sidebar or the next/previous buttons below.
        </p>
      </div>
    ),
    avatar: '/omni-avatar-happy.png'
  },
  {
    id: 'signup',
    title: 'Creating an Account',
    icon: <UserPlus className="h-6 w-6 text-neon-blue" />,
    content: (
      <>
        <h2 className="text-2xl font-bold mb-4">Creating Your Account</h2>
        <div className="space-y-6">
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Step 1: Sign Up</h3>
            <p className="mb-2">Click the "Sign Up" button at the top right of the home page to create a new account.</p>
            <p className="mb-2">You can sign up using:</p>
            <ul className="list-disc list-inside space-y-1 text-gray-300">
              <li>Email and password</li>
              <li>Google account</li>
              <li>GitHub account</li>
            </ul>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Step 2: Verify Your Email</h3>
            <p className="mb-2">Check your inbox for a verification email and click the link to activate your account.</p>
            <p className="text-yellow-400 text-sm">Note: If you don't see the email, check your spam folder.</p>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Step 3: Complete Your Profile</h3>
            <p>Add a profile picture and set your preferences to personalize your experience.</p>
          </div>
        </div>
        
        <div className="mt-6">
          <Button variant="neon" size="lg" className="w-full" asChild>
            <Link href="/auth/register">
              Sign Up Now
            </Link>
          </Button>
        </div>
      </>
    ),
    avatar: '/omni-avatar.png'
  },
  {
    id: 'login',
    title: 'Logging In',
    icon: <LogIn className="h-6 w-6 text-neon-blue" />,
    content: (
      <>
        <h2 className="text-2xl font-bold mb-4">Logging Into Your Account</h2>
        <div className="space-y-6">
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Regular Login</h3>
            <p className="mb-2">Click the "Login" button at the top right of the home page.</p>
            <p className="mb-2">Enter your email and password, then click "Sign In".</p>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Social Login</h3>
            <p className="mb-2">You can also log in using the same social account you used during registration:</p>
            <ul className="space-y-2">
              <li className="flex items-center gap-2">
                <div className="h-8 w-8 rounded-full bg-white flex items-center justify-center">
                  <span className="text-lg">G</span>
                </div>
                <span>Continue with Google</span>
              </li>
              <li className="flex items-center gap-2">
                <div className="h-8 w-8 rounded-full bg-gray-800 flex items-center justify-center">
                  <span className="text-lg">GH</span>
                </div>
                <span>Continue with GitHub</span>
              </li>
            </ul>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Password Recovery</h3>
            <p>If you forgot your password, click "Forgot Password?" on the login page and follow the instructions sent to your email.</p>
          </div>
        </div>
        
        <div className="mt-6">
          <Button variant="neon" size="lg" className="w-full" asChild>
            <Link href="/login">
              Login Now
            </Link>
          </Button>
        </div>
      </>
    ),
    avatar: '/omni-avatar.png'
  },
  {
    id: 'chat',
    title: 'Using Chat',
    icon: <MessageSquare className="h-6 w-6 text-neon-blue" />,
    content: (
      <>
        <h2 className="text-2xl font-bold mb-4">Using OmniQuery AI Chat</h2>
        <div className="space-y-6">
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Starting a Conversation</h3>
            <p className="mb-2">Navigate to the Chat tab after logging in.</p>
            <p className="mb-2">Type your question in the input box at the bottom and press Enter.</p>
            <p>The AI will respond with relevant information in seconds.</p>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Example Questions</h3>
            <div className="space-y-2 text-gray-300">
              <div className="p-2 bg-gray-800/50 rounded text-sm">"Can you explain quantum computing in simple terms?"</div>
              <div className="p-2 bg-gray-800/50 rounded text-sm">"Write a professional email requesting a meeting with a client."</div>
              <div className="p-2 bg-gray-800/50 rounded text-sm">"What are the best practices for data security in 2025?"</div>
            </div>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Advanced Features</h3>
            <ul className="list-disc list-inside space-y-1 text-gray-300">
              <li>Multiple conversations - Create separate chat sessions for different topics</li>
              <li>Message history - Access previous conversations anytime</li>
              <li>Voice input - Speak instead of typing (click microphone icon)</li>
              <li>Text-to-speech - Have responses read aloud to you</li>
            </ul>
          </div>
        </div>
      </>
    ),
    avatar: '/omni-avatar.png'
  },
  {
    id: 'documents',
    title: 'Document Analysis',
    icon: <FileUp className="h-6 w-6 text-neon-blue" />,
    content: (
      <>
        <h2 className="text-2xl font-bold mb-4">Document Analysis with OmniQuery</h2>
        <div className="space-y-6">
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Uploading Documents</h3>
            <p className="mb-2">In the chat interface, click the "Upload" button (paper clip icon).</p>
            <p className="mb-2">Select the document you want to analyze (PDF, DOCX, TXT, etc.).</p>
            <p>Wait for the document to be processed - larger files may take a moment.</p>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Asking Questions About Documents</h3>
            <p className="mb-2">Once your document is uploaded, you can ask specific questions about it:</p>
            <div className="space-y-2 text-gray-300">
              <div className="p-2 bg-gray-800/50 rounded text-sm">"Summarize the main points in this document."</div>
              <div className="p-2 bg-gray-800/50 rounded text-sm">"What does section 3 say about data privacy?"</div>
              <div className="p-2 bg-gray-800/50 rounded text-sm">"Extract all the statistics from this report."</div>
            </div>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Supported File Types</h3>
            <div className="grid grid-cols-2 gap-2">
              <div className="flex items-center gap-1">
                <span className="text-neon-blue">PDF</span>
                <span className="text-xs text-gray-400">(Adobe PDF)</span>
              </div>
              <div className="flex items-center gap-1">
                <span className="text-neon-blue">DOCX</span>
                <span className="text-xs text-gray-400">(Word)</span>
              </div>
              <div className="flex items-center gap-1">
                <span className="text-neon-blue">TXT</span>
                <span className="text-xs text-gray-400">(Text files)</span>
              </div>
              <div className="flex items-center gap-1">
                <span className="text-neon-blue">CSV</span>
                <span className="text-xs text-gray-400">(Spreadsheets)</span>
              </div>
              <div className="flex items-center gap-1">
                <span className="text-neon-blue">PPT/PPTX</span>
                <span className="text-xs text-gray-400">(Presentations)</span>
              </div>
              <div className="flex items-center gap-1">
                <span className="text-neon-blue">MP4, MP3</span>
                <span className="text-xs text-gray-400">(Media)</span>
              </div>
            </div>
          </div>
        </div>
      </>
    ),
    avatar: '/omni-avatar.png'
  },
  {
    id: 'ai-models',
    title: 'AI Models',
    icon: <Brain className="h-6 w-6 text-neon-blue" />,
    content: (
      <>
        <h2 className="text-2xl font-bold mb-4">Available AI Models</h2>
        <p className="mb-4">OmniQuery gives you access to multiple AI models, each with unique strengths:</p>
        
        <div className="space-y-4">
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <div className="flex justify-between items-center mb-2">
              <h3 className="text-lg font-semibold text-neon-blue">Gemini Pro</h3>
              <span className="text-xs px-2 py-1 bg-green-500/20 text-green-400 rounded-full">Free</span>
            </div>
            <p className="mb-2 text-sm">Google's versatile model, excellent for general questions and creative tasks.</p>
            <div className="flex gap-2 text-xs">
              <span className="px-2 py-1 bg-gray-700 rounded-full">General Knowledge</span>
              <span className="px-2 py-1 bg-gray-700 rounded-full">Creative</span>
            </div>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <div className="flex justify-between items-center mb-2">
              <h3 className="text-lg font-semibold text-neon-blue">GPT-3.5 Turbo</h3>
              <span className="text-xs px-2 py-1 bg-blue-500/20 text-blue-400 rounded-full">Premium</span>
            </div>
            <p className="mb-2 text-sm">Fast and efficient model for most general tasks and code generation.</p>
            <div className="flex gap-2 text-xs">
              <span className="px-2 py-1 bg-gray-700 rounded-full">Fast</span>
              <span className="px-2 py-1 bg-gray-700 rounded-full">Code</span>
              <span className="px-2 py-1 bg-gray-700 rounded-full">All-Purpose</span>
            </div>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <div className="flex justify-between items-center mb-2">
              <h3 className="text-lg font-semibold text-neon-blue">Claude 3 Sonnet</h3>
              <span className="text-xs px-2 py-1 bg-blue-500/20 text-blue-400 rounded-full">Premium</span>
            </div>
            <p className="mb-2 text-sm">Excellent for detailed analysis and nuanced responses.</p>
            <div className="flex gap-2 text-xs">
              <span className="px-2 py-1 bg-gray-700 rounded-full">Analysis</span>
              <span className="px-2 py-1 bg-gray-700 rounded-full">Reasoning</span>
            </div>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <div className="flex justify-between items-center mb-2">
              <h3 className="text-lg font-semibold text-neon-blue">GPT-4o & Claude 3 Opus</h3>
              <span className="text-xs px-2 py-1 bg-purple-500/20 text-purple-400 rounded-full">Enterprise</span>
            </div>
            <p className="mb-2 text-sm">State-of-the-art models with the highest capabilities for complex tasks.</p>
            <div className="flex gap-2 text-xs">
              <span className="px-2 py-1 bg-gray-700 rounded-full">Advanced</span>
              <span className="px-2 py-1 bg-gray-700 rounded-full">Multimodal</span>
              <span className="px-2 py-1 bg-gray-700 rounded-full">Complex Tasks</span>
            </div>
          </div>
        </div>
        
        <div className="mt-6">
          <Button variant="outline" size="sm" className="w-full" asChild>
            <Link href="/pricing">
              View Pricing Plans
            </Link>
          </Button>
        </div>
      </>
    ),
    avatar: '/omni-avatar.png'
  },
  {
    id: 'settings',
    title: 'Settings & Accessibility',
    icon: <Settings className="h-6 w-6 text-neon-blue" />,
    content: (
      <>
        <h2 className="text-2xl font-bold mb-4">Settings & Accessibility Features</h2>
        <div className="space-y-6">
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Personalization</h3>
            <ul className="list-disc list-inside space-y-1 text-gray-300">
              <li>Theme Switching - Toggle between light and dark themes</li>
              <li>Text Size - Adjust font size for better readability</li>
              <li>Layout Density - Choose compact or comfortable layouts</li>
              <li>Custom Fonts - Select your preferred font style</li>
            </ul>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Accessibility Features</h3>
            <ul className="list-disc list-inside space-y-1 text-gray-300">
              <li>Screen Reader Support - Full compatibility with popular screen readers</li>
              <li>Voice Input - Speak your queries instead of typing</li>
              <li>Text-to-Speech - Have responses read aloud to you</li>
              <li>High Contrast Mode - Enhanced visibility for low vision users</li>
              <li>Keyboard Navigation - Full control without using a mouse</li>
            </ul>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Account & Security</h3>
            <ul className="list-disc list-inside space-y-1 text-gray-300">
              <li>Password Management - Update your password regularly</li>
              <li>Two-Factor Authentication - Add an extra layer of security</li>
              <li>Session Management - View and end active sessions</li>
              <li>Privacy Controls - Manage data sharing preferences</li>
            </ul>
          </div>
        </div>
      </>
    ),
    avatar: '/omni-avatar.png'
  },
  {
    id: 'dashboard',
    title: 'Dashboard Overview',
    icon: <LayoutGrid className="h-6 w-6 text-neon-blue" />,
    content: (
      <>
        <h2 className="text-2xl font-bold mb-4">Dashboard Overview</h2>
        <div className="mb-4 relative h-48 overflow-hidden rounded-lg">
          <div className="absolute inset-0 bg-gradient-to-r from-black to-blue-900 flex items-center justify-center">
            <span className="text-xl text-gray-400">Dashboard Preview</span>
          </div>
        </div>
        
        <div className="space-y-6">
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Dashboard Sections</h3>
            <ul className="list-disc list-inside space-y-1 text-gray-300">
              <li><span className="text-neon-blue">Recent Conversations</span> - Quick access to your latest chats</li>
              <li><span className="text-neon-blue">Uploaded Documents</span> - Browse and manage your documents</li>
              <li><span className="text-neon-blue">Usage Stats</span> - Track your API usage and limits</li>
              <li><span className="text-neon-blue">Saved Responses</span> - Access your bookmarked AI responses</li>
              <li><span className="text-neon-blue">Notifications</span> - System updates and important alerts</li>
            </ul>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Quick Actions</h3>
            <div className="grid grid-cols-2 gap-2">
              <Button variant="outline" size="sm">New Chat</Button>
              <Button variant="outline" size="sm">Upload Document</Button>
              <Button variant="outline" size="sm">Search History</Button>
              <Button variant="outline" size="sm">Account Settings</Button>
            </div>
          </div>
          
          <div className="border border-neon-blue/30 rounded-lg p-4 bg-black/30">
            <h3 className="text-lg font-semibold mb-2 text-neon-blue">Subscription Status</h3>
            <div className="p-2 bg-green-500/10 text-green-400 rounded-md flex items-center justify-between">
              <span>Free Tier</span>
              <Button variant="neon" size="sm">Upgrade</Button>
            </div>
            <div className="mt-2 space-y-1">
              <div className="flex justify-between text-sm">
                <span>Messages Used:</span>
                <span>45/100</span>
              </div>
              <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
                <div className="h-full bg-neon-blue w-[45%]"></div>
              </div>
            </div>
          </div>
        </div>
        
        <div className="mt-6">
          <Button variant="neon" size="lg" className="w-full" asChild>
            <Link href="/chat">
              Get Started Now
            </Link>
          </Button>
        </div>
      </>
    ),
    avatar: '/omni-avatar.png'
  }
];

const OmniGuideModal: React.FC<OmniGuideModalProps> = ({ isOpen, onClose }) => {
  const [currentAvatar, setCurrentAvatar] = useState('/omni-avatar.png');
  const [isNarratorEnabled, setIsNarratorEnabled] = useState(false);
  const [currentSection, setCurrentSection] = useState(0);
  const narrationRef = useRef<SpeechSynthesisUtterance | null>(null);
  const speechSynthesisRef = useRef<SpeechSynthesis | null>(null);
  
  const avatarExpressions = [
    '/omni-avatar.png',
    '/omni-avatar-happy.png',
    '/omni-avatar-thinking.png',
    '/omni-avatar-surprised.png'
  ];
  
  useEffect(() => {
    // Cycle through avatars every 8 seconds
    const avatarInterval = setInterval(() => {
      setCurrentAvatar(prev => {
        const currentIndex = avatarExpressions.indexOf(prev);
        const nextIndex = (currentIndex + 1) % avatarExpressions.length;
        return avatarExpressions[nextIndex];
      });
    }, 8000);

    // Initialize speech synthesis
    if (typeof window !== 'undefined') {
      speechSynthesisRef.current = window.speechSynthesis;
    }

    return () => {
      clearInterval(avatarInterval);
      if (narrationRef.current && speechSynthesisRef.current) {
        speechSynthesisRef.current.cancel();
      }
    };
  }, []);

  useEffect(() => {
    // Update avatar based on section
    if (sections[currentSection]) {
      setCurrentAvatar(sections[currentSection].avatar);
    }

    // Handle narration if enabled
    if (isNarratorEnabled && speechSynthesisRef.current) {
      // Cancel any ongoing speech
      speechSynthesisRef.current.cancel();
      
      // Create a new utterance
      const utterance = new SpeechSynthesisUtterance(
        `${sections[currentSection].title}. ${sections[currentSection].content}`
      );
      utterance.rate = 1;
      utterance.pitch = 1;
      
      // Store reference to utterance
      narrationRef.current = utterance;
      
      // Speak the text
      speechSynthesisRef.current.speak(utterance);
    }
  }, [currentSection, isNarratorEnabled]);

  const handleNextSection = () => {
    setCurrentSection(prev => (prev < sections.length - 1 ? prev + 1 : prev));
  };

  const handlePrevSection = () => {
    setCurrentSection(prev => (prev > 0 ? prev - 1 : prev));
  };

  const toggleNarrator = () => {
    setIsNarratorEnabled(prev => !prev);
  };

  if (!isOpen) return null;

  const sectionIcons = [
    <Info key="info" className="h-6 w-6" />,
    <MessageSquare className="h-6 w-6" key="chat" />,
    <FileUp key="upload" className="h-6 w-6" />,
    <Brain className="h-6 w-6" key="brain" />,
    <LayoutGrid key="calendar" className="h-6 w-6" />,
    <Settings key="settings" className="h-6 w-6" />,
    <Layout key="theme" className="h-6 w-6" />
  ];

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
      <div className="bg-white dark:bg-gray-900 rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden flex flex-col">
        {/* Header */}
        <div className="flex justify-between items-center p-4 border-b border-gray-200 dark:border-gray-700">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">OmniQuery Guide</h2>
          <div className="flex space-x-2">
            <button
              onClick={toggleNarrator}
              className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800"
              aria-label={isNarratorEnabled ? "Disable narrator" : "Enable narrator"}
            >
              {isNarratorEnabled ? <Volume2 className="h-5 w-5" /> : <VolumeX className="h-5 w-5" />}
            </button>
            <button
              onClick={onClose}
              className="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800"
              aria-label="Close guide"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        </div>
        
        {/* Content */}
        <div className="flex flex-col md:flex-row flex-1 overflow-hidden">
          {/* Avatar Section */}
          <div className="md:w-1/2 p-6 flex items-center justify-center bg-gradient-to-br from-blue-50 to-purple-50 dark:from-gray-800 dark:to-gray-900">
            <div className="relative w-80 h-80 transform transition-all duration-500 hover:scale-105">
              {/* Using next/image for optimized loading */}
              <Image
                src={currentAvatar}
                alt="OmniQuery Assistant"
                fill
                style={{ objectFit: 'contain' }}
                priority
                className="transition-opacity duration-300"
              />
            </div>
          </div>
          
          {/* Guide Content */}
          <div className="md:w-1/2 p-6 overflow-y-auto">
            <div className="mb-8">
              <div className="flex items-center mb-4">
                {sectionIcons[currentSection]}
                <h3 className="text-xl font-semibold ml-2">{sections[currentSection].title}</h3>
              </div>
              <p className="text-gray-700 dark:text-gray-300 text-lg leading-relaxed">
                {sections[currentSection].content}
              </p>
            </div>
            
            {/* Section Navigation */}
            <div className="mt-4">
              <div className="flex justify-between items-center">
                <button
                  onClick={handlePrevSection}
                  disabled={currentSection === 0}
                  className={`px-4 py-2 rounded-md ${
                    currentSection === 0
                      ? 'bg-gray-200 text-gray-500 cursor-not-allowed dark:bg-gray-700'
                      : 'bg-blue-600 text-white hover:bg-blue-700'
                  }`}
                >
                  Previous
                </button>
                <div className="text-center text-sm text-gray-500">
                  {currentSection + 1} of {sections.length}
                </div>
                <button
                  onClick={handleNextSection}
                  disabled={currentSection === sections.length - 1}
                  className={`px-4 py-2 rounded-md ${
                    currentSection === sections.length - 1
                      ? 'bg-gray-200 text-gray-500 cursor-not-allowed dark:bg-gray-700'
                      : 'bg-blue-600 text-white hover:bg-blue-700'
                  }`}
                >
                  Next
                </button>
              </div>
              
              {/* Section Indicators */}
              <div className="flex justify-center mt-4 space-x-1">
                {sections.map((_, index) => (
                  <button
                    key={index}
                    onClick={() => setCurrentSection(index)}
                    className={`w-2 h-2 rounded-full ${
                      currentSection === index ? 'bg-blue-600' : 'bg-gray-300 dark:bg-gray-700'
                    }`}
                    aria-label={`Go to section ${index + 1}`}
                  />
                ))}
              </div>
            </div>
          </div>
        </div>
        
        {/* Footer */}
        <div className="p-4 border-t border-gray-200 dark:border-gray-700 text-center text-sm text-gray-500 dark:text-gray-400">
          <p>Press ESC key to close or use the X button. Toggle narrator with the speaker icon.</p>
        </div>
      </div>
    </div>
  );
};

export default OmniGuideModal; 