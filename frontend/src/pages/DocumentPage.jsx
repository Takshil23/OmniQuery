import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { useTheme } from '../contexts/ThemeContext';
import MultiPDFUploader from '../components/MultiPDFUploader';
import axios from 'axios';

const DocumentPage = () => {
  const { isDarkMode } = useTheme();
  const [processedDocuments, setProcessedDocuments] = useState([]);
  const [processingMode, setProcessingMode] = useState(null); // 'chat' or 'summarize'
  const [summary, setSummary] = useState('');
  const [loading, setLoading] = useState(false);

  // Handle when processing is complete
  const handleProcessComplete = async (documents, mode) => {
    setProcessedDocuments(documents);
    
    if (mode) {
      setProcessingMode(mode);
      
      // If summarize mode, request a summary
      if (mode === 'summarize') {
        await generateSummary(documents);
      }
    }
  };

  // Generate a summary of the documents
  const generateSummary = async (documents) => {
    setLoading(true);
    
    try {
      // Extract the content from all documents
      const allContent = documents.map(doc => doc.content).join('\n\n');
      
      // Make API call to generate summary
      const response = await axios.post('/api/ai/summarize', {
        text: allContent,
        max_length: 1500 // Adjust as needed
      });
      
      setSummary(response.data.summary);
    } catch (error) {
      console.error('Error generating summary:', error);
      setSummary('Error generating summary. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  // Animation variants
  const pageVariants = {
    initial: { opacity: 0 },
    animate: { opacity: 1, transition: { duration: 0.5 } },
    exit: { opacity: 0, transition: { duration: 0.3 } }
  };

  const contentVariants = {
    initial: { y: 20, opacity: 0 },
    animate: { y: 0, opacity: 1, transition: { delay: 0.2, duration: 0.5 } }
  };

  return (
    <motion.div
      className={`min-h-screen pb-20 ${isDarkMode ? 'bg-gray-900 text-white' : 'bg-gray-50 text-gray-900'}`}
      variants={pageVariants}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      <div className="container mx-auto px-4 py-8">
        <motion.h1 
          className={`text-3xl font-bold mb-8 ${isDarkMode ? 'text-cyan-400' : 'text-blue-700'}`}
          style={{ 
            textShadow: isDarkMode ? '0 0 10px rgba(34, 211, 238, 0.6)' : 'none'
          }}
          variants={contentVariants}
        >
          Document Processing
        </motion.h1>
        
        {/* Show uploader if no documents processed yet or if not in a specific mode */}
        {(processedDocuments.length === 0 || !processingMode) && (
          <motion.div variants={contentVariants}>
            <MultiPDFUploader onProcessComplete={handleProcessComplete} />
          </motion.div>
        )}
        
        {/* Show processed documents */}
        {processedDocuments.length > 0 && processingMode === 'chat' && (
          <motion.div
            className={`p-6 rounded-lg shadow-lg ${isDarkMode ? 'bg-gray-800' : 'bg-white'}`}
            variants={contentVariants}
          >
            <h2 className={`text-2xl font-semibold mb-4 ${isDarkMode ? 'text-purple-400' : 'text-purple-600'}`}>
              Chat with Your Documents
            </h2>
            <p className="mb-6">
              You can now chat with your processed documents using our AI. Ask questions about the content and get intelligent answers.
            </p>
            
            {/* This would connect to your chat component */}
            <div className={`p-4 rounded-lg ${isDarkMode ? 'bg-gray-700' : 'bg-gray-100'}`}>
              <p className="text-center">Chat functionality will be integrated here.</p>
              <div className="mt-4">
                <button
                  onClick={() => {
                    setProcessingMode(null);
                  }}
                  className={`px-4 py-2 rounded-lg font-medium ${
                    isDarkMode ? 'bg-gray-600 hover:bg-gray-500' : 'bg-gray-300 hover:bg-gray-400'
                  }`}
                >
                  Back to Document Upload
                </button>
              </div>
            </div>
          </motion.div>
        )}
        
        {/* Show summary */}
        {processedDocuments.length > 0 && processingMode === 'summarize' && (
          <motion.div
            className={`p-6 rounded-lg shadow-lg ${isDarkMode ? 'bg-gray-800' : 'bg-white'}`}
            variants={contentVariants}
          >
            <h2 className={`text-2xl font-semibold mb-4 ${isDarkMode ? 'text-green-400' : 'text-green-600'}`}>
              Document Summary
            </h2>
            
            {loading ? (
              <div className="flex justify-center items-center py-12">
                <div className={`animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 ${
                  isDarkMode ? 'border-cyan-400' : 'border-green-600'
                }`}></div>
                <span className="ml-3">Generating summary...</span>
              </div>
            ) : (
              <>
                <div className={`p-4 rounded-lg ${isDarkMode ? 'bg-gray-700' : 'bg-gray-100'} mb-6`}>
                  <h3 className="font-medium mb-2">Files Processed:</h3>
                  <ul className="list-disc pl-5">
                    {processedDocuments.map((doc, index) => (
                      <li key={index}>
                        {doc.filename} ({(doc.size / 1024).toFixed(2)} KB)
                      </li>
                    ))}
                  </ul>
                </div>
                
                <div className={`p-4 rounded-lg ${isDarkMode ? 'bg-gray-700' : 'bg-gray-100'} mb-6`}>
                  <h3 className="font-medium mb-2">Summary:</h3>
                  <p className={`whitespace-pre-line ${isDarkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                    {summary || "No summary available. Try processing the documents again."}
                  </p>
                </div>
                
                <div className="mt-4">
                  <button
                    onClick={() => {
                      setProcessingMode(null);
                    }}
                    className={`px-4 py-2 rounded-lg font-medium ${
                      isDarkMode ? 'bg-gray-600 hover:bg-gray-500' : 'bg-gray-300 hover:bg-gray-400'
                    }`}
                  >
                    Back to Document Upload
                  </button>
                </div>
              </>
            )}
          </motion.div>
        )}
      </div>
    </motion.div>
  );
};

export default DocumentPage; 