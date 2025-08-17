/**
 * DocumentUpload Component
 * 
 * Handles file upload with drag and drop functionality and password input.
 * This component is designed to work with the new modular frontend architecture.
 */

import React from 'react';
import { Upload, FileText, Lock, AlertCircle } from 'lucide-react';
import { FileUploadProps } from '../types';
import { formatFileSize } from '../utils';

export const DocumentUpload: React.FC<FileUploadProps> = ({
  onFileSelect,
  onPasswordChange,
  onDragOver,
  onDrop,
  file,
  password,
  error,
  isProcessing,
}) => {
  return (
    <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-6">
      <div className="text-center mb-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Upload PDF Document</h2>
        <p className="text-gray-600">
          Drag and drop your PDF file here, or click to browse
        </p>
      </div>

      {/* File Upload Area */}
      <div
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors duration-200 ${
          file
            ? 'border-green-300 bg-green-50'
            : 'border-gray-300 hover:border-blue-400 hover:bg-blue-50'
        }`}
        onDragOver={onDragOver}
        onDrop={onDrop}
      >
        {file ? (
          <div className="space-y-4">
            <div className="flex items-center justify-center space-x-2 text-green-600">
              <FileText className="w-8 h-8" />
              <span className="text-lg font-semibold">File Selected</span>
            </div>
            <div className="text-sm text-gray-600">
              <p className="font-medium">{file.name}</p>
              <p>{formatFileSize(file.size)}</p>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            <Upload className="w-12 h-12 mx-auto text-gray-400" />
            <div>
              <p className="text-lg font-medium text-gray-900">
                Drag & drop a PDF file, or click to select
              </p>
              <p className="text-sm text-gray-500 mt-1">
                Maximum file size: 50MB
              </p>
            </div>
            <input
              type="file"
              accept=".pdf"
              onChange={(e) => {
                const selectedFile = e.target.files?.[0];
                if (selectedFile) {
                  onFileSelect(selectedFile);
                }
              }}
              className="hidden"
              id="file-input"
            />
            <label
              htmlFor="file-input"
              className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 cursor-pointer"
            >
              Choose File
            </label>
          </div>
        )}
      </div>

      {/* Password Input */}
      {file && (
        <div className="mt-6">
          <label htmlFor="password" className="block text-sm font-medium text-gray-700 mb-2">
            <div className="flex items-center space-x-2">
              <Lock className="w-4 h-4" />
              <span>Password (if PDF is encrypted)</span>
            </div>
          </label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => onPasswordChange(e.target.value)}
            placeholder="Enter password if needed"
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            disabled={isProcessing}
          />
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md">
          <div className="flex items-center space-x-2 text-red-700">
            <AlertCircle className="w-4 h-4" />
            <span className="text-sm">{error}</span>
          </div>
        </div>
      )}

      {/* How It Works Section */}
      <div className="mt-8 p-6 bg-blue-50 rounded-lg">
        <h3 className="text-lg font-semibold text-blue-900 mb-4">How it works</h3>
        <p className="text-blue-800 mb-4">
          Our intelligent DataFin financial statement processing agent uses advanced AI to:
        </p>
        <ul className="space-y-2 text-blue-700">
          <li className="flex items-center space-x-2">
            <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
            <span>Analyze document structure and content</span>
          </li>
          <li className="flex items-center space-x-2">
            <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
            <span>Determine optimal extraction strategy</span>
          </li>
          <li className="flex items-center space-x-2">
            <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
            <span>Extract structured data using LLM reasoning</span>
          </li>
          <li className="flex items-center space-x-2">
            <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
            <span>Validate and refine results for accuracy</span>
          </li>
          <li className="flex items-center space-x-2">
            <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
            <span>Provide clean, structured JSON output</span>
          </li>
        </ul>
      </div>
    </div>
  );
};
