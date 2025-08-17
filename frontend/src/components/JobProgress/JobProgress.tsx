/**
 * JobProgress Component
 * 
 * Displays overall job progress and status information.
 */

import React from 'react';
import { JobProgressProps } from '../../types';
import { getStatusIcon, getProgressPercentage } from '../../utils';

export const JobProgress: React.FC<JobProgressProps> = ({ currentJob }) => {
  if (!currentJob) {
    return (
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
        <div className="text-center text-gray-500 py-4">
          <div className="flex items-center justify-center space-x-2">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
            <span>Waiting for job to start...</span>
          </div>
        </div>
      </div>
    );
  }

  const progressPercentage = getProgressPercentage(currentJob.progress, 100);

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Job Progress</h3>
        <div className="flex items-center space-x-2">
          <span className="text-2xl">{getStatusIcon(currentJob.status)}</span>
          <span className="text-sm font-medium text-gray-600 capitalize">
            {currentJob.status}
          </span>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">Progress</span>
          <span className="text-sm font-medium text-gray-700">{progressPercentage}%</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className="bg-blue-600 h-2 rounded-full transition-all duration-300 ease-out"
            style={{ width: `${progressPercentage}%` }}
          ></div>
        </div>
      </div>

      {/* Current Step */}
      <div className="mb-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
        <div className="flex items-center space-x-2">
          <span className="text-blue-600">🔄</span>
          <span className="text-sm font-medium text-blue-800">
            {currentJob.current_step}
          </span>
        </div>
      </div>

      {/* Job Details */}
      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="text-center p-3 bg-gray-50 rounded-lg">
          <div className="text-lg font-bold text-gray-700">
            {currentJob.chunks_processed}
          </div>
          <div className="text-xs text-gray-500">Chunks Processed</div>
        </div>
        <div className="text-center p-3 bg-gray-50 rounded-lg">
          <div className="text-lg font-bold text-gray-700">
            {currentJob.total_chunks || 'Unknown'}
          </div>
          <div className="text-xs text-gray-500">Total Chunks</div>
        </div>
      </div>

      {/* Job ID */}
      <div className="text-xs text-gray-500 text-center">
        Job ID: {currentJob.id}
      </div>
    </div>
  );
};
