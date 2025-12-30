import React, { useState } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { 
  Users, 
  FileText, 
  MessageSquare, 
  Activity, 
  Settings,
  BarChart2,
  LogOut,
  Menu,
  X,
  Server
} from 'lucide-react';

const Sidebar = ({ isMobile, setMobileMenuOpen }) => {
  const location = useLocation();
  
  const isActive = (path) => {
    return location.pathname === path;
  };
  
  const menuItems = [
    { 
      icon: <BarChart2 className="h-5 w-5" />, 
      label: 'Dashboard', 
      path: '/admin' 
    },
    { 
      icon: <Users className="h-5 w-5" />, 
      label: 'Users', 
      path: '/admin/users' 
    },
    { 
      icon: <FileText className="h-5 w-5" />, 
      label: 'Files', 
      path: '/admin/files' 
    },
    { 
      icon: <Server className="h-5 w-5" />, 
      label: 'Agents', 
      path: '/admin/agents' 
    },
    { 
      icon: <MessageSquare className="h-5 w-5" />, 
      label: 'Feedback', 
      path: '/admin/feedback' 
    },
    { 
      icon: <Activity className="h-5 w-5" />, 
      label: 'System', 
      path: '/admin/system' 
    },
    { 
      icon: <Settings className="h-5 w-5" />, 
      label: 'Settings', 
      path: '/admin/settings' 
    },
  ];
  
  const closeMobileMenu = () => {
    if (isMobile && setMobileMenuOpen) {
      setMobileMenuOpen(false);
    }
  };
  
  return (
    <div className={`flex flex-col h-full bg-black border-r border-gray-800 p-4 ${isMobile ? 'w-full' : 'w-64'}`}>
      {isMobile && (
        <div className="flex justify-end mb-4">
          <button 
            onClick={() => setMobileMenuOpen(false)}
            className="text-gray-400 hover:text-white focus:outline-none"
          >
            <X className="h-6 w-6" />
          </button>
        </div>
      )}
      
      <div className="flex items-center mb-8 px-2">
        <div className="bg-emerald-500 p-2 rounded-lg mr-2">
          <Server className="h-6 w-6 text-black" />
        </div>
        <h1 className="text-xl font-bold text-white">OmniQuery<span className="text-emerald-500">Admin</span></h1>
      </div>
      
      <nav className="flex-1">
        <ul className="space-y-1">
          {menuItems.map((item) => (
            <li key={item.path}>
              <Link
                to={item.path}
                onClick={closeMobileMenu}
                className={`flex items-center px-4 py-3 rounded-lg transition-colors ${
                  isActive(item.path) 
                    ? 'bg-emerald-500 text-white shadow-lg shadow-emerald-500/20' 
                    : 'text-gray-400 hover:text-white hover:bg-gray-800'
                }`}
              >
                {item.icon}
                <span className="ml-3">{item.label}</span>
              </Link>
            </li>
          ))}
        </ul>
      </nav>
      
      <div className="mt-auto">
        <Link 
          to="/"
          className="flex items-center px-4 py-3 text-gray-400 hover:text-white hover:bg-gray-800 rounded-lg"
        >
          <LogOut className="h-5 w-5" />
          <span className="ml-3">Exit Admin</span>
        </Link>
      </div>
    </div>
  );
};

const AdminLayout = ({ children }) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  
  return (
    <div className="flex h-screen bg-gray-900 text-white">
      {/* Desktop Sidebar */}
      <div className="hidden md:block">
        <Sidebar />
      </div>
      
      {/* Mobile Sidebar */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-40 md:hidden">
          <div className="fixed inset-0 bg-black opacity-70" onClick={() => setMobileMenuOpen(false)}></div>
          <div className="fixed inset-y-0 left-0 z-40 w-64 overflow-y-auto">
            <Sidebar isMobile={true} setMobileMenuOpen={setMobileMenuOpen} />
          </div>
        </div>
      )}
      
      {/* Main Content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar */}
        <header className="bg-gray-800 border-b border-gray-700 p-4 flex items-center justify-between md:justify-end">
          <button 
            className="md:hidden text-gray-400 hover:text-white focus:outline-none"
            onClick={() => setMobileMenuOpen(true)}
          >
            <Menu className="h-6 w-6" />
          </button>
          <div className="flex items-center">
            <div className="relative h-8 w-8 rounded-full bg-emerald-500 text-white flex items-center justify-center">
              <span className="text-xs font-bold">A</span>
            </div>
            <span className="ml-2 text-white">Admin</span>
          </div>
        </header>
        
        {/* Content */}
        <main className="flex-1 overflow-y-auto bg-gray-900 p-4 md:p-6">
          {children}
        </main>
      </div>
    </div>
  );
};

export default AdminLayout; 