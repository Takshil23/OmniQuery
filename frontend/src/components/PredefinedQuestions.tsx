"use client";

import React from 'react';
import { motion } from 'framer-motion';
import { Sparkles } from 'lucide-react';

interface PredefinedQuestionsProps {
  onSelectQuestion: (question: string) => void;
}

export function PredefinedQuestions({ onSelectQuestion }: PredefinedQuestionsProps) {
  const questions = [
    "What is OmniQuery capable of?",
    "How can I analyze a document with AI?",
    "Generate a study plan for machine learning",
    "Write a professional email for me",
    "Summarize an article for me",
    "How do I enable accessibility features?",
    "Compare different AI models available"
  ];

  return (
    <div className="w-full">
      <div className="mb-3 flex items-center gap-2">
        <Sparkles className="h-4 w-4 text-neon-blue" />
        <h3 className="text-sm font-medium">Try asking about...</h3>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
        {questions.map((question, index) => (
          <motion.button
            key={index}
            className="text-left p-3 rounded-lg text-sm border border-neon-blue/20 bg-black/20 hover:bg-black/40 hover:border-neon-blue/40 transition-colors"
            onClick={() => onSelectQuestion(question)}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ 
              duration: 0.2, 
              delay: index * 0.05,
              type: "spring",
              stiffness: 300,
              damping: 15
            }}
          >
            {question}
          </motion.button>
        ))}
      </div>
    </div>
  );
} 