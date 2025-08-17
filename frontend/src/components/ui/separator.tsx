import React from 'react';

interface SeparatorProps {
  orientation?: 'horizontal' | 'vertical';
  className?: string;
}

export const Separator: React.FC<SeparatorProps> = ({ 
  orientation = 'horizontal', 
  className = '' 
}) => {
  const baseClasses = 'shrink-0 bg-gray-200';
  
  const orientationClasses = orientation === 'horizontal' 
    ? 'h-px w-full' 
    : 'h-full w-px';
  
  const classes = `${baseClasses} ${orientationClasses} ${className}`;
  
  return (
    <div className={classes} />
  );
};
