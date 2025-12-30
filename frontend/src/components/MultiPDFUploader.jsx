import React, { useState, useRef, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion } from 'framer-motion';
import axios from 'axios';
import { useTheme } from '../contexts/ThemeContext';
import UploadAnimation from './UploadAnimation';

const MultiPDFUploader = ({ onProcessComplete }) => {
  const { isDarkMode } = useTheme();
  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState({});
  const [processedFiles, setProcessedFiles] = useState([]);
  const [errors, setErrors] = useState({});

  // Handle file drop
  const onDrop = useCallback((acceptedFiles) => {
    // Filter PDF files
    const pdfFiles = acceptedFiles.filter(file => 
      file.type === 'application/pdf' && file.size <= 50 * 1024 * 1024 // 50MB limit
    );
    
    // Check for non-PDF files
    if (pdfFiles.length < acceptedFiles.length) {
      setErrors({
        ...errors,
        format: 'Some files were rejected. Please upload only PDF files under 50MB.'
      });
    }
    
    // Add new files to existing files
    setFiles(prevFiles => {
      // Create a map of existing filenames to avoid duplicates
      const existingFilenames = new Map(prevFiles.map(f => [f.name, f]));
      
      // Add new files that don't exist yet
      pdfFiles.forEach(file => {
        if (!existingFilenames.has(file.name)) {
          existingFilenames.set(file.name, file);
        }
      });
      
      return Array.from(existingFilenames.values());
    });
  }, [errors]);

  // Configure dropzone
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxSize: 50 * 1024 * 1024 // 50MB
  });

  // Remove a file from the list
  const removeFile = (filename) => {
    setFiles(files.filter(file => file.name !== filename));
    
    // Also remove from progress and errors if exists
    const newProgress = { ...uploadProgress };
    delete newProgress[filename];
    setUploadProgress(newProgress);
    
    const newErrors = { ...errors };
    delete newErrors[filename];
    setErrors(newErrors);
  };

  // Upload and process the files
  const processFiles = async () => {
    if (files.length === 0 || uploading) return;
    
    setUploading(true);
    setErrors({});
    
    // Initialize progress for each file
    const initialProgress = {};
    files.forEach(file => {
      initialProgress[file.name] = 0;
    });
    setUploadProgress(initialProgress);
    
    try {
      const formData = new FormData();
      files.forEach(file => {
        formData.append('files', file);
      });
      
      // Upload progress simulation (since actual upload progress might not be available)
      const progressInterval = setInterval(() => {
        setUploadProgress(prev => {
          const newProgress = { ...prev };
          let allComplete = true;
          
          Object.keys(newProgress).forEach(filename => {
            if (newProgress[filename] < 90) {
              // Increment progress by a random amount between 5-15%
              newProgress[filename] += Math.floor(Math.random() * 10) + 5;
              if (newProgress[filename] > 90) newProgress[filename] = 90;
              allComplete = false;
            }
          });
          
          // If all files have reached 90%, clear the interval
          if (allComplete) {
            clearInterval(progressInterval);
          }
          
          return newProgress;
        });
      }, 500);
      
      // Make API call to process PDFs
      const response = await axios.post('/api/files/process-multiple-pdfs/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      });
      
      // Set all progress to 100% when complete
      clearInterval(progressInterval);
      const completeProgress = {};
      files.forEach(file => {
        completeProgress[file.name] = 100;
      });
      setUploadProgress(completeProgress);
      
      // Set processed files
      setProcessedFiles(response.data.documents);
      
      // Call the callback with the processed files
      if (onProcessComplete) {
        onProcessComplete(response.data.documents);
      }
    } catch (error) {
      console.error('Error processing PDFs:', error);
      setErrors({
        ...errors,
        upload: error.response?.data?.detail || 'Error processing PDFs. Please try again.'
      });
    } finally {
      setUploading(false);
    }
  };

  // Start a chat with the processed documents
  const startChat = () => {
    if (processedFiles.length > 0 && onProcessComplete) {
      onProcessComplete(processedFiles, 'chat');
    }
  };

  // Create a summary of the processed documents
  const summarizeDocuments = () => {
    if (processedFiles.length > 0 && onProcessComplete) {
      onProcessComplete(processedFiles, 'summarize');
    }
  };

  // Animation variants
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { 
      opacity: 1,
      transition: { 
        staggerChildren: 0.1
      }
    }
  };
  
  const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    visible: { 
      y: 0, 
      opacity: 1,
      transition: { type: 'spring', stiffness: 300, damping: 24 }
    }
  };

  return (
    <div className={`w-full max-w-4xl mx-auto p-4 ${isDarkMode ? 'text-white' : 'text-gray-800'}`}>
      <h2 className={`text-2xl font-semibold mb-4 ${isDarkMode ? 'text-cyan-400' : 'text-blue-600'}`}
          style={{ 
            textShadow: isDarkMode ? '0 0 8px rgba(34, 211, 238, 0.6)' : 'none'
          }}>
        Upload Multiple PDFs
      </h2>
      
      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-all duration-300 ${
          isDragActive 
            ? isDarkMode 
              ? 'border-purple-400 bg-purple-900 bg-opacity-20' 
              : 'border-blue-400 bg-blue-50'
            : isDarkMode
              ? 'border-gray-600 hover:border-purple-400 hover:bg-purple-900 hover:bg-opacity-10'
              : 'border-gray-300 hover:border-blue-300 hover:bg-blue-50'
        }`}
        style={{
          boxShadow: isDarkMode && isDragActive ? '0 0 15px rgba(139, 92, 246, 0.5)' : 'none'
        }}
        aria-label="PDF upload area - drag and drop files here or click to select files"
      >
        <input {...getInputProps()} aria-label="Upload PDF files" />
        
        <div className="flex flex-col items-center justify-center py-4">
          <svg 
            className={`w-16 h-16 mb-4 ${
              isDarkMode ? 'text-purple-400' : 'text-blue-500'
            }`}
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24" 
            xmlns="http://www.w3.org/2000/svg"
            style={{
              filter: isDarkMode ? 'drop-shadow(0 0 8px rgba(139, 92, 246, 0.7))' : 'none'
            }}
          >
            <path 
              strokeLinecap="round" 
              strokeLinejoin="round" 
              strokeWidth={1.5} 
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" 
            />
          </svg>
          
          <p className="text-lg mb-2">
            {isDragActive 
              ? "Drop your PDF files here..." 
              : "Drag & drop PDF files here, or click to select files"}
          </p>
          <p className={`text-sm ${isDarkMode ? 'text-gray-400' : 'text-gray-500'}`}>
            Maximum file size: 50MB
          </p>
        </div>
      </div>
      
      {/* Error messages */}
      {Object.keys(errors).length > 0 && (
        <div className={`mt-4 p-3 rounded ${isDarkMode ? 'bg-red-900 bg-opacity-30 text-red-300' : 'bg-red-50 text-red-500'}`}>
          <ul className="list-disc pl-5">
            {Object.entries(errors).map(([key, error]) => (
              <li key={key}>{error}</li>
            ))}
          </ul>
        </div>
      )}
      
      {/* File list */}
      {files.length > 0 && (
        <motion.div 
          className="mt-6"
          variants={containerVariants}
          initial="hidden"
          animate="visible"
        >
          <h3 className="text-lg font-medium mb-3">Selected Files ({files.length})</h3>
          <ul className="space-y-3">
            {files.map((file) => (
              <motion.li 
                key={file.name}
                variants={itemVariants}
                className={`flex flex-col p-3 rounded-lg ${
                  isDarkMode ? 'bg-gray-800' : 'bg-gray-50'
                }`}
              >
                <div className="flex justify-between items-center">
                  <div className="flex items-center">
                    <svg 
                      className={`w-6 h-6 mr-2 ${
                        isDarkMode ? 'text-purple-400' : 'text-blue-500'
                      }`} 
                      fill="none" 
                      stroke="currentColor" 
                      viewBox="0 0 24 24" 
                      xmlns="http://www.w3.org/2000/svg"
                    >
                      <path 
                        strokeLinecap="round" 
                        strokeLinejoin="round" 
                        strokeWidth={2} 
                        d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" 
                      />
                    </svg>
                    <span className="truncate max-w-xs" title={file.name}>
                      {file.name}
                    </span>
                    <span className="ml-2 text-sm text-gray-500">
                      ({(file.size / (1024 * 1024)).toFixed(2)} MB)
                    </span>
                  </div>
                  {!uploading && uploadProgress[file.name] !== 100 && (
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        removeFile(file.name);
                      }}
                      className={`ml-2 p-1 rounded-full ${
                        isDarkMode 
                          ? 'text-gray-400 hover:text-red-400 hover:bg-red-900 hover:bg-opacity-30' 
                          : 'text-gray-500 hover:text-red-500 hover:bg-red-100'
                      }`}
                      aria-label={`Remove ${file.name}`}
                    >
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                      </svg>
                    </button>
                  )}
                </div>
                
                {/* Upload progress animation */}
                {uploadProgress[file.name] > 0 && (
                  <div className="mt-2">
                    <UploadAnimation 
                      progress={uploadProgress[file.name]} 
                      isDarkMode={isDarkMode} 
                    />
                  </div>
                )}
              </motion.li>
            ))}
          </ul>
          
          {/* Action buttons */}
          <div className="mt-6 flex flex-wrap gap-3">
            {!uploading && processedFiles.length === 0 && (
              <motion.button
                onClick={processFiles}
                className={`px-4 py-2 rounded-lg font-medium ${
                  isDarkMode 
                    ? 'bg-gradient-to-r from-purple-500 to-cyan-500 text-white hover:from-purple-600 hover:to-cyan-600' 
                    : 'bg-blue-600 text-white hover:bg-blue-700'
                }`}
                style={{
                  boxShadow: isDarkMode ? '0 0 15px rgba(139, 92, 246, 0.5)' : 'none'
                }}
                whileHover={{ scale: 1.03 }}
                whileTap={{ scale: 0.98 }}
                disabled={files.length === 0 || uploading}
                aria-label="Process files"
              >
                Process Files
              </motion.button>
            )}
            
            {uploading && (
              <p className={`px-4 py-2 rounded-lg ${isDarkMode ? 'bg-gray-800 text-cyan-400' : 'bg-gray-100 text-blue-600'}`}>
                Processing files...
              </p>
            )}
            
            {processedFiles.length > 0 && (
              <>
                <motion.button
                  onClick={startChat}
                  className={`px-4 py-2 rounded-lg font-medium ${
                    isDarkMode 
                      ? 'bg-gradient-to-r from-purple-500 to-pink-500 text-white hover:from-purple-600 hover:to-pink-600' 
                      : 'bg-purple-600 text-white hover:bg-purple-700'
                  }`}
                  style={{
                    boxShadow: isDarkMode ? '0 0 15px rgba(139, 92, 246, 0.5)' : 'none'
                  }}
                  whileHover={{ scale: 1.03 }}
                  whileTap={{ scale: 0.98 }}
                  aria-label="Start chat with processed documents"
                >
                  Start Chat
                </motion.button>
                
                <motion.button
                  onClick={summarizeDocuments}
                  className={`px-4 py-2 rounded-lg font-medium ${
                    isDarkMode 
                      ? 'bg-gradient-to-r from-cyan-500 to-green-500 text-white hover:from-cyan-600 hover:to-green-600' 
                      : 'bg-green-600 text-white hover:bg-green-700'
                  }`}
                  style={{
                    boxShadow: isDarkMode ? '0 0 15px rgba(34, 211, 238, 0.5)' : 'none'
                  }}
                  whileHover={{ scale: 1.03 }}
                  whileTap={{ scale: 0.98 }}
                  aria-label="Summarize processed documents"
                >
                  Summarize
                </motion.button>
                
                <motion.button
                  onClick={() => {
                    setFiles([]);
                    setProcessedFiles([]);
                    setUploadProgress({});
                  }}
                  className={`px-4 py-2 rounded-lg font-medium ${
                    isDarkMode 
                      ? 'bg-gray-700 text-gray-200 hover:bg-gray-600' 
                      : 'bg-gray-200 text-gray-800 hover:bg-gray-300'
                  }`}
                  whileHover={{ scale: 1.03 }}
                  whileTap={{ scale: 0.98 }}
                  aria-label="Upload new files"
                >
                  Upload New Files
                </motion.button>
              </>
            )}
          </div>
        </motion.div>
      )}
    </div>
  );
};

export default MultiPDFUploader; 