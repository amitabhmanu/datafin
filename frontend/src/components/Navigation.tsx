import React from 'react';
import { useLocation, useNavigate } from 'react-router-dom';

function Navigation() {
  const location = useLocation();
  const navigate = useNavigate();

  const isActive = (path: string) => {
    return location.pathname === path;
  };

  const handleNavigation = (path: string) => {
    navigate(path);
  };

  return (
    <nav className="flex justify-center mb-8">
      <div className="flex space-x-1 bg-white rounded-lg shadow-md p-1">

        <button
          onClick={() => handleNavigation('/clients')}
          className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
            isActive('/clients')
              ? 'bg-blue-600 text-white'
              : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
          }`}
        >
          Clients
        </button>
        <button
          onClick={() => handleNavigation('/folders')}
          className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
            isActive('/folders')
              ? 'bg-blue-600 text-white'
              : 'text-gray-900 hover:text-gray-900 hover:bg-gray-100'
          }`}
        >
          Folders
        </button>
        <button
          onClick={() => handleNavigation('/batch-processing')}
          className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
            isActive('/batch-processing')
              ? 'bg-blue-600 text-white'
              : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
          }`}
        >
          Batch Processing
        </button>
      </div>
    </nav>
  );
}

export default Navigation;
