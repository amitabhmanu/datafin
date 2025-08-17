/**
 * ResultsDisplay Component
 * 
 * Displays the results of PDF processing in a clean, organized format.
 * This component is designed to work with the new modular frontend architecture.
 */

import React from 'react';
import { ResultsDisplayProps } from '../types';
import { Download, FileText, Table, Eye, BarChart3, CheckCircle, AlertCircle } from 'lucide-react';

export const ResultsDisplay: React.FC<ResultsDisplayProps> = ({ currentJob }) => {
  if (!currentJob || !currentJob.result) {
    return (
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
        <div className="text-center text-gray-500 py-4">
          <AlertCircle className="w-8 h-8 mx-auto mb-2 text-gray-400" />
          <p>No results available to display</p>
        </div>
      </div>
    );
  }

  const result = currentJob.result;

  const downloadResults = () => {
    const dataStr = JSON.stringify(result, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `extracted_data_${currentJob.id}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const countFields = (data: any): number => {
    if (!data || typeof data !== 'object') return 0;
    
    let count = 0;
    for (const [key, value] of Object.entries(data)) {
      count++; // Count the key itself
      
      // Recursively count nested objects and arrays
      if (Array.isArray(value)) {
        count += value.length; // Count array items
        for (const item of value) {
          if (typeof item === 'object' && item !== null) {
            count += countFields(item);
          }
        }
      } else if (typeof value === 'object' && value !== null) {
        count += countFields(value);
      }
    }
    return count;
  };

  const renderChunkSummary = () => {
    if (!currentJob.chunk_results || currentJob.chunk_results.length === 0) {
      return null;
    }

    const summary = {
      overview: currentJob.chunk_results.filter(c => c.type === 'overview').length,
      tables: currentJob.chunk_results.filter(c => c.type === 'table').length,
      text: currentJob.chunk_results.filter(c => c.type === 'text').length,
    };

    return (
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
        <h4 className="text-sm font-medium text-blue-800 mb-3">Chunk Processing Summary</h4>
        <div className="grid grid-cols-3 gap-4">
          <div className="flex items-center space-x-2">
            <Eye className="h-4 w-4 text-blue-500" />
            <div>
              <p className="text-xs text-blue-600">Overview Chunks</p>
              <p className="text-sm font-medium text-blue-800">{summary.overview}</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <Table className="h-4 w-4 text-green-500" />
            <div>
              <p className="text-xs text-green-600">Table Chunks</p>
              <p className="text-sm font-medium text-green-800">{summary.tables}</p>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <FileText className="h-4 w-4 text-purple-500" />
            <div>
              <p className="text-xs text-purple-600">Text Chunks</p>
              <p className="text-sm font-medium text-purple-800">{summary.text}</p>
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderExtractedData = () => {
    if (!result.extracted_data) {
      return (
        <div className="text-center text-gray-500 py-4">
          <p>No extracted data available</p>
        </div>
      );
    }

    return (
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h4 className="text-lg font-medium text-gray-900">Extracted Data</h4>
          <button
            onClick={downloadResults}
            className="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
          >
            <Download className="h-4 w-4 mr-2" />
            <span>Download JSON</span>
          </button>
        </div>
        
        {/* Chunk Summary */}
        {renderChunkSummary()}

        {/* Data Preview */}
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
          <h5 className="font-medium text-gray-800 mb-2">Data Preview:</h5>
          <div className="text-sm text-gray-600 space-y-1">
            <p><strong>Total Fields:</strong> {countFields(result.extracted_data)}</p>
            <p><strong>Top-level Keys:</strong> {Object.keys(result.extracted_data).length}</p>
            <p><strong>Processing Status:</strong> {currentJob.status}</p>
            <p><strong>Job ID:</strong> {currentJob.id}</p>
          </div>
        </div>

        {/* Raw Data Display */}
        <details className="bg-white border border-gray-200 rounded-lg">
          <summary className="cursor-pointer p-4 font-medium text-gray-900 hover:bg-gray-50">
            View Raw Extracted Data
          </summary>
          <div className="p-4 border-t border-gray-200">
            <pre className="text-xs overflow-auto max-h-96 bg-gray-50 p-3 rounded border">
              {JSON.stringify(result.extracted_data, null, 2)}
            </pre>
          </div>
        </details>
      </div>
    );
  };

  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-2xl font-bold text-gray-900">Processing Results</h3>
          <p className="text-gray-600 mt-1">
            Your PDF has been successfully processed and analyzed
          </p>
        </div>
        <div className="flex items-center space-x-2">
          <CheckCircle className="w-6 h-6 text-green-500" />
          <span className="text-sm font-medium text-green-600">Completed</span>
        </div>
      </div>

      {/* Success Message */}
      <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-6">
        <div className="flex items-center space-x-2 text-green-800">
          <CheckCircle className="w-5 h-5" />
          <span className="font-medium">Processing completed successfully!</span>
        </div>
        <p className="text-sm text-green-700 mt-1">
          Your document has been analyzed and structured data has been extracted.
        </p>
      </div>

      {/* Results Content */}
      {renderExtractedData()}

      {/* Processing Metadata */}
      {result.metadata && (
        <div className="mt-6 p-4 bg-gray-50 border border-gray-200 rounded-lg">
          <h4 className="text-sm font-medium text-gray-800 mb-3">Processing Metadata</h4>
          <div className="text-sm text-gray-600 space-y-1">
            {Object.entries(result.metadata).map(([key, value]) => (
              <p key={key}>
                <strong>{key}:</strong> {String(value)}
              </p>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
