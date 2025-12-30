import api from './api';

// User Management
export const getUsers = async () => {
  try {
    const response = await api.get('/admin/users');
    return response.data;
  } catch (error) {
    console.error('Error fetching users:', error);
    throw error;
  }
};

export const getUser = async (userId) => {
  try {
    const response = await api.get(`/admin/users/${userId}`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching user ${userId}:`, error);
    throw error;
  }
};

export const updateUserRole = async (userId, role) => {
  try {
    const response = await api.patch(`/admin/user-role/${userId}?role=${role}`);
    return response.data;
  } catch (error) {
    console.error(`Error updating user ${userId} role:`, error);
    throw error;
  }
};

export const updateUser = async (userId, userData) => {
  try {
    const response = await api.put(`/admin/users/${userId}`, userData);
    return response.data;
  } catch (error) {
    console.error(`Error updating user ${userId}:`, error);
    throw error;
  }
};

export const deleteUser = async (userId) => {
  try {
    const response = await api.delete(`/admin/users/${userId}`);
    return response.data;
  } catch (error) {
    console.error(`Error deleting user ${userId}:`, error);
    throw error;
  }
};

// Files Management
export const getFiles = async () => {
  try {
    const response = await fetch(`${API_URL}/admin/files`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getToken()}`
      }
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Failed to fetch files');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching files:', error);
    throw error;
  }
};

export const deleteFile = async (fileId) => {
  try {
    const response = await fetch(`${API_URL}/admin/files/${fileId}`, {
      method: 'DELETE',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getToken()}`
      }
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Failed to delete file');
    }

    return await response.json();
  } catch (error) {
    console.error('Error deleting file:', error);
    throw error;
  }
};

// Feedback Management
export const getFeedback = async (reviewed = null) => {
  try {
    const params = reviewed !== null ? { reviewed } : {};
    const response = await api.get('/admin/feedback', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching feedback:', error);
    throw error;
  }
};

export const updateFeedbackStatus = async (feedbackId, reviewed) => {
  try {
    const response = await api.patch(`/admin/feedback/${feedbackId}?reviewed=${reviewed}`);
    return response.data;
  } catch (error) {
    console.error(`Error updating feedback ${feedbackId}:`, error);
    throw error;
  }
};

// Agent Management
export const getAgentLogs = async (filters = {}) => {
  try {
    const response = await api.get('/admin/agents/logs', { params: filters });
    return response.data;
  } catch (error) {
    console.error('Error fetching agent logs:', error);
    throw error;
  }
};

export const getAgentStatus = async () => {
  try {
    const response = await api.get('/admin/agents/status');
    return response.data;
  } catch (error) {
    console.error('Error fetching agent status:', error);
    throw error;
  }
};

// System Management
export const getSystemStatus = async () => {
  try {
    const response = await api.get('/admin/system/status');
    return response.data;
  } catch (error) {
    console.error('Error fetching system status:', error);
    throw error;
  }
};

export const getStats = async (days = 30) => {
  try {
    const response = await api.get('/admin/stats/users', { params: { days } });
    return response.data;
  } catch (error) {
    console.error('Error fetching user stats:', error);
    throw error;
  }
};

export const getStorageInfo = async () => {
  try {
    const response = await api.get('/admin/storage');
    return response.data;
  } catch (error) {
    console.error('Error fetching storage info:', error);
    throw error;
  }
}; 