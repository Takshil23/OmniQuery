'use client';

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  User, 
  Key, 
  Clock, 
  FileText, 
  Save, 
  AlertCircle, 
  CheckCircle, 
  X, 
  Camera, 
  Settings
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardFooter } from '@/components/ui/card';
import { ThemeToggle } from '@/components/theme-toggle';
import { OmniAvatar } from '@/components/OmniAvatar';
import { useRouter } from 'next/navigation';
import { getCurrentUser, getUserSessions, getUserFiles, updateUserProfile, updatePassword } from '@/services/userService';
import type { 
  UserProfile, 
  Session, 
  File, 
  FormData, 
  PasswordData, 
  ErrorState 
} from '@/types';

export default function ProfilePage() {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [sessions, setSessions] = useState<Session[]>([]);
  const [files, setFiles] = useState<File[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('profile');
  const [errors, setErrors] = useState<ErrorState>({});
  const [success, setSuccess] = useState('');
  const [formData, setFormData] = useState<FormData>({
    name: '',
    email: '',
  });
  const [passwordData, setPasswordData] = useState<PasswordData>({
    oldPassword: '',
    newPassword: '',
    confirmPassword: ''
  });
  
  const router = useRouter();
  
  // Animation variants
  const pageVariants = {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0, transition: { duration: 0.5 } },
    exit: { opacity: 0, y: -20, transition: { duration: 0.3 } }
  };
  
  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // Fetch user data
        const userData = await getCurrentUser();
        setUser(userData);
        setFormData({
          name: userData.name || '',
          email: userData.email || '',
        });
        
        // Fetch sessions in parallel
        if (activeTab === 'sessions' || activeTab === 'profile') {
          const sessionsData = await getUserSessions();
          setSessions(sessionsData);
        }
        
        // Fetch files in parallel
        if (activeTab === 'files' || activeTab === 'profile') {
          const filesData = await getUserFiles();
          setFiles(filesData);
        }
      } catch (error) {
        console.error('Error loading profile data:', error);
      } finally {
        setLoading(false);
      }
    };
    
    fetchData();
  }, [activeTab]);
  
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };
  
  const handlePasswordChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setPasswordData(prev => ({
      ...prev,
      [name]: value
    }));
  };
  
  const validateProfile = (): boolean => {
    const newErrors: ErrorState = {};
    
    if (!formData.name.trim()) {
      newErrors.name = 'Name is required';
    }
    
    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Email is invalid';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };
  
  const validatePassword = (): boolean => {
    const newErrors: ErrorState = {};
    
    if (!passwordData.oldPassword) {
      newErrors.oldPassword = 'Current password is required';
    }
    
    if (!passwordData.newPassword) {
      newErrors.newPassword = 'New password is required';
    } else if (passwordData.newPassword.length < 8) {
      newErrors.newPassword = 'Password must be at least 8 characters';
    }
    
    if (passwordData.newPassword !== passwordData.confirmPassword) {
      newErrors.confirmPassword = 'Passwords do not match';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };
  
  const handleProfileUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateProfile()) return;
    
    try {
      if (user) {
        const updated = await updateUserProfile(user.id, formData);
        setUser(updated);
        setSuccess('Profile updated successfully!');
        
        // Clear success message after 3 seconds
        setTimeout(() => {
          setSuccess('');
        }, 3000);
      }
    } catch (error) {
      setErrors({ submit: 'Failed to update profile. Please try again.' });
    }
  };
  
  const handlePasswordUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validatePassword()) return;
    
    try {
      await updatePassword(passwordData.oldPassword, passwordData.newPassword);
      setSuccess('Password updated successfully!');
      setPasswordData({
        oldPassword: '',
        newPassword: '',
        confirmPassword: ''
      });
      
      // Clear success message after 3 seconds
      setTimeout(() => {
        setSuccess('');
      }, 3000);
    } catch (error) {
      setErrors({ submit: 'Failed to update password. Please check your current password.' });
    }
  };
  
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };
  
  const goToChat = () => {
    router.push('/chat');
  };
  
  const renderTabContent = () => {
    switch (activeTab) {
      case 'profile':
        return (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="space-y-6"
          >
            <Card>
              <CardHeader>
                <CardTitle>Personal Information</CardTitle>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleProfileUpdate}>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium mb-1">Name</label>
                      <input
                        type="text"
                        name="name"
                        value={formData.name}
                        onChange={handleInputChange}
                        className="w-full p-2 border border-gray-300 dark:border-gray-700 rounded-md bg-background"
                      />
                      {errors.name && (
                        <p className="text-red-500 text-xs mt-1">{errors.name}</p>
                      )}
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium mb-1">Email</label>
                      <input
                        type="email"
                        name="email"
                        value={formData.email}
                        onChange={handleInputChange}
                        className="w-full p-2 border border-gray-300 dark:border-gray-700 rounded-md bg-background"
                      />
                      {errors.email && (
                        <p className="text-red-500 text-xs mt-1">{errors.email}</p>
                      )}
                    </div>
                    
                    <div className="pt-2">
                      <Button type="submit" variant="neon" className="w-full" withAnimation>
                        <Save className="mr-2 h-4 w-4" />
                        Save Changes
                      </Button>
                    </div>
                  </div>
                </form>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader>
                <CardTitle>Change Password</CardTitle>
              </CardHeader>
              <CardContent>
                <form onSubmit={handlePasswordUpdate}>
                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium mb-1">Current Password</label>
                      <input
                        type="password"
                        name="oldPassword"
                        value={passwordData.oldPassword}
                        onChange={handlePasswordChange}
                        className="w-full p-2 border border-gray-300 dark:border-gray-700 rounded-md bg-background"
                      />
                      {errors.oldPassword && (
                        <p className="text-red-500 text-xs mt-1">{errors.oldPassword}</p>
                      )}
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium mb-1">New Password</label>
                      <input
                        type="password"
                        name="newPassword"
                        value={passwordData.newPassword}
                        onChange={handlePasswordChange}
                        className="w-full p-2 border border-gray-300 dark:border-gray-700 rounded-md bg-background"
                      />
                      {errors.newPassword && (
                        <p className="text-red-500 text-xs mt-1">{errors.newPassword}</p>
                      )}
                    </div>
                    
                    <div>
                      <label className="block text-sm font-medium mb-1">Confirm New Password</label>
                      <input
                        type="password"
                        name="confirmPassword"
                        value={passwordData.confirmPassword}
                        onChange={handlePasswordChange}
                        className="w-full p-2 border border-gray-300 dark:border-gray-700 rounded-md bg-background"
                      />
                      {errors.confirmPassword && (
                        <p className="text-red-500 text-xs mt-1">{errors.confirmPassword}</p>
                      )}
                    </div>
                    
                    <div className="pt-2">
                      <Button type="submit" variant="neon" className="w-full" withAnimation>
                        <Key className="mr-2 h-4 w-4" />
                        Update Password
                      </Button>
                    </div>
                  </div>
                </form>
              </CardContent>
            </Card>
          </motion.div>
        );
        
      case 'sessions':
        return (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <Card>
              <CardHeader>
                <CardTitle>Chat History</CardTitle>
              </CardHeader>
              <CardContent>
                {sessions.length === 0 ? (
                  <div className="text-center py-6">
                    <p className="text-muted-foreground">No chat sessions found.</p>
                    <Button
                      onClick={goToChat}
                      variant="neon"
                      className="mt-4"
                      withAnimation
                    >
                      Start a New Chat
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {sessions.map((session) => (
                      <div
                        key={session.id}
                        className="border border-gray-300 dark:border-gray-700 rounded-lg p-4 hover:border-neon-blue/50 transition-colors"
                      >
                        <div className="flex justify-between items-start">
                          <h3 className="font-medium">{session.title}</h3>
                          <span className="text-xs text-muted-foreground">
                            {formatDate(session.created_at)}
                          </span>
                        </div>
                        <div className="mt-2 flex justify-end">
                          <Button
                            onClick={() => router.push(`/chat?session=${session.id}`)}
                            variant="outline"
                            size="sm"
                          >
                            Open Chat
                          </Button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </motion.div>
        );
        
      case 'files':
        return (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <Card>
              <CardHeader>
                <CardTitle>My Files</CardTitle>
              </CardHeader>
              <CardContent>
                {files.length === 0 ? (
                  <div className="text-center py-6">
                    <p className="text-muted-foreground">No files uploaded yet.</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {files.map((file) => (
                      <div
                        key={file.id}
                        className="border border-gray-300 dark:border-gray-700 rounded-lg p-4 hover:border-neon-blue/50 transition-colors"
                      >
                        <div className="flex justify-between items-start">
                          <div className="flex items-center">
                            <FileText className="h-5 w-5 mr-2 text-neon-blue" />
                            <div>
                              <h3 className="font-medium">{file.filename}</h3>
                              <p className="text-xs text-muted-foreground">{file.file_type}</p>
                            </div>
                          </div>
                          <span className="text-xs text-muted-foreground">
                            {formatDate(file.created_at)}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </motion.div>
        );
        
      case 'settings':
        return (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
          >
            <Card>
              <CardHeader>
                <CardTitle>Appearance</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <label className="block text-sm font-medium mb-2">Theme</label>
                  <div className="flex items-center">
                    <span className="mr-3">Toggle Theme:</span>
                    <ThemeToggle />
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        );
        
      default:
        return null;
    }
  };
  
  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-neon-blue"></div>
      </div>
    );
  }
  
  return (
    <motion.div 
      className="min-h-screen bg-background"
      variants={pageVariants}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center">
            <Button 
              variant="outline" 
              size="sm" 
              className="mr-4"
              onClick={() => router.push('/chat')}
            >
              <X className="h-4 w-4 mr-2" />
              Back to Chat
            </Button>
            <h1 className="text-3xl font-bold">Your Profile</h1>
          </div>
        </div>
        
        {/* Success Message */}
        {success && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="mb-6 p-4 rounded-lg bg-green-900/20 border border-green-500 text-green-500 flex items-center"
          >
            <CheckCircle className="h-5 w-5 mr-2" />
            <span>{success}</span>
          </motion.div>
        )}
        
        {/* Error Message */}
        {errors.submit && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="mb-6 p-4 rounded-lg bg-red-900/20 border border-red-500 text-red-500 flex items-center"
          >
            <AlertCircle className="h-5 w-5 mr-2" />
            <span>{errors.submit}</span>
          </motion.div>
        )}
        
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Sidebar */}
          <div className="md:col-span-1">
            <Card className="sticky top-8">
              <CardContent className="p-6">
                <div className="flex flex-col items-center mb-6">
                  {user?.avatar_url ? (
                    <img 
                      src={user.avatar_url} 
                      alt={user.name} 
                      className="h-24 w-24 rounded-full mb-4 object-cover"
                    />
                  ) : (
                    <div className="relative">
                      <OmniAvatar 
                        size="xl" 
                        name={user?.name} 
                        glow
                      />
                      <div className="absolute bottom-0 right-0 bg-neon-blue rounded-full p-1">
                        <Camera className="h-4 w-4 text-black" />
                      </div>
                    </div>
                  )}
                  <h2 className="text-xl font-semibold">{user?.name || 'User'}</h2>
                  <p className="text-sm text-muted-foreground">{user?.email}</p>
                  <div className="mt-2">
                    <span className="text-xs px-2 py-1 rounded-full bg-neon-blue/20 text-neon-blue">
                      {user?.role || 'user'}
                    </span>
                  </div>
                </div>
                
                <nav className="space-y-1">
                  <button
                    onClick={() => setActiveTab('profile')}
                    className={`w-full flex items-center p-2 rounded-lg transition-colors ${
                      activeTab === 'profile' 
                        ? 'bg-neon-blue/20 text-neon-blue' 
                        : 'hover:bg-gray-100 dark:hover:bg-gray-800'
                    }`}
                  >
                    <User className="h-5 w-5 mr-3" />
                    <span>Profile</span>
                  </button>
                  
                  <button
                    onClick={() => setActiveTab('sessions')}
                    className={`w-full flex items-center p-2 rounded-lg transition-colors ${
                      activeTab === 'sessions' 
                        ? 'bg-neon-blue/20 text-neon-blue' 
                        : 'hover:bg-gray-100 dark:hover:bg-gray-800'
                    }`}
                  >
                    <Clock className="h-5 w-5 mr-3" />
                    <span>Chat History</span>
                  </button>
                  
                  <button
                    onClick={() => setActiveTab('files')}
                    className={`w-full flex items-center p-2 rounded-lg transition-colors ${
                      activeTab === 'files' 
                        ? 'bg-neon-blue/20 text-neon-blue' 
                        : 'hover:bg-gray-100 dark:hover:bg-gray-800'
                    }`}
                  >
                    <FileText className="h-5 w-5 mr-3" />
                    <span>My Files</span>
                  </button>
                  
                  <button
                    onClick={() => setActiveTab('settings')}
                    className={`w-full flex items-center p-2 rounded-lg transition-colors ${
                      activeTab === 'settings' 
                        ? 'bg-neon-blue/20 text-neon-blue' 
                        : 'hover:bg-gray-100 dark:hover:bg-gray-800'
                    }`}
                  >
                    <Settings className="h-5 w-5 mr-3" />
                    <span>Settings</span>
                  </button>
                </nav>
              </CardContent>
            </Card>
          </div>
          
          {/* Main Content */}
          <div className="md:col-span-3">
            {renderTabContent()}
          </div>
        </div>
      </div>
    </motion.div>
  );
} 