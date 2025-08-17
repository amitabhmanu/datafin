/**
 * StatusIndicators Component
 * 
 * Displays status icons and indicators with consistent styling.
 */

import React from 'react';
import { StatusIndicatorsProps } from '../../types';
import { getStatusIcon } from '../../utils';

export const StatusIndicators: React.FC<StatusIndicatorsProps> = ({ status, size = 'md' }) => {
  const getSizeClasses = () => {
    switch (size) {
      case 'sm':
        return 'text-sm';
      case 'lg':
        return 'text-2xl';
      default:
        return 'text-lg';
    }
  };

  const getStatusColor = () => {
    switch (status) {
      case 'completed':
        return 'text-green-600';
      case 'processing':
        return 'text-blue-600';
      case 'failed':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  const getStatusText = () => {
    switch (status) {
      case 'completed':
        return 'Completed';
      case 'processing':
        return 'Processing';
      case 'failed':
        return 'Failed';
      case 'pending':
        return 'Pending';
      default:
        return 'Unknown';
    }
  };

  return (
    <div className="flex items-center space-x-2">
      <span className={`${getSizeClasses()} ${getStatusColor()}`}>
        {getStatusIcon(status)}
      </span>
      <span className={`font-medium capitalize ${getStatusColor()}`}>
        {getStatusText()}
      </span>
    </div>
  );
};
