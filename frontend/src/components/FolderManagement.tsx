/**
 * Folder Management Component for Enhanced DataFin
 * 
 * This component provides a comprehensive interface for managing folders,
 * including creating, viewing, and organizing folders for clients.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Folder, FolderCreateRequest, Client } from '../types/enhanced';
import { FaEye, FaFolder, FaTrash, FaTimes, FaSearch, FaFileAlt, FaPlay, FaList } from 'react-icons/fa';
import { useAppContext } from '../context/AppContext';

interface FolderManagementProps {
  selectedClient?: Client | null;
  onFolderSelect?: (folder: Folder) => void;
  onClientChange?: (client: Client) => void;
}

export const FolderManagement: React.FC<FolderManagementProps> = ({ 
  selectedClient, 
  onFolderSelect,
  onClientChange
}) => {
  const navigate = useNavigate();
  const { state, setSelectedFolder: setGlobalFolder, setFolders: setGlobalFolders } = useAppContext();
  const [folders, setFolders] = useState<Folder[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedFolder, setSelectedFolder] = useState<Folder | null>(state.selectedFolder || null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [modalFolder, setModalFolder] = useState<Folder | null>(null);

  // Form state
  const [formData, setFormData] = useState<FolderCreateRequest>({
    name: '',
    client_id: '',
    description: ''
  });

  const fetchClients = useCallback(async () => {
    try {
      const response = await fetch('/api/clients');
      if (!response.ok) {
        throw new Error('Failed to fetch clients');
      }
      const data = await response.json();
      setClients(data);
    } catch (err) {
      console.error('Failed to fetch clients:', err);
    }
  }, []);

  const fetchFolders = useCallback(async (clientId?: string) => {
    try {
      setLoading(true);
      setError(null);
      
      const url = clientId 
        ? `/api/folders?client_id=${clientId}`
        : '/api/folders';
      
      const response = await fetch(url);
      if (!response.ok) {
        throw new Error('Failed to fetch folders');
      }
      
      const data = await response.json();
      setFolders(data);
      setGlobalFolders(data);
      
      // Auto-select first folder if available and no folder is currently selected
      if (data.length > 0 && !selectedFolder) {
        const firstFolder = data[0];
        setSelectedFolder(firstFolder);
        setGlobalFolder(firstFolder);
        if (onFolderSelect) {
          onFolderSelect(firstFolder);
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch folders');
    } finally {
      setLoading(false);
    }
  }, [selectedFolder, onFolderSelect]);

  useEffect(() => {
    fetchClients();
  }, [fetchClients]);

  useEffect(() => {
    if (selectedClient) {
      // Update form data with selected client
      setFormData(prev => ({
        ...prev,
        client_id: selectedClient.id
      }));
      // Fetch folders for the selected client
      fetchFolders(selectedClient.id);
    }
    // Don't fetch all folders if no client is selected
  }, [selectedClient, fetchFolders]);

  // Sync with global state
  useEffect(() => {
    if (state.selectedFolder && state.selectedFolder !== selectedFolder) {
      setSelectedFolder(state.selectedFolder);
    }
  }, [state.selectedFolder, selectedFolder]);

  const createFolder = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.client_id) {
      setError('Please select a client');
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/folders', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });
      
      if (!response.ok) {
        throw new Error('Failed to create folder');
      }
      
      const newFolder = await response.json();
      setFolders([newFolder, ...folders]);
      setShowCreateForm(false);
      resetForm();
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create folder');
    } finally {
      setLoading(false);
    }
  };

  const deleteFolder = async (folderId: string) => {
    if (!confirm('Are you sure you want to delete this folder? This will also delete all files in the folder.')) {
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`/api/folders/${folderId}`, {
        method: 'DELETE',
      });
      
      if (!response.ok) {
        throw new Error('Failed to delete folder');
      }
      
      setFolders(folders.filter(folder => folder.id !== folderId));
      if (selectedFolder?.id === folderId) {
        setSelectedFolder(null);
      }
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete folder');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      client_id: selectedClient?.id || '',
      description: ''
    });
  };

  const filteredFolders = folders.filter(folder =>
    folder.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (folder.description && folder.description.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const handleFolderSelect = (folder: Folder) => {
    setSelectedFolder(folder);
    setGlobalFolder(folder);
    onFolderSelect?.(folder);
  };

  const handleViewDetails = (folder: Folder, e: React.MouseEvent) => {
    e.stopPropagation();
    setModalFolder(folder);
    setShowDetailsModal(true);
  };

  const handleDelete = (folder: Folder, e: React.MouseEvent) => {
    e.stopPropagation();
    deleteFolder(folder.id);
  };

  const handleClientChange = (client: Client) => {
    // Update the selected client and fetch folders for this client
    setSelectedFolder(null); // Clear selected folder
    // Note: We don't update selectedClient here as it's controlled by the parent component
    // The dropdown will reflect the selectedClient prop value
    fetchFolders(client.id);
  };

  const handleViewFiles = (folder: Folder, e: React.MouseEvent) => {
    e.stopPropagation();
    // Navigate to files page with folder and client context
    navigate('/files', {
      state: {
        selectedFolder: folder,
        selectedClient: selectedClient,
        folderId: folder.id,
        folderName: folder.name,
        clientId: selectedClient?.id,
        clientName: selectedClient?.name
      }
    });
  };

  const handleTriggerProcessing = (folder: Folder, e: React.MouseEvent) => {
    e.stopPropagation();
    
    // Create a batch processing job for the folder
    const createBatchJob = async () => {
      try {
        const response = await fetch('/api/batch-jobs', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            folder_id: folder.id,
            client_id: folder.client_id,
            description: `Batch processing for folder: ${folder.name}`,
            agent_workflow: 'standard_processing'
          }),
        });

        if (!response.ok) {
          throw new Error('Failed to create batch job');
        }

        const result = await response.json();
        console.log('Batch processing started for folder:', folder.name, 'Job ID:', result.id);
        
        // Show success message
        alert(`Batch processing started for folder "${folder.name}". Job ID: ${result.id}`);
        
        // Optionally refresh the folders list to show updated status
        // fetchFolders();
        
      } catch (error) {
        console.error('Failed to start batch processing:', error);
        alert(`Failed to start batch processing: ${error instanceof Error ? error.message : 'Unknown error'}`);
      }
    };

    // Confirm before starting batch processing
    if (confirm(`Start batch processing for folder "${folder.name}"? This will process all files in the folder.`)) {
      createBatchJob();
    }
  };

  const closeModal = () => {
    setShowDetailsModal(false);
    setModalFolder(null);
  };

  const getClientName = (clientId: string) => {
    const client = clients.find(c => c.id === clientId);
    return client?.name || 'Unknown Client';
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800';
      case 'archived':
        return 'bg-gray-100 text-gray-800';
      default:
        return 'bg-blue-100 text-blue-800';
    }
  };

  if (loading && folders.length === 0) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-2">Loading folders...</span>
      </div>
    );
  }

  return (
    <div className="space-y-4">
             {/* Header */}
       <div className="flex justify-between items-center">
         <div className="text-left">
           <h2 className="text-2xl font-bold text-gray-900">Folder Management</h2>
           <p className="text-sm text-gray-600">Organize and manage your document folders.</p>
         </div>
         <button
           onClick={() => setShowCreateForm(!showCreateForm)}
           className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg transition-all duration-200 text-sm font-medium shadow-sm hover:shadow-md hover:-translate-y-0.5 active:translate-y-0"
         >
           Create New Folder
         </button>
       </div>

      {/* Create Folder Form */}
      {showCreateForm && (
        <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-200">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-semibold text-gray-900">Create New Folder</h3>
            <button
              onClick={() => setShowCreateForm(false)}
              className="text-gray-400 hover:text-gray-600 transition-colors p-1"
              title="Close form"
            >
              {FaTimes({ size: 20 })}
            </button>
          </div>
          <form onSubmit={createFolder} className="space-y-3">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div>
                <label htmlFor="folder-name" className="block text-xs font-medium text-gray-700 mb-1">
                  Folder Name *
                </label>
                <input
                  id="folder-name"
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
                  placeholder="Enter folder name"
                />
              </div>
              
              <div>
                <label htmlFor="folder-client" className="block text-xs font-medium text-gray-700 mb-1">
                  Client *
                </label>
                <select
                  id="folder-client"
                  required
                  value={formData.client_id}
                  onChange={(e) => setFormData({ ...formData, client_id: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
                >
                  <option value="">Select a client</option>
                  {clients.map(client => (
                    <option key={client.id} value={client.id}>
                      {client.name}
                    </option>
                  ))}
                </select>
              </div>
              
              <div className="md:col-span-2">
                <label htmlFor="folder-description" className="block text-xs font-medium text-gray-700 mb-1">
                  Description
                </label>
                <textarea
                  id="folder-description"
                  value={formData.description || ''}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
                  placeholder="Enter folder description"
                  rows={3}
                />
              </div>
            </div>
            
            <div className="flex justify-end space-x-3 pt-2">
              <button
                type="button"
                onClick={resetForm}
                className="px-4 py-2 text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50 hover:border-gray-400 transition-all duration-200 text-sm font-medium"
              >
                Reset
              </button>
              <button
                type="submit"
                disabled={loading}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-all duration-200 disabled:opacity-50 text-sm font-medium shadow-sm hover:shadow-md"
              >
                {loading ? 'Creating...' : 'Create Folder'}
              </button>
            </div>
          </form>
        </div>
      )}

            {/* Client Selection Pane */}
      <div className="bg-gray-300 p-3 rounded-xl shadow-sm border border-gray-400">
        <div className="space-y-3">
          {/* Top Row - Dropdown and Address */}
          <div className="flex items-end gap-4">
            <div className="flex-1">
              <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">Select Client</label>
              <select
                value={selectedClient?.id || ''}
                onChange={(e) => {
                  const client = clients.find(c => c.id === e.target.value);
                  if (client) {
                    // Update the selected client and fetch folders
                    handleClientChange(client);
                  }
                }}
                className="w-full px-3 py-1.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm bg-white"
              >
                <option value="">Select a client</option>
                {clients.map(client => (
                  <option key={client.id} value={client.id}>
                    {client.name}
                  </option>
                ))}
              </select>
            </div>
            
            {selectedClient && (
              <div className="flex-1">
                <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">Address</label>
                <div className="px-2 py-1.5 bg-white border border-gray-200 rounded text-xs text-gray-500">
                  {selectedClient.address || '-'}
                </div>
              </div>
            )}
          </div>
          
                     {/* Bottom Row - Contact Information */}
           {selectedClient && selectedClient.contact_info && Object.keys(selectedClient.contact_info).length > 0 && (
             <div className="grid grid-cols-3 gap-3">
               {/* Contact Person */}
               {selectedClient.contact_info.contact_person && (
                 <div>
                   <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">
                     Contact Person
                   </label>
                   <div className="px-2 py-1.5 bg-white border border-gray-200 rounded text-xs text-gray-900">
                     {String(selectedClient.contact_info.contact_person)}
                   </div>
                 </div>
               )}
               
               {/* Phone */}
               {selectedClient.contact_info.phone && (
                 <div>
                   <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">
                     Phone
                   </label>
                   <div className="px-2 py-1.5 bg-white border border-gray-200 rounded text-xs text-gray-900">
                     {String(selectedClient.contact_info.phone)}
                   </div>
                 </div>
               )}
               
               {/* Email */}
               {selectedClient.contact_info.email && (
                 <div>
                   <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">
                     Email
                   </label>
                   <div className="px-2 py-1.5 bg-white border border-gray-200 rounded text-xs text-gray-900">
                     {String(selectedClient.contact_info.email)}
                   </div>
                 </div>
               )}
             </div>
           )}
        </div>
      </div>

       {/* Search and Filter */}
       <div className="flex space-x-3">
         <div className="flex-1 relative">
           <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
             {FaSearch({ size: 16, color: "#9CA3AF" })}
           </div>
                       <input
              type="text"
              placeholder="Search folders by name or description..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-lg bg-yellow-50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
            />
         </div>
         <div className="text-xs text-gray-600 flex items-center bg-gray-100 px-3 py-2 rounded-lg">
           {selectedClient ? `${filteredFolders.length} of ${folders.length} folders` : 'Select a client to view folders'}
         </div>
       </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm flex items-center">
          <div className="flex-shrink-0 w-5 h-5 bg-red-200 rounded-full flex items-center justify-center mr-3">
            <span className="text-red-600 text-xs font-bold">!</span>
          </div>
          <span>{error}</span>
        </div>
      )}

      {/* Folders List */}
             <div className="bg-white rounded-xl shadow-lg border-2 border-gray-300 overflow-hidden">
         <div className="overflow-x-auto" style={{ maxHeight: '400px' }}>
           <table className="min-w-full divide-y divide-gray-300">
                         <thead className="bg-gray-900 sticky top-0 shadow-sm">
               <tr>
                 <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                   Folder Name
                 </th>
                 <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                   Description
                 </th>
                 <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                   Status
                 </th>
                 <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                   Files Count
                 </th>
                 <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                   Processing Status
                 </th>
                 <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                   Created
                 </th>
                 <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                   Actions
                 </th>
               </tr>
             </thead>
                         <tbody className="bg-white divide-y divide-gray-300">
              {filteredFolders.map((folder, index) => (
                <tr
                  key={folder.id}
                  className={`hover:bg-blue-50 cursor-pointer transition-all duration-200 ${
                    selectedFolder?.id === folder.id 
                      ? 'bg-blue-100 border-l-4 border-l-blue-500 shadow-sm' 
                      : index % 2 === 0 
                        ? 'bg-white' 
                        : 'bg-gray-50'
                  }`}
                  onClick={() => handleFolderSelect(folder)}
                >
                                     <td className="px-3 py-2 whitespace-nowrap">
                     <div className="text-xs font-medium text-gray-900">{folder.name}</div>
                   </td>
                   <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-500">
                     {folder.description || 'No description'}
                   </td>
                   <td className="px-3 py-2 whitespace-nowrap">
                     <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${getStatusColor(folder.status)}`}>
                       {folder.status}
                     </span>
                   </td>
                   <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                     <span className="font-medium">{folder.total_files}</span>
                   </td>
                   <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                     <div className="flex items-center space-x-2">
                       <span>{folder.processed_files}/{folder.total_files}</span>
                       {folder.total_files > 0 && (
                         <div className="w-16 bg-gray-200 rounded-full h-2">
                           <div 
                             className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                             style={{ width: `${(folder.processed_files / folder.total_files) * 100}%` }}
                           ></div>
                         </div>
                       )}
                     </div>
                   </td>
                   <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-500">
                     {new Date(folder.created_at).toLocaleDateString()}
                   </td>
                   <td className="px-3 py-2 whitespace-nowrap text-xs font-medium">
                     <div className="flex space-x-1">
                       <button
                         onClick={(e) => handleViewFiles(folder, e)}
                         title="View Files"
                         className="text-blue-600 hover:text-blue-800 hover:bg-blue-50 transition-all duration-200 p-2 rounded-md group"
                       >
                         {FaList({ size: 14 })}
                         <span className="sr-only">View Files</span>
                       </button>
                       <button
                         onClick={(e) => handleTriggerProcessing(folder, e)}
                         title="Trigger Processing"
                         className="text-green-600 hover:text-green-800 hover:bg-green-50 transition-all duration-200 p-2 rounded-md group"
                       >
                         {FaPlay({ size: 14 })}
                         <span className="sr-only">Trigger Processing</span>
                       </button>
                       <button
                         onClick={(e) => handleDelete(folder, e)}
                         title="Delete"
                         className="text-red-600 hover:text-red-800 hover:bg-red-50 transition-all duration-200 p-2 rounded-md group"
                       >
                         {FaTrash({ size: 14 })}
                         <span className="sr-only">Delete</span>
                       </button>
                     </div>
                   </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        
                 {filteredFolders.length === 0 && (
           <div className="text-center py-12">
             <div className="mx-auto w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mb-4">
               {FaFileAlt({ size: 24, color: "#9CA3AF" })}
             </div>
             <h3 className="text-lg font-medium text-gray-900 mb-2">
               {!selectedClient ? 'Please select a client to view folders' : 
                 searchTerm ? 'No folders found' : 'No folders yet'}
             </h3>
             <p className="text-gray-500 text-sm mb-4">
               {!selectedClient 
                 ? 'Select a client from the dropdown above to see their folders.'
                 : searchTerm 
                   ? `No folders match "${searchTerm}". Try adjusting your search terms.`
                   : 'Get started by adding your first folder using the button above.'
               }
             </p>
             {selectedClient && !searchTerm && (
               <button
                 onClick={() => setShowCreateForm(true)}
                 className="inline-flex items-center px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md transition-colors duration-200"
               >
                 Add Your First Folder
               </button>
             )}
           </div>
         )}
      </div>

      {/* Folder Details Modal */}
      {showDetailsModal && modalFolder && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto border border-gray-100">
            {/* Modal Header */}
            <div className="flex justify-between items-center p-6 border-b border-gray-200 bg-gradient-to-r from-gray-50 to-white">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                  {FaFolder({ size: 16, color: "#2563eb" })}
                </div>
                <h3 className="text-xl font-bold text-gray-900">Folder Details</h3>
              </div>
              <button
                onClick={closeModal}
                className="text-gray-400 hover:text-gray-600 hover:bg-gray-100 transition-all duration-200 p-2 rounded-lg"
                title="Close"
              >
                {FaTimes({ size: 20 })}
              </button>
            </div>

            {/* Modal Content */}
            <div className="p-8">
              <div className="space-y-6">
                {/* Basic Information Section */}
                <div>
                  <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                    <div className="w-1 h-6 bg-blue-500 rounded-full"></div>
                    Basic Information
                  </h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Name</label>
                      <p className="text-base text-gray-900 font-medium bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        {modalFolder.name}
                      </p>
                    </div>
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Client</label>
                      <p className="text-base text-gray-900 bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        {getClientName(modalFolder.client_id)}
                      </p>
                    </div>
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Status</label>
                      <div className="bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        <span className={`inline-flex px-3 py-1 text-sm font-semibold rounded-full ${getStatusColor(modalFolder.status)}`}>
                          {modalFolder.status}
                        </span>
                      </div>
                    </div>
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Created</label>
                      <p className="text-base text-gray-900 bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        {new Date(modalFolder.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Description Section */}
                {modalFolder.description && (
                  <div>
                    <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                      <div className="w-1 h-6 bg-green-500 rounded-full"></div>
                      Description
                    </h4>
                    <div className="bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                      <p className="text-base text-gray-900">{modalFolder.description}</p>
                    </div>
                  </div>
                )}

                {/* File Statistics Section */}
                <div>
                  <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                    <div className="w-1 h-6 bg-purple-500 rounded-full"></div>
                    File Statistics
                  </h4>
                  <div className="bg-gradient-to-r from-blue-50 to-purple-50 p-6 rounded-xl border border-blue-200">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div className="space-y-2">
                        <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Total Files</label>
                        <div className="bg-white px-4 py-3 rounded-lg border border-blue-200 shadow-sm">
                          <p className="text-2xl font-bold text-blue-600">{modalFolder.total_files}</p>
                        </div>
                      </div>
                      <div className="space-y-2">
                        <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Processed Files</label>
                        <div className="bg-white px-4 py-3 rounded-lg border border-blue-200 shadow-sm">
                          <p className="text-2xl font-bold text-green-600">{modalFolder.processed_files}</p>
                        </div>
                      </div>
                    </div>
                    {modalFolder.total_files > 0 && (
                      <div className="mt-4">
                        <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide mb-2">Progress</label>
                        <div className="bg-white p-4 rounded-lg border border-blue-200 shadow-sm">
                          <div className="w-full bg-gray-200 rounded-full h-3">
                            <div 
                              className="bg-gradient-to-r from-blue-500 to-green-500 h-3 rounded-full transition-all duration-300"
                              style={{ width: `${(modalFolder.processed_files / modalFolder.total_files) * 100}%` }}
                            ></div>
                          </div>
                          <div className="flex justify-between text-sm text-gray-600 mt-2">
                            <span>0%</span>
                            <span>{Math.round((modalFolder.processed_files / modalFolder.total_files) * 100)}%</span>
                            <span>100%</span>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </div>

            {/* Modal Footer */}
            <div className="flex justify-end p-6 border-t border-gray-200 bg-gray-50">
              <button
                onClick={closeModal}
                className="px-6 py-3 bg-gray-600 hover:bg-gray-700 text-white rounded-lg transition-all duration-200 text-sm font-medium shadow-sm hover:shadow-md hover:-translate-y-0.5 active:translate-y-0"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
