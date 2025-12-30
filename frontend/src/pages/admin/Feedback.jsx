import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  MessageSquare, 
  Search, 
  CheckCircle, 
  XCircle, 
  User, 
  Calendar, 
  Filter,
  RefreshCw,
  AlertCircle
} from 'lucide-react';
import AdminLayout from '../../components/admin/AdminLayout';
import { getFeedback, updateFeedbackStatus } from '../../services/admin';

const FeedbackCard = ({ feedback, onMarkReviewed, onMarkUnreviewed }) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };
  
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className={`bg-gray-800 rounded-lg shadow-lg overflow-hidden border ${
        feedback.reviewed ? 'border-green-600/40' : 'border-gray-700'
      }`}
    >
      <div className="p-6">
        <div className="flex justify-between items-start mb-4">
          <div className="flex items-start">
            <div className="p-2 rounded-full bg-gray-700 text-gray-300 mt-1">
              <MessageSquare className="h-5 w-5" />
            </div>
            <div className="ml-3">
              <div className="flex items-center">
                <div className="p-1 rounded-full bg-gray-700 text-gray-300 mr-2">
                  <User className="h-3 w-3" />
                </div>
                <span className="text-sm text-gray-400">
                  {feedback.user_id ? 'User Feedback' : 'Anonymous Feedback'}
                </span>
              </div>
              <div className="flex items-center mt-1">
                <div className="p-1 rounded-full bg-gray-700 text-gray-300 mr-2">
                  <Calendar className="h-3 w-3" />
                </div>
                <span className="text-sm text-gray-400">
                  {formatDate(feedback.created_at)}
                </span>
              </div>
            </div>
          </div>
          
          {feedback.reviewed ? (
            <span className="px-2 py-1 text-xs rounded-full bg-green-900/30 text-green-400 border border-green-600/40 flex items-center">
              <CheckCircle className="h-3 w-3 mr-1" />
              Reviewed
            </span>
          ) : (
            <span className="px-2 py-1 text-xs rounded-full bg-gray-700 text-gray-300 flex items-center">
              <XCircle className="h-3 w-3 mr-1" />
              Pending
            </span>
          )}
        </div>
        
        <div className="text-white text-sm leading-relaxed mb-4">
          {feedback.message}
        </div>
        
        <div className="flex justify-end">
          {feedback.reviewed ? (
            <button
              onClick={() => onMarkUnreviewed(feedback.id)}
              className="text-xs px-3 py-1 bg-gray-700 hover:bg-gray-600 text-gray-300 rounded-full transition-colors flex items-center"
            >
              <XCircle className="h-3 w-3 mr-1" />
              Mark as Unreviewed
            </button>
          ) : (
            <button
              onClick={() => onMarkReviewed(feedback.id)}
              className="text-xs px-3 py-1 bg-green-900/30 hover:bg-green-800/40 text-green-400 rounded-full transition-colors flex items-center"
            >
              <CheckCircle className="h-3 w-3 mr-1" />
              Mark as Reviewed
            </button>
          )}
        </div>
      </div>
    </motion.div>
  );
};

const Feedback = () => {
  const [feedbackItems, setFeedbackItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filter, setFilter] = useState('all'); // 'all', 'reviewed', 'pending'
  
  useEffect(() => {
    fetchFeedback();
  }, []);
  
  const fetchFeedback = async () => {
    try {
      setLoading(true);
      let reviewed = null;
      
      if (filter === 'reviewed') {
        reviewed = true;
      } else if (filter === 'pending') {
        reviewed = false;
      }
      
      const data = await getFeedback(reviewed);
      setFeedbackItems(data);
    } catch (err) {
      console.error('Error fetching feedback:', err);
      setError('Failed to load feedback. Please try again.');
    } finally {
      setLoading(false);
    }
  };
  
  const handleMarkReviewed = async (feedbackId) => {
    try {
      await updateFeedbackStatus(feedbackId, true);
      setFeedbackItems(feedbackItems.map(item => 
        item.id === feedbackId ? { ...item, reviewed: true } : item
      ));
    } catch (err) {
      console.error('Error marking feedback as reviewed:', err);
      setError('Failed to update feedback status. Please try again.');
    }
  };
  
  const handleMarkUnreviewed = async (feedbackId) => {
    try {
      await updateFeedbackStatus(feedbackId, false);
      setFeedbackItems(feedbackItems.map(item => 
        item.id === feedbackId ? { ...item, reviewed: false } : item
      ));
    } catch (err) {
      console.error('Error marking feedback as unreviewed:', err);
      setError('Failed to update feedback status. Please try again.');
    }
  };
  
  const handleRefresh = () => {
    fetchFeedback();
  };
  
  const filteredFeedback = feedbackItems.filter(item => 
    item.message.toLowerCase().includes(searchTerm.toLowerCase())
  );
  
  const reviewedCount = filteredFeedback.filter(item => item.reviewed).length;
  const pendingCount = filteredFeedback.filter(item => !item.reviewed).length;
  
  return (
    <AdminLayout>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white">User Feedback</h1>
        <p className="text-gray-400 mt-1">Review and manage user feedback</p>
      </div>
      
      {/* Filters and Search */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6">
        <div className="flex flex-wrap gap-2 mb-4 md:mb-0">
          <button
            onClick={() => setFilter('all')}
            className={`px-3 py-1.5 text-sm rounded-full flex items-center transition-colors ${
              filter === 'all' 
                ? 'bg-gray-700 text-white' 
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            <MessageSquare className="h-4 w-4 mr-1" />
            All ({filteredFeedback.length})
          </button>
          <button
            onClick={() => setFilter('reviewed')}
            className={`px-3 py-1.5 text-sm rounded-full flex items-center transition-colors ${
              filter === 'reviewed' 
                ? 'bg-green-900/50 text-green-300 border border-green-600/40' 
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            <CheckCircle className="h-4 w-4 mr-1" />
            Reviewed ({reviewedCount})
          </button>
          <button
            onClick={() => setFilter('pending')}
            className={`px-3 py-1.5 text-sm rounded-full flex items-center transition-colors ${
              filter === 'pending' 
                ? 'bg-gray-700 text-white border border-gray-600' 
                : 'bg-gray-800 text-gray-400 hover:bg-gray-700'
            }`}
          >
            <XCircle className="h-4 w-4 mr-1" />
            Pending ({pendingCount})
          </button>
        </div>
        
        <div className="flex gap-2">
          <div className="bg-gray-800 rounded-lg p-1 flex items-center">
            <div className="px-3">
              <Search className="h-4 w-4 text-gray-400" />
            </div>
            <input
              type="text"
              placeholder="Search feedback..."
              className="bg-transparent border-none focus:outline-none text-white px-2 py-1 text-sm w-36 md:w-auto"
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
            />
          </div>
          
          <button
            onClick={handleRefresh}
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
      
      {/* Feedback List */}
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500"></div>
        </div>
      ) : filteredFeedback.length === 0 ? (
        <div className="bg-gray-800 rounded-lg p-8 text-center">
          <MessageSquare className="h-12 w-12 text-gray-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-white mb-1">No feedback found</h3>
          <p className="text-gray-400">
            {searchTerm 
              ? `No feedback matches "${searchTerm}"`
              : filter === 'all' 
                ? "There is no feedback in the system yet"
                : filter === 'reviewed'
                  ? "There is no reviewed feedback"
                  : "There is no pending feedback"
            }
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredFeedback.map(item => (
            <FeedbackCard
              key={item.id}
              feedback={item}
              onMarkReviewed={handleMarkReviewed}
              onMarkUnreviewed={handleMarkUnreviewed}
            />
          ))}
        </div>
      )}
    </AdminLayout>
  );
};

export default Feedback; 