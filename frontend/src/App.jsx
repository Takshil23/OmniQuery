import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import DocumentPage from './pages/DocumentPage';
import ChatPage from './pages/ChatPage';
import { ThemeProvider } from './contexts/ThemeContext';
import Navbar from './components/Navbar';

function App() {
  return (
    <ThemeProvider>
      <Router>
        <div className="min-h-screen flex flex-col">
          <Navbar />
          <main className="flex-1 container mx-auto px-4 py-8">
            <Routes>
              <Route path="/chat" element={<ChatPage />} />
              <Route path="/documents" element={<DocumentPage />} />
              <Route path="/" element={<ChatPage />} />
            </Routes>
          </main>
        </div>
      </Router>
    </ThemeProvider>
  );
}

export default App; 