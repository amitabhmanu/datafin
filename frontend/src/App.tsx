/**
 * DataFin - Refactored Financial Statement Processing Agent Frontend
 * 
 * This is the main application component that uses React Router for navigation
 * and modular page components for clean, maintainable code.
 */

import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import './index.css';

// Import components
import { Header, Footer, PageTransition } from './components';

// Import context
import { AppProvider } from './context/AppContext';
import { ErrorBoundary } from './components/ErrorBoundary';

// Import pages
import { 
  ClientsPage, 
  FoldersPage, 
  FilesPage,
  BatchProcessingPage,
  LogsPage,
  ArtifactsPage,
  DataPage,
  ConfigPage
} from './pages';
import { ResultsDisplay } from './components/ResultsDisplay';

// Separate component to use useLocation
function AppRoutes() {
  return (
    <PageTransition>
      <Routes>
        <Route path="/" element={<Navigate to="/clients" replace />} />
        <Route path="/files" element={<FilesPage />} />
        <Route path="/folders" element={<FoldersPage />} />
        <Route path="/clients" element={<ClientsPage />} />
        <Route path="/batch-processing" element={<BatchProcessingPage />} />
        <Route path="/logs" element={<LogsPage />} />
        <Route path="/artifacts" element={<ArtifactsPage />} />
        <Route path="/data" element={<DataPage />} />
        <Route path="/config" element={<ConfigPage />} />
        <Route path="/results" element={<ResultsDisplay currentJob={null} />} />
        <Route path="*" element={<Navigate to="/clients" replace />} />
      </Routes>
    </PageTransition>
  );
}

function App() {
  const [darkMode, setDarkMode] = useState(false);
  const [currentUser, setCurrentUser] = useState<string | null>(null);

  const handleToggleDarkMode = () => {
    setDarkMode(!darkMode);
  };

  const handleLogin = () => {
    // For demo purposes, just set a user
    setCurrentUser('Demo User');
  };

  const handleExit = () => {
    setCurrentUser(null);
  };

  return (
    <ErrorBoundary>
      <AppProvider>
        <Router>
          <div className={`min-h-screen ${darkMode ? 'bg-gray-900' : 'bg-gray-50'}`}>
            <Header 
              darkMode={darkMode}
              onToggleDarkMode={handleToggleDarkMode}
              onLogin={handleLogin}
              onExit={handleExit}
              currentUser={currentUser}
            />
            <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8 pt-24">
              <AppRoutes />
            </main>
            <Footer />
          </div>
        </Router>
      </AppProvider>
    </ErrorBoundary>
  );
}

export default App;
