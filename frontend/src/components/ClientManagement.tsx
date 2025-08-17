/**
 * Client Management Component for Enhanced DataFin
 * 
 * This component provides a comprehensive interface for managing clients,
 * including creating, viewing, editing, and deleting client records.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Client, ClientCreateRequest } from '../types/enhanced';
import { FaEye, FaFolder, FaTrash, FaTimes, FaSearch, FaSort, FaSortUp, FaSortDown, FaFileAlt } from 'react-icons/fa';
import { useAppContext } from '../context/AppContext';

interface ClientManagementProps {
  onClientSelect?: (client: Client) => void;
}

export const ClientManagement: React.FC<ClientManagementProps> = ({ onClientSelect }) => {
  const navigate = useNavigate();
  const { state, setSelectedClient: setGlobalClient, setClients: setGlobalClients } = useAppContext();
  const [clients, setClients] = useState<Client[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [selectedClient, setSelectedClient] = useState<Client | null>(state.selectedClient);
  const [searchTerm, setSearchTerm] = useState('');
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [modalClient, setModalClient] = useState<Client | null>(null);

  // Form state
  const [formData, setFormData] = useState<ClientCreateRequest>({
    name: '',
    gstin: '',
    pan: '',
    address: '',
    contact_info: {}
  });

  const fetchClients = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/clients');
      
      if (!response.ok) {
        throw new Error('Failed to fetch clients');
      }
      
      const data = await response.json();
      setClients(data);
      setGlobalClients(data);
      
      // Auto-select first client if available and no client is currently selected
      if (data.length > 0 && !selectedClient) {
        const firstClient = data[0];
        setSelectedClient(firstClient);
        setGlobalClient(firstClient);
        if (onClientSelect) {
          onClientSelect(firstClient);
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch clients');
    } finally {
      setLoading(false);
    }
  }, [selectedClient, onClientSelect]);

  useEffect(() => {
    fetchClients();
  }, [fetchClients]);

  // Sync with global state
  useEffect(() => {
    if (state.selectedClient && state.selectedClient !== selectedClient) {
      setSelectedClient(state.selectedClient);
    }
  }, [state.selectedClient, selectedClient]);

  const createClient = async (e: React.FormEvent) => {
    e.preventDefault();
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/clients', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });
      
      if (!response.ok) {
        throw new Error('Failed to create client');
      }
      
      const newClient = await response.json();
      setClients([newClient, ...clients]);
      setShowCreateForm(false);
      resetForm();
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create client');
    } finally {
      setLoading(false);
    }
  };

  const deleteClient = async (clientId: string) => {
    if (!confirm('Are you sure you want to delete this client?')) {
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`/api/clients/${clientId}`, {
        method: 'DELETE',
      });
      
      if (!response.ok) {
        throw new Error('Failed to delete client');
      }
      
      setClients(clients.filter(client => client.id !== clientId));
      if (selectedClient?.id === clientId) {
        setSelectedClient(null);
      }
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete client');
    } finally {
      setLoading(false);
    }
  };

  const handleClientSelect = (client: Client) => {
    setSelectedClient(client);
    setGlobalClient(client);
    if (onClientSelect) {
      onClientSelect(client);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      gstin: '',
      pan: '',
      address: '',
      contact_info: {}
    });
  };

  const filteredClients = clients.filter(client =>
    client.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (client.gstin && client.gstin.toLowerCase().includes(searchTerm.toLowerCase())) ||
    (client.pan && client.pan.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const handleViewDetails = (client: Client, e: React.MouseEvent) => {
    e.stopPropagation();
    setModalClient(client);
    setShowDetailsModal(true);
  };

  const handleViewFolders = (client: Client, e: React.MouseEvent) => {
    e.stopPropagation();
    // Navigate to folders page for this client
    navigate('/folders', { 
      state: { 
        selectedClient: client,
        clientId: client.id,
        clientName: client.name 
      } 
    });
  };

  const handleDelete = (client: Client, e: React.MouseEvent) => {
    e.stopPropagation();
    deleteClient(client.id);
  };

  const closeModal = () => {
    setShowDetailsModal(false);
    setModalClient(null);
  };

  return (
    <div className="space-y-4">
             {/* Header */}
       <div className="flex justify-between items-center">
         <div>
           <h2 className="text-2xl font-bold text-gray-900">Client Management</h2>
           <p className="text-sm text-gray-600">Manage your clients and their information.</p>
         </div>
         <button
           onClick={() => setShowCreateForm(!showCreateForm)}
           className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg transition-all duration-200 text-sm font-medium shadow-sm hover:shadow-md hover:-translate-y-0.5 active:translate-y-0"
         >
           Add New Client
         </button>
       </div>

             {/* Create Client Form */}
       {showCreateForm && (
         <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-200">
           <div className="flex items-center justify-between mb-4">
             <h3 className="text-xl font-semibold text-gray-900">Create New Client</h3>
             <button
               onClick={() => setShowCreateForm(false)}
               className="text-gray-400 hover:text-gray-600 transition-colors p-1"
               title="Close form"
             >
               {FaTimes({ size: 20 })}
             </button>
           </div>
          <form onSubmit={createClient} className="space-y-3">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div>
                <label htmlFor="client-name" className="block text-xs font-medium text-gray-700 mb-1">
                  Client Name *
                </label>
                                 <input
                   id="client-name"
                   type="text"
                   required
                   value={formData.name}
                   onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                   className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
                   placeholder="Enter client name"
                 />
              </div>
              
              <div>
                <label htmlFor="client-gstin" className="block text-xs font-medium text-gray-700 mb-1">
                  GSTIN
                </label>
                                 <input
                   id="client-gstin"
                   type="text"
                   value={formData.gstin || ''}
                   onChange={(e) => setFormData({ ...formData, gstin: e.target.value })}
                   className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
                   placeholder="Enter GSTIN"
                 />
              </div>
              
              <div>
                <label htmlFor="client-pan" className="block text-xs font-medium text-gray-700 mb-1">
                  PAN
                </label>
                                 <input
                   id="client-pan"
                   type="text"
                   value={formData.pan || ''}
                   onChange={(e) => setFormData({ ...formData, pan: e.target.value })}
                   className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
                   placeholder="Enter PAN"
                 />
              </div>
              
              <div>
                <label htmlFor="client-address" className="block text-xs font-medium text-gray-700 mb-1">
                  Address
                </label>
                                 <textarea
                   id="client-address"
                   value={formData.address || ''}
                   onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                   className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
                   placeholder="Enter address"
                   rows={2}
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
                 {loading ? 'Creating...' : 'Create Client'}
               </button>
             </div>
          </form>
        </div>
      )}

             {/* Search and Filter */}
       <div className="flex space-x-3">
         <div className="flex-1 relative">
           <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
             {FaSearch({ size: 16, color: "#9CA3AF" })}
           </div>
                       <input
              type="text"
              placeholder="Search clients by name, GSTIN, or PAN..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-lg bg-yellow-50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
            />
         </div>
         <div className="text-xs text-gray-600 flex items-center bg-gray-100 px-3 py-2 rounded-lg">
           {filteredClients.length} of {clients.length} clients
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

             {/* Clients List */}
               <div className="bg-white rounded-xl shadow-lg border-2 border-gray-300 overflow-hidden">
          <div className="overflow-x-auto" style={{ maxHeight: '400px' }}>
           <table className="min-w-full divide-y divide-gray-300">
                                                   <thead className="bg-gray-900 sticky top-0 shadow-sm">
               <tr>
                                   <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    Client Name
                  </th>
                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    GSTIN
                  </th>
                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    PAN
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
               {filteredClients.map((client, index) => (
                 <tr
                   key={client.id}
                   className={`hover:bg-blue-50 cursor-pointer transition-all duration-200 ${
                     selectedClient?.id === client.id 
                       ? 'bg-blue-100 border-l-4 border-l-blue-500 shadow-sm' 
                       : index % 2 === 0 
                         ? 'bg-white' 
                         : 'bg-gray-50'
                   }`}
                   onClick={() => handleClientSelect(client)}
                 >
                  <td className="px-3 py-2 whitespace-nowrap">
                    <div className="text-xs font-medium text-gray-900">{client.name}</div>
                    {client.address && (
                      <div className="text-xs text-gray-500 truncate max-w-xs">
                        {client.address}
                      </div>
                    )}
                  </td>
                  <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                    {client.gstin || '-'}
                  </td>
                  <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                    {client.pan || '-'}
                  </td>
                  <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-500">
                    {new Date(client.created_at).toLocaleDateString()}
                  </td>
                                     <td className="px-3 py-2 whitespace-nowrap text-xs font-medium">
                     <div className="flex space-x-1">
                       <button
                         onClick={(e) => handleViewDetails(client, e)}
                         title="View Details"
                         className="text-blue-600 hover:text-blue-800 hover:bg-blue-50 transition-all duration-200 p-2 rounded-md group"
                       >
                         {FaEye({ size: 14 })}
                         <span className="sr-only">View Details</span>
                       </button>
                       <button
                         onClick={(e) => handleViewFolders(client, e)}
                         title="View Folders"
                         className="text-green-600 hover:text-green-800 hover:bg-green-50 transition-all duration-200 p-2 rounded-md group"
                       >
                         {FaFolder({ size: 14 })}
                         <span className="sr-only">View Folders</span>
                       </button>
                       <button
                         onClick={(e) => handleDelete(client, e)}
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
        
                 {filteredClients.length === 0 && (
           <div className="text-center py-12">
             <div className="mx-auto w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mb-4">
               {FaFileAlt({ size: 24, color: "#9CA3AF" })}
             </div>
             <h3 className="text-lg font-medium text-gray-900 mb-2">
               {searchTerm ? 'No clients found' : 'No clients yet'}
             </h3>
             <p className="text-gray-500 text-sm mb-4">
               {searchTerm 
                 ? `No clients match "${searchTerm}". Try adjusting your search terms.`
                 : 'Get started by adding your first client using the button above.'
               }
             </p>
             {!searchTerm && (
               <button
                 onClick={() => setShowCreateForm(true)}
                 className="inline-flex items-center px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md transition-colors duration-200"
               >
                 Add Your First Client
               </button>
             )}
           </div>
         )}
      </div>

             {/* Client Details Modal */}
       {showDetailsModal && modalClient && (
         <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
           <div className="bg-white rounded-xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto border border-gray-100">
             {/* Modal Header */}
             <div className="flex justify-between items-center p-4 border-b border-gray-200 bg-gradient-to-r from-gray-50 to-white">
               <div className="flex items-center gap-2">
                 <div className="w-6 h-6 bg-blue-100 rounded-lg flex items-center justify-center">
                   {FaFileAlt({ size: 14, color: "#2563eb" })}
                 </div>
                 <h3 className="text-lg font-bold text-gray-900">Client Details</h3>
               </div>
               <button
                 onClick={closeModal}
                 className="text-gray-400 hover:text-gray-600 hover:bg-gray-100 transition-all duration-200 p-1.5 rounded-lg"
                 title="Close"
               >
                 {FaTimes({ size: 18 })}
               </button>
             </div>

                         {/* Modal Content */}
             <div className="p-4">
               <div className="space-y-4">
                 {/* Basic Information Section */}
                 <div>
                   <h4 className="text-base font-semibold text-gray-900 mb-3 flex items-center gap-2">
                     <div className="w-1 h-4 bg-blue-500 rounded-full"></div>
                     Basic Information
                   </h4>
                   <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                     <div className="space-y-1">
                       <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide">Name</label>
                       <p className="text-sm text-gray-900 font-medium bg-gray-50 px-3 py-2 rounded-lg border border-gray-200">
                         {modalClient.name}
                       </p>
                     </div>
                     <div className="space-y-1">
                       <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide">GSTIN</label>
                       <p className="text-sm text-gray-900 bg-gray-50 px-3 py-2 rounded-lg border border-gray-200">
                         {modalClient.gstin || 'Not provided'}
                       </p>
                     </div>
                     <div className="space-y-1">
                       <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide">PAN</label>
                       <p className="text-sm text-gray-900 bg-gray-50 px-3 py-2 rounded-lg border border-gray-200">
                         {modalClient.pan || 'Not provided'}
                       </p>
                     </div>
                     <div className="space-y-1">
                       <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide">Created</label>
                       <p className="text-sm text-gray-900 bg-gray-50 px-3 py-2 rounded-lg border border-gray-200">
                         {new Date(modalClient.created_at).toLocaleString()}
                       </p>
                     </div>
                   </div>
                 </div>

                 {/* Address Section */}
                 {modalClient.address && (
                   <div>
                     <h4 className="text-base font-semibold text-gray-900 mb-3 flex items-center gap-2">
                       <div className="w-1 h-4 bg-green-500 rounded-full"></div>
                       Address
                     </h4>
                     <div className="bg-gray-50 px-3 py-2 rounded-lg border border-gray-200">
                       <p className="text-sm text-gray-900">{modalClient.address}</p>
                     </div>
                   </div>
                 )}

                 {/* Contact Information Section */}
                 {modalClient.contact_info && Object.keys(modalClient.contact_info).length > 0 && (
                   <div>
                     <h4 className="text-base font-semibold text-gray-900 mb-3 flex items-center gap-2">
                       <div className="w-1 h-4 bg-purple-500 rounded-full"></div>
                       Contact Information
                     </h4>
                     <div className="bg-gradient-to-r from-blue-50 to-purple-50 p-4 rounded-xl border border-blue-200">
                       <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                         {Object.entries(modalClient.contact_info).map(([key, value]) => (
                           <div key={key} className="space-y-1">
                             <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide">
                               {key.replace('_', ' ')}
                             </label>
                             <p className="text-sm text-gray-900 font-medium bg-white px-3 py-2 rounded-lg border border-blue-200 shadow-sm">
                               {String(value)}
                             </p>
                           </div>
                         ))}
                       </div>
                     </div>
                   </div>
                 )}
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
