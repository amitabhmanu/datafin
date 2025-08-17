/**
 * Batch Processing Component for Enhanced DataFin
 * 
 * This component provides a comprehensive interface for managing batch processing jobs,
 * including creating, monitoring, and controlling batch operations.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { BatchJob, BatchCreateRequest, Folder, Client } from '../types/enhanced';
import { FaPlus, FaPlay, FaStop, FaTrash, FaSearch, FaFolder, FaBuilding, FaCalendarAlt, FaClock, FaCheckCircle, FaExclamationTriangle, FaSpinner } from 'react-icons/fa';

interface BatchProcessingProps {
  selectedFolder?: Folder | null;
  selectedClient?: Client | null;
  onClientChange?: (client: Client) => void;
  onFolderChange?: (folder: Folder) => void;
}

export const BatchProcessing: React.FC<BatchProcessingProps> = ({ 
  selectedFolder, 
  selectedClient,
  onClientChange,
  onFolderChange
}) => {
  const [batches, setBatches] = useState<BatchJob[]>([]);
  const [folders, setFolders] = useState<Folder[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedBatch, setSelectedBatch] = useState<BatchJob | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  // Form state
  const [formData, setFormData] = useState<BatchCreateRequest>({
    folder_id: '',
    client_id: ''
  });

  const fetchFolders = useCallback(async () => {
    try {
      const response = await fetch('/api/folders');
      if (!response.ok) {
        throw new Error('Failed to fetch folders');
      }
      const data = await response.json();
      setFolders(data);
    } catch (err) {
      console.error('Failed to fetch folders:', err);
    }
  }, []);

  const fetchBatches = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/batches');
      if (!response.ok) {
        throw new Error('Failed to fetch batches');
      }
      
      const data = await response.json();
      setBatches(data);
      
      // Auto-select first batch if available and no batch is currently selected
      if (data.length > 0 && !selectedBatch) {
        const firstBatch = data[0];
        setSelectedBatch(firstBatch);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch batches');
    } finally {
      setLoading(false);
    }
  }, [selectedBatch]);

  useEffect(() => {
    fetchFolders();
    fetchBatches();
  }, [fetchFolders, fetchBatches]);

  useEffect(() => {
    if (selectedFolder) {
      formData.folder_id = selectedFolder.id;
      formData.client_id = selectedFolder.client_id;
    }
  }, [selectedFolder, formData]);

  const createBatch = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.folder_id || !formData.client_id) {
      setError('Please select both folder and client');
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/batches', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });
      
      if (!response.ok) {
        throw new Error('Failed to create batch');
      }
      
      const newBatch = await response.json();
      setBatches([newBatch, ...batches]);
      setShowCreateForm(false);
      resetForm();
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create batch');
    } finally {
      setLoading(false);
    }
  };

  const startBatch = async (batchId: string) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`/api/batches/${batchId}/start`, {
        method: 'POST',
      });
      
      if (!response.ok) {
        throw new Error('Failed to start batch');
      }
      
      // Refresh batches to get updated status
      fetchBatches();
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start batch');
    } finally {
      setLoading(false);
    }
  };

  const stopBatch = async (batchId: string) => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`/api/batches/${batchId}/stop`, {
        method: 'POST',
      });
      
      if (!response.ok) {
        throw new Error('Failed to stop batch');
      }
      
      // Refresh batches to get updated status
      fetchBatches();
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to stop batch');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      folder_id: selectedFolder?.id || '',
      client_id: selectedFolder?.client_id || ''
    });
  };

  const filteredBatches = batches.filter(batch =>
    batch.id.toLowerCase().includes(searchTerm.toLowerCase()) ||
    batch.status.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const handleBatchSelect = (batch: BatchJob) => {
    setSelectedBatch(batch);
  };

  const getFolderName = (folderId: string) => {
    const folder = folders.find(f => f.id === folderId);
    return folder?.name || 'Unknown Folder';
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending':
        return 'bg-yellow-100 text-yellow-800';
      case 'processing':
        return 'bg-blue-100 text-blue-800';
      case 'completed':
        return 'bg-green-100 text-green-800';
      case 'failed':
        return 'bg-red-100 text-red-800';
      case 'stopped':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-blue-100 text-blue-800';
    }
  };

  const getProgressPercentage = (batch: BatchJob) => {
    if (batch.total_files === 0) return 0;
    return Math.round((batch.processed_files / batch.total_files) * 100);
  };

  if (loading && batches.length === 0) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-2">Loading batches...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Batch Processing</h2>
          {selectedFolder && (
            <p className="text-sm text-gray-600 mt-1">
              Managing batches for: <span className="font-medium">{selectedFolder.name}</span>
            </p>
          )}
        </div>
        <button
          onClick={() => setShowCreateForm(!showCreateForm)}
          className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors"
        >
          {showCreateForm ? 'Cancel' : 'Create New Batch'}
        </button>
      </div>

      {/* Create Batch Form */}
      {showCreateForm && (
        <div className="bg-white p-6 rounded-lg shadow-md border">
          <h3 className="text-lg font-semibold mb-4">Create New Batch Job</h3>
          <form onSubmit={createBatch} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Folder *
                </label>
                <select
                  required
                  value={formData.folder_id}
                  onChange={(e) => {
                    const folder = folders.find(f => f.id === e.target.value);
                    setFormData({ 
                      ...formData, 
                      folder_id: e.target.value,
                      client_id: folder?.client_id || ''
                    });
                  }}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="">Select a folder</option>
                  {folders.map(folder => (
                    <option key={folder.id} value={folder.id}>
                      {folder.name} ({folder.total_files} files)
                    </option>
                  ))}
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Client *
                </label>
                <input
                  type="text"
                  value={formData.client_id}
                  readOnly
                  className="w-full px-3 py-2 border border-gray-300 rounded-md bg-gray-50"
                  placeholder="Auto-filled from folder selection"
                />
              </div>
            </div>
            
            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={resetForm}
                className="px-4 py-2 text-gray-600 border border-gray-300 rounded-md hover:bg-gray-50 transition-colors"
              >
                Reset
              </button>
              <button
                type="submit"
                disabled={loading}
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md transition-colors disabled:opacity-50"
              >
                {loading ? 'Creating...' : 'Create Batch'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Search and Filter */}
      <div className="flex space-x-4">
        <div className="flex-1">
                     <input
             type="text"
             placeholder="Search batches by ID or status..."
             value={searchTerm}
             onChange={(e) => setSearchTerm(e.target.value)}
             className="w-full px-4 py-2 border border-gray-300 rounded-lg bg-yellow-50 focus:outline-none focus:ring-2 focus:ring-blue-500"
           />
        </div>
        <div className="text-sm text-gray-600 flex items-center">
          {filteredBatches.length} of {batches.length} batches
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          {error}
        </div>
      )}

      {/* Batches List */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Batch ID
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Folder
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Status
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Progress
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Created
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {filteredBatches.map((batch) => (
                <tr
                  key={batch.id}
                  className={`hover:bg-gray-50 cursor-pointer ${
                    selectedBatch?.id === batch.id ? 'bg-blue-50' : ''
                  }`}
                  onClick={() => handleBatchSelect(batch)}
                >
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-medium text-gray-900">
                      {batch.id.substring(0, 8)}...
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    {getFolderName(batch.folder_id)}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap">
                    <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(batch.status)}`}>
                      {batch.status}
                    </span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    <div className="flex items-center space-x-2">
                      <span>{batch.processed_files}/{batch.total_files}</span>
                      <div className="w-20 bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${getProgressPercentage(batch)}%` }}
                        ></div>
                      </div>
                      <span className="text-xs text-gray-500">{getProgressPercentage(batch)}%</span>
                    </div>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                    {new Date(batch.created_at).toLocaleDateString()}
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                    <div className="flex space-x-2">
                      {batch.status === 'pending' && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            startBatch(batch.id);
                          }}
                          className="text-green-600 hover:text-green-900 transition-colors"
                        >
                          Start
                        </button>
                      )}
                      {batch.status === 'processing' && (
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            stopBatch(batch.id);
                          }}
                          className="text-red-600 hover:text-red-900 transition-colors"
                        >
                          Stop
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
        {filteredBatches.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            {searchTerm ? 'No batches found matching your search.' : 'No batches found.'}
          </div>
        )}
      </div>

      {/* Selected Batch Details */}
      {selectedBatch && (
        <div className="bg-white p-6 rounded-lg shadow-md border">
          <h3 className="text-lg font-semibold mb-4">Batch Details</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Batch ID</label>
              <p className="text-sm text-gray-900 font-mono">{selectedBatch.id}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Status</label>
              <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(selectedBatch.status)}`}>
                {selectedBatch.status}
              </span>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Folder</label>
              <p className="text-sm text-gray-900">{getFolderName(selectedBatch.folder_id)}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Created</label>
              <p className="text-sm text-gray-900">
                {new Date(selectedBatch.created_at).toLocaleString()}
              </p>
            </div>
            {selectedBatch.started_at && (
              <div>
                <label className="block text-sm font-medium text-gray-700">Started</label>
                <p className="text-sm text-gray-900">
                  {new Date(selectedBatch.started_at).toLocaleString()}
                </p>
              </div>
            )}
            {selectedBatch.completed_at && (
              <div>
                <label className="block text-sm font-medium text-gray-700">Completed</label>
                <p className="text-sm text-gray-900">
                  {new Date(selectedBatch.completed_at).toLocaleString()}
                </p>
              </div>
            )}
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700">Progress</label>
              <div className="grid grid-cols-3 gap-4 mt-2">
                <div className="bg-gray-50 p-3 rounded-lg text-center">
                  <div className="text-2xl font-bold text-blue-600">{selectedBatch.total_files}</div>
                  <div className="text-sm text-gray-600">Total Files</div>
                </div>
                <div className="bg-gray-50 p-3 rounded-lg text-center">
                  <div className="text-2xl font-bold text-green-600">{selectedBatch.processed_files}</div>
                  <div className="text-sm text-gray-600">Processed</div>
                </div>
                <div className="bg-gray-50 p-3 rounded-lg text-center">
                  <div className="text-2xl font-bold text-red-600">{selectedBatch.failed_files}</div>
                  <div className="text-sm text-gray-600">Failed</div>
                </div>
              </div>
              <div className="mt-3">
                <div className="w-full bg-gray-200 rounded-full h-3">
                  <div 
                    className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                    style={{ width: `${getProgressPercentage(selectedBatch)}%` }}
                  ></div>
                </div>
                <div className="text-center mt-1 text-sm text-gray-600">
                  {getProgressPercentage(selectedBatch)}% Complete
                </div>
              </div>
            </div>
            {selectedBatch.errors && selectedBatch.errors.length > 0 && (
              <div className="md:col-span-2">
                <label className="block text-sm font-medium text-gray-700">Errors</label>
                <div className="mt-2 space-y-1">
                  {selectedBatch.errors.map((error, index) => (
                    <div key={index} className="text-sm text-red-600 bg-red-50 p-2 rounded">
                      {error}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
