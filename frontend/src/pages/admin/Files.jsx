import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  FileText, 
  Trash2, 
  Search, 
  Filter, 
  FileImage, 
  FileAudio,
  File as FileIcon,
  RefreshCw,
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  FileCode
} from 'lucide-react';
import AdminLayout from '../../components/admin/AdminLayout';
import { getFiles, deleteFile } from '../../services/admin';

// Helper to get appropriate icon based on file type
const getFileIcon = (fileName) => {
  const extension = fileName.split('.').pop().toLowerCase();
  
  // Images
  if (['jpg', 'jpeg', 'png', 'gif', 'svg', 'webp'].includes(extension)) {
    return <FileImage className="h-5 w-5" />;
  }
  
  // Audio
  if (['mp3', 'wav', 'ogg', 'flac'].includes(extension)) {
    return <FileAudio className="h-5 w-5" />;
  }
  
  // PDF
  if (extension === 'pdf') {
    return <FileIcon className="h-5 w-5" />;
  }
  
  // Code files
  if (['js', 'jsx', 'ts', 'tsx', 'py', 'html', 'css', 'json'].includes(extension)) {
    return <FileCode className="h-5 w-5" />;
  }
  
  // Text
  if (['txt', 'md', 'rtf', 'doc', 'docx'].includes(extension)) {
    return <FileText className="h-5 w-5" />;
  }
  
  // Default
  return <FileIcon className="h-5 w-5" />;
};

// Format file size in a human-readable way
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

const FileRow = ({ file, onDelete, refreshFiles }) => {
  const [isDeleting, setIsDeleting] = useState(false);
  const [showConfirm, setShowConfirm] = useState(false);
  
  const handleDeleteClick = () => {
    setShowConfirm(true);
  };
  
  const confirmDelete = async () => {
    try {
      setIsDeleting(true);
      await deleteFile(file.id);
      setIsDeleting(false);
      setShowConfirm(false);
      refreshFiles();
    } catch (error) {
      console.error('Error deleting file:', error);
      setIsDeleting(false);
      setShowConfirm(false);
    }
  };
  
  const cancelDelete = () => {
    setShowConfirm(false);
  };
  
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };
  
  return (
    <motion.tr 
      layout
      className="border-b border-gray-700 hover:bg-gray-800/50 transition-colors"
    >
      <td className="py-3 pl-6">
        <div className="flex items-center">
          <div className="p-2 rounded-full bg-gray-700 text-gray-300 mr-3">
            {getFileIcon(file.filename)}
          </div>
          <div>
            <div className="text-white">{file.filename}</div>
            <div className="text-xs text-gray-400">Uploaded by {file.user_name || 'Unknown'}</div>
          </div>
        </div>
      </td>
      <td className="py-3 px-4 text-gray-400">{formatFileSize(file.size)}</td>
      <td className="py-3 px-4 text-gray-400">{formatDate(file.uploaded_at)}</td>
      <td className="py-3 pr-6">
        {showConfirm ? (
          <div className="flex items-center justify-end space-x-2">
            <button
              onClick={cancelDelete}
              className="px-2 py-1 bg-gray-700 text-white text-xs rounded hover:bg-gray-600 transition-colors"
            >
              Cancel
            </button>
            <button
              onClick={confirmDelete}
              disabled={isDeleting}
              className={`px-2 py-1 bg-red-600 text-white text-xs rounded hover:bg-red-700 transition-colors flex items-center ${isDeleting ? 'opacity-50 cursor-not-allowed' : ''}`}
            >
              {isDeleting ? (
                <>
                  <RefreshCw className="h-3 w-3 mr-1 animate-spin" />
                  Deleting...
                </>
              ) : (
                'Confirm'
              )}
            </button>
          </div>
        ) : (
          <button
            onClick={handleDeleteClick}
            className="p-1 text-gray-400 hover:text-red-500 transition-colors"
            title="Delete file"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        )}
      </td>
    </motion.tr>
  );
};

const Files = () => {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [fileTypeFilter, setFileTypeFilter] = useState('all');
  
  // Pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [itemsPerPage] = useState(10);
  
  // Sorting
  const [sortField, setSortField] = useState('uploaded_at');
  const [sortDirection, setSortDirection] = useState('desc');
  
  useEffect(() => {
    fetchFiles();
  }, []);
  
  const fetchFiles = async () => {
    try {
      setLoading(true);
      const data = await getFiles();
      setFiles(data);
      setError(null);
    } catch (err) {
      console.error('Error fetching files:', err);
      setError('Failed to load files. Please try again.');
    } finally {
      setLoading(false);
    }
  };
  
  // Get file extension for filtering
  const getFileType = (filename) => {
    const extension = filename.split('.').pop().toLowerCase();
    
    if (['jpg', 'jpeg', 'png', 'gif', 'svg', 'webp'].includes(extension)) {
      return 'image';
    }
    
    if (['mp3', 'wav', 'ogg', 'flac'].includes(extension)) {
      return 'audio';
    }
    
    if (extension === 'pdf') {
      return 'pdf';
    }
    
    if (['txt', 'md', 'rtf', 'doc', 'docx'].includes(extension)) {
      return 'document';
    }
    
    return 'other';
  };
  
  // Filter files based on search term and file type
  const filteredFiles = files.filter(file => {
    const matchesSearch = file.filename.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesType = fileTypeFilter === 'all' || getFileType(file.filename) === fileTypeFilter;
    
    return matchesSearch && matchesType;
  });
  
  // Sort files
  const sortedFiles = [...filteredFiles].sort((a, b) => {
    let valueA, valueB;
    
    if (sortField === 'filename') {
      valueA = a.filename.toLowerCase();
      valueB = b.filename.toLowerCase();
    } else if (sortField === 'size') {
      valueA = a.size;
      valueB = b.size;
    } else if (sortField === 'uploaded_at') {
      valueA = new Date(a.uploaded_at).getTime();
      valueB = new Date(b.uploaded_at).getTime();
    }
    
    const direction = sortDirection === 'asc' ? 1 : -1;
    
    if (valueA < valueB) return -1 * direction;
    if (valueA > valueB) return 1 * direction;
    return 0;
  });
  
  // Get current files for pagination
  const indexOfLastFile = currentPage * itemsPerPage;
  const indexOfFirstFile = indexOfLastFile - itemsPerPage;
  const currentFiles = sortedFiles.slice(indexOfFirstFile, indexOfLastFile);
  
  // Change page
  const paginate = (pageNumber) => setCurrentPage(pageNumber);
  
  // Handle sort
  const handleSort = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc');
    } else {
      setSortField(field);
      setSortDirection('asc');
    }
  };
  
  const totalPages = Math.ceil(filteredFiles.length / itemsPerPage);
  
  return (
    <AdminLayout>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white">File Management</h1>
        <p className="text-gray-400 mt-1">View and manage uploaded files</p>
      </div>
      
      {/* Filters and Search */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6">
        <div className="flex flex-wrap gap-2 mb-4 md:mb-0">
          <button
            onClick={() => setFileTypeFilter('all')}
            className={`px-3 py-1.5 text-sm rounded-full flex items-center transition-colors ${
              fileTypeFilter === 'all' 
                ? 'bg-gray-700 text-white' 
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            <FileIcon className="h-4 w-4 mr-1" />
            All Files
          </button>
          <button
            onClick={() => setFileTypeFilter('image')}
            className={`px-3 py-1.5 text-sm rounded-full flex items-center transition-colors ${
              fileTypeFilter === 'image' 
                ? 'bg-gray-700 text-white' 
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            <FileImage className="h-4 w-4 mr-1" />
            Images
          </button>
          <button
            onClick={() => setFileTypeFilter('document')}
            className={`px-3 py-1.5 text-sm rounded-full flex items-center transition-colors ${
              fileTypeFilter === 'document' 
                ? 'bg-gray-700 text-white' 
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            <FileText className="h-4 w-4 mr-1" />
            Documents
          </button>
          <button
            onClick={() => setFileTypeFilter('pdf')}
            className={`px-3 py-1.5 text-sm rounded-full flex items-center transition-colors ${
              fileTypeFilter === 'pdf' 
                ? 'bg-gray-700 text-white' 
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            <FileIcon className="h-4 w-4 mr-1" />
            PDFs
          </button>
        </div>
        
        <div className="flex gap-2">
          <div className="bg-gray-800 rounded-lg p-1 flex items-center">
            <div className="px-3">
              <Search className="h-4 w-4 text-gray-400" />
            </div>
            <input
              type="text"
              placeholder="Search files..."
              className="bg-transparent border-none focus:outline-none text-white px-2 py-1 text-sm w-36 md:w-auto"
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
            />
          </div>
          
          <button
            onClick={fetchFiles}
            className="bg-gray-800 rounded-lg p-2 text-gray-400 hover:text-white"
            title="Refresh"
          >
            <RefreshCw className="h-4 w-4" />
          </button>
        </div>
      </div>
      
      {/* Error Message */}
      {error && (
        <div className="bg-red-900/50 border border-red-500 text-red-200 px-4 py-3 rounded mb-6 flex items-start">
          <AlertCircle className="h-5 w-5 mr-2 mt-0.5 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}
      
      {/* Files Table */}
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500"></div>
        </div>
      ) : filteredFiles.length === 0 ? (
        <div className="bg-gray-800 rounded-lg p-8 text-center">
          <FileIcon className="h-12 w-12 text-gray-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-white mb-1">No files found</h3>
          <p className="text-gray-400">
            {searchTerm 
              ? `No files match "${searchTerm}"`
              : fileTypeFilter !== 'all' 
                ? `No ${fileTypeFilter} files found`
                : "There are no files in the system yet"
            }
          </p>
        </div>
      ) : (
        <>
          <div className="bg-gray-800 rounded-lg overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="bg-gray-900">
                    <th 
                      className="py-3 pl-6 text-left text-xs font-medium text-gray-400 uppercase tracking-wider cursor-pointer hover:text-white transition-colors"
                      onClick={() => handleSort('filename')}
                    >
                      <div className="flex items-center">
                        <span>Filename</span>
                        {sortField === 'filename' && (
                          <span className="ml-1">{sortDirection === 'asc' ? '↑' : '↓'}</span>
                        )}
                      </div>
                    </th>
                    <th 
                      className="py-3 px-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider cursor-pointer hover:text-white transition-colors"
                      onClick={() => handleSort('size')}
                    >
                      <div className="flex items-center">
                        <span>Size</span>
                        {sortField === 'size' && (
                          <span className="ml-1">{sortDirection === 'asc' ? '↑' : '↓'}</span>
                        )}
                      </div>
                    </th>
                    <th 
                      className="py-3 px-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider cursor-pointer hover:text-white transition-colors"
                      onClick={() => handleSort('uploaded_at')}
                    >
                      <div className="flex items-center">
                        <span>Uploaded</span>
                        {sortField === 'uploaded_at' && (
                          <span className="ml-1">{sortDirection === 'asc' ? '↑' : '↓'}</span>
                        )}
                      </div>
                    </th>
                    <th className="py-3 pr-6 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">
                      Actions
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {currentFiles.map(file => (
                    <FileRow 
                      key={file.id} 
                      file={file} 
                      refreshFiles={fetchFiles}
                    />
                  ))}
                </tbody>
              </table>
            </div>
          </div>
          
          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex justify-between items-center mt-4">
              <div className="text-sm text-gray-400">
                Showing {indexOfFirstFile + 1}-{Math.min(indexOfLastFile, filteredFiles.length)} of {filteredFiles.length} files
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => paginate(currentPage - 1)}
                  disabled={currentPage === 1}
                  className={`p-1.5 rounded-md flex items-center justify-center ${
                    currentPage === 1 
                      ? 'text-gray-600 cursor-not-allowed' 
                      : 'text-gray-400 hover:bg-gray-800 hover:text-white'
                  }`}
                >
                  <ArrowLeft className="h-4 w-4" />
                </button>
                
                {[...Array(totalPages).keys()].map(number => (
                  <button
                    key={number + 1}
                    onClick={() => paginate(number + 1)}
                    className={`w-8 h-8 rounded-md flex items-center justify-center text-sm ${
                      currentPage === number + 1
                        ? 'bg-gray-700 text-white'
                        : 'text-gray-400 hover:bg-gray-800 hover:text-white'
                    }`}
                  >
                    {number + 1}
                  </button>
                ))}
                
                <button
                  onClick={() => paginate(currentPage + 1)}
                  disabled={currentPage === totalPages}
                  className={`p-1.5 rounded-md flex items-center justify-center ${
                    currentPage === totalPages 
                      ? 'text-gray-600 cursor-not-allowed' 
                      : 'text-gray-400 hover:bg-gray-800 hover:text-white'
                  }`}
                >
                  <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </AdminLayout>
  );
};

export default Files; 