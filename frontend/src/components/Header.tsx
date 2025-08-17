import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { FaMoon, FaSun, FaUser, FaSignOutAlt, FaChartLine, FaFileAlt } from 'react-icons/fa';

interface HeaderProps {
  darkMode?: boolean;
  onToggleDarkMode?: () => void;
  onLogin?: () => void;
  onExit?: () => void;
  currentUser?: string | null;
}

const Header: React.FC<HeaderProps> = ({ 
  darkMode = false, 
  onToggleDarkMode, 
  onLogin, 
  onExit, 
  currentUser 
}) => {
  const location = useLocation();
  
  const isActive = (path: string) => {
    return location.pathname === path;
  };

  return (
    <header className="fixed top-0 left-0 w-full bg-gray-900 border-b-2 border-gray-700 shadow-lg z-50">
      <div className="px-10 py-3 flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center gap-3">
          <div className="w-6 h-6 flex items-center justify-center animate-pulse">
            <div className="relative">
              {FaChartLine({ size: 16, color: "#ffffff" })}
              {FaFileAlt({ size: 12, color: "#e5e7eb" })}
            </div>
          </div>
          <h1 className="text-xl font-bold text-white tracking-tight font-sans">
            DataFin
          </h1>
        </div>

        {/* Navigation */}
        <nav className="flex items-center">
          <div className="bg-gray-800 rounded-lg px-2 py-1 flex items-center gap-1">
            <Link
              to="/clients"
              className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive('/clients')
                  ? 'text-white bg-blue-600 hover:bg-blue-700'
                  : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              Clients
            </Link>
            <Link
              to="/folders"
              className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive('/folders')
                  ? 'text-white bg-blue-600 hover:bg-blue-700'
                  : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              Folders
            </Link>
            <Link
              to="/files"
              className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive('/files')
                  ? 'text-white bg-blue-600 hover:bg-blue-700'
                  : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              Files
            </Link>
            <Link
              to="/logs"
              className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive('/logs')
                  ? 'text-white bg-blue-600 hover:bg-blue-700'
                  : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              Logs
            </Link>
            <Link
              to="/data"
              className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive('/data')
                  ? 'text-white bg-blue-600 hover:bg-blue-700'
                  : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              Data
            </Link>
            <Link
              to="/config"
              className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive('/config')
                  ? 'text-white bg-blue-600 hover:bg-blue-700'
                  : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              Configuration
            </Link>
            <Link
              to="/settings"
              className={`px-4 py-2 text-sm font-medium rounded-md transition-all duration-200 ${
                isActive('/settings')
                  ? 'text-white bg-blue-600 hover:bg-blue-700'
                  : 'text-gray-700 hover:text-gray-900 hover:bg-gray-100'
              }`}
            >
              Settings
            </Link>
          </div>
        </nav>

        {/* Menu Buttons */}
        <div className="flex items-center gap-4">
          {onToggleDarkMode && (
            <button
              onClick={onToggleDarkMode}
              title="Toggle dark mode"
              className="p-2 text-blue-600 hover:bg-blue-50 hover:text-blue-700 rounded-lg transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md active:translate-y-0 active:shadow-sm"
            >
              {darkMode ? FaSun({ size: 20 }) : FaMoon({ size: 20 })}
            </button>
          )}
          
          {onLogin && (
            <button
              onClick={onLogin}
              title={currentUser ? `Logged in as ${currentUser}` : "Login"}
              className="p-2 text-blue-600 hover:bg-blue-50 hover:text-blue-700 rounded-lg transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md active:translate-y-0 active:shadow-sm"
            >
              {FaUser({ size: 20 })}
            </button>
          )}
          
          {onExit && (
            <button
              onClick={onExit}
              title="Exit"
              className="p-2 text-blue-600 hover:bg-blue-700 text-white rounded-lg transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md active:translate-y-0 active:shadow-sm"
            >
              {FaSignOutAlt({ size: 20 })}
            </button>
          )}
        </div>
      </div>
    </header>
  );
};

export default Header;
