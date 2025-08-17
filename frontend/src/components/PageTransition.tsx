import React, { useEffect, useState, useCallback } from 'react';
import { useLocation } from 'react-router-dom';
import LoadingSpinner from './LoadingSpinner';

interface PageTransitionProps {
  children: React.ReactNode;
}

const PageTransition: React.FC<PageTransitionProps> = ({ children }) => {
  const location = useLocation();
  const [isTransitioning, setIsTransitioning] = useState(false);

  const handleTransition = useCallback(() => {
    setIsTransitioning(true);
    
    // Small delay to ensure smooth transition
    const timer = setTimeout(() => {
      setIsTransitioning(false);
    }, 150);

    return () => clearTimeout(timer);
  }, []);

  useEffect(() => {
    const cleanup = handleTransition();
    return cleanup;
  }, [location.pathname, handleTransition]);

  if (isTransitioning) {
    return (
      <div className="flex justify-center items-center py-20 animate-fade-in">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="animate-fade-in">
      {children}
    </div>
  );
};

export default PageTransition;
