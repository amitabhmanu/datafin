/**
 * ChunkProgress Component
 * 
 * Displays detailed chunk processing progress and results.
 */

import React from 'react';
import { ChunkProgressProps } from '../../types';
import { getChunkTypeIcon, getChunkStatusColor, getStatusIcon } from '../../utils';

export const ChunkProgress: React.FC<ChunkProgressProps> = ({ chunkResults }) => {
  if (!chunkResults || chunkResults.length === 0) {
    return (
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
        <div className="text-center text-gray-500 py-4">
          <div className="flex items-center justify-center space-x-2">
            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
            <span>Waiting for backend to process chunks...</span>
          </div>
        </div>
      </div>
    );
  }

  // Group chunks by status for summary
  const statusCounts = chunkResults.reduce((acc, chunk) => {
    acc[chunk.status] = (acc[chunk.status] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Chunk Processing Details</h3>
        <div className="flex items-center space-x-1">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-xs text-green-600 font-medium">Live</span>
        </div>
      </div>

      {/* Chunk Summary */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-4">
        <div className="flex items-center justify-between text-sm text-blue-800 mb-2">
          <span>Total Chunks: {chunkResults.length}</span>
          <span>Progress: {Math.round((statusCounts.completed || 0) / chunkResults.length * 100)}%</span>
        </div>
        <div className="text-xs text-blue-700">
          <span className="animate-pulse">🔄 Real-time updates active</span>
        </div>
        
        {/* Status Breakdown */}
        <div className="mt-3 pt-3 border-t border-blue-200">
          <div className="grid grid-cols-4 gap-2 text-xs">
            <div className="text-center">
              <div className="font-medium text-gray-600">Pending</div>
              <div className="text-lg font-bold text-gray-500">
                {statusCounts.pending || 0}
              </div>
            </div>
            <div className="text-center">
              <div className="font-medium text-blue-600">Processing</div>
              <div className="text-lg font-bold text-blue-500">
                {statusCounts.processing || 0}
              </div>
            </div>
            <div className="text-center">
              <div className="font-medium text-green-600">Completed</div>
              <div className="text-lg font-bold text-green-500">
                {statusCounts.completed || 0}
              </div>
            </div>
            <div className="text-center">
              <div className="font-medium text-red-600">Failed</div>
              <div className="text-lg font-bold text-red-500">
                {statusCounts.failed || 0}
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Individual Chunks */}
      <div className="space-y-3 max-h-64 overflow-y-auto">
        {chunkResults.map((chunk, index) => (
          <div
            key={index}
            className={`p-3 rounded-lg border ${getChunkStatusColor(chunk.status)}`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <span className="text-lg">{getChunkTypeIcon(chunk.type)}</span>
                <div>
                  <div className="font-medium text-sm">
                    Chunk {chunk.number} ({chunk.type})
                  </div>
                  <div className="text-xs opacity-75">
                    Priority: {chunk.priority}
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-2">
                <span className="text-lg">{getStatusIcon(chunk.status)}</span>
                <span className="text-xs font-medium capitalize">
                  {chunk.status}
                </span>
              </div>
            </div>

            {/* Chunk Details */}
            {chunk.extracted_data && Object.keys(chunk.extracted_data).length > 0 && (
              <details className="mt-2">
                <summary className="cursor-pointer text-xs opacity-75 hover:opacity-100">
                  View Extracted Data
                </summary>
                <pre className="mt-2 p-2 bg-white rounded border text-xs overflow-auto max-h-24">
                  {JSON.stringify(chunk.extracted_data, null, 2)}
                </pre>
              </details>
            )}

            {chunk.error && (
              <div className="mt-2 p-2 bg-red-50 border border-red-200 rounded text-xs text-red-700">
                <strong>Error:</strong> {chunk.error}
              </div>
            )}

            {chunk.processing_time && (
              <div className="mt-2 text-xs opacity-75">
                Processing time: {chunk.processing_time}ms
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
