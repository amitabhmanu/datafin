/**
 * File Management Component for Enhanced DataFin
 * 
 * This component provides a comprehensive interface for managing files,
 * including uploading, viewing, and organizing files within folders.
 */

import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import type { File, Folder, Client } from '../types/enhanced';
import { useAppContext } from '../context/AppContext';
import { FaEye, FaFile, FaTrash, FaTimes, FaSearch, FaFileAlt, FaUpload, FaDownload, FaList, FaFolder, FaCog } from 'react-icons/fa';

// Define FileCreateRequest interface locally since it's not in the types
interface FileCreateRequest {
  name: string;
  folder_id: string;
  description?: string;
  file_type: string;
  file_size: number;
}

interface FileManagementProps {
  selectedFolder?: Folder | null;
  selectedClient?: Client | null;
  onFileSelect?: (file: File) => void;
  onClientChange?: (client: Client) => void;
  onFolderChange?: (folder: Folder) => void;
}

export const FileManagement: React.FC<FileManagementProps> = ({ 
  selectedFolder, 
  selectedClient,
  onFileSelect,
  onClientChange,
  onFolderChange
}) => {
  const navigate = useNavigate();
  const location = useLocation();
  const { state, setSelectedClient: setGlobalClient, setSelectedFolder: setGlobalFolder, setFiles: setGlobalFiles } = useAppContext();
  const [files, setFiles] = useState<File[]>([]);
  const [folders, setFolders] = useState<Folder[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showUploadForm, setShowUploadForm] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [showDetailsModal, setShowDetailsModal] = useState(false);
  const [modalFile, setModalFile] = useState<File | null>(null);
  const [isDragOver, setIsDragOver] = useState(false);

  // Form state
  const [formData, setFormData] = useState<FileCreateRequest>({
    name: '',
    folder_id: '',
    description: '',
    file_type: '',
    file_size: 0
  });

  // Get navigation state
  useEffect(() => {
    if (location.state?.selectedFolder) {
      // Note: We can't set selectedFolder directly as it's a prop
      // The parent component should handle this
    }
    if (location.state?.selectedClient) {
      // Note: We can't set selectedClient directly as it's a prop
      // The parent component should handle this
    }
  }, [location.state]);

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

  useEffect(() => {
    fetchClients();
    fetchFolders();
  }, [fetchClients, fetchFolders]);

  const fetchFiles = useCallback(async (folderId?: string) => {
    try {
      setLoading(true);
      setError(null);
      
      const url = folderId 
        ? `/api/folders/${folderId}/files`
        : '/api/files';
      
      const response = await fetch(url);
      if (!response.ok) {
        throw new Error('Failed to fetch files');
      }
      
      const data = await response.json();
      setFiles(data);
      
      // Auto-select first file if available and no file is currently selected
      if (data.length > 0 && !selectedFile) {
        const firstFile = data[0];
        setSelectedFile(firstFile);
        if (onFileSelect) {
          onFileSelect(firstFile);
        }
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch files');
    } finally {
      setLoading(false);
    }
  }, [selectedFile, onFileSelect]);

  useEffect(() => {
    if (selectedFolder) {
      // Update form data with selected folder
      setFormData(prev => ({
        ...prev,
        folder_id: selectedFolder.id
      }));
      // Fetch files for the selected folder
      fetchFiles(selectedFolder.id);
    }
  }, [selectedFolder, fetchFiles]);

  const uploadFile = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.folder_id) {
      setError('Please select a folder');
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch('/api/files/upload', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });
      
      if (!response.ok) {
        throw new Error('Failed to upload file');
      }
      
      const newFile = await response.json();
      setFiles([newFile, ...files]);
      setShowUploadForm(false);
      resetForm();
      
    } catch (err) {
      let errorMessage = 'Failed to upload file';
      
      if (err instanceof Error) {
        // Check for specific error messages
        if (err.message.includes('already exists') || err.message.includes('Duplicate')) {
          errorMessage = 'This file already exists in the selected folder. Duplicate uploads are not allowed.';
        } else if (err.message.includes('Failed to upload')) {
          errorMessage = err.message;
        } else {
          errorMessage = err.message;
        }
      }
      
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  const deleteFile = async (fileId: string) => {
    if (!confirm('Are you sure you want to delete this file? This action cannot be undone.')) {
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      const response = await fetch(`/api/files/${fileId}`, {
        method: 'DELETE',
      });
      
      if (!response.ok) {
        throw new Error('Failed to delete file');
      }
      
      setFiles(files.filter(file => file.id !== fileId));
      if (selectedFile?.id === fileId) {
        setSelectedFile(null);
      }
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete file');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      folder_id: selectedFolder?.id || '',
      description: '',
      file_type: '',
      file_size: 0
    });
  };

  const filteredFiles = files.filter(file =>
    file.filename.toLowerCase().includes(searchTerm.toLowerCase()) ||
    (file.metadata?.description && file.metadata.description.toLowerCase().includes(searchTerm.toLowerCase()))
  );

  const handleFileSelect = (file: File) => {
    setSelectedFile(file);
    onFileSelect?.(file);
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files.length > 0) {
      processFiles(files);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      processFiles(files);
    }
  };

  const processFiles = async (domFiles: FileList) => {
    if (!selectedFolder) {
      setError('Please select a folder first');
      return;
    }

    if (!selectedClient) {
      setError('Please select a client first');
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const fileArray = Array.from(domFiles);
      
      // Upload each file to the backend
      for (const domFile of fileArray) {
        const formData = new FormData();
        formData.append('file', domFile);
        formData.append('folder_id', selectedFolder.id);
        formData.append('client_id', selectedClient.id);
        
        const response = await fetch('/api/files/upload', {
          method: 'POST',
          body: formData,
        });

        if (!response.ok) {
          const errorText = await response.text();
          let errorMessage = `Failed to upload ${domFile.name}`;
          
          try {
            const errorData = JSON.parse(errorText);
            if (errorData.detail) {
              if (errorData.detail.includes('already exists') || errorData.detail.includes('Duplicate')) {
                errorMessage = `${domFile.name} already exists in this folder. Duplicate uploads are not allowed.`;
              } else {
                errorMessage = `${domFile.name}: ${errorData.detail}`;
              }
            }
          } catch {
            // If error response is not JSON, use status text
            errorMessage = `Failed to upload ${domFile.name}: ${response.statusText}`;
          }
          
          throw new Error(errorMessage);
        }

        const uploadedFile = await response.json();
        console.log('File uploaded successfully:', uploadedFile);
      }

      // Refresh the files list to show the newly uploaded files
      await fetchFiles(selectedFolder.id);
      setShowUploadForm(false);
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload files');
      console.error('Upload error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetails = (file: File, e: React.MouseEvent) => {
    e.stopPropagation();
    setModalFile(file);
    setShowDetailsModal(true);
  };

  const handleDelete = (file: File, e: React.MouseEvent) => {
    e.stopPropagation();
    deleteFile(file.id);
  };

  const handleFolderChange = (folder: Folder) => {
    // Update the selected folder and fetch files for this folder
    setSelectedFile(null); // Clear selected file
    fetchFiles(folder.id);
  };

  const handleDownload = async (file: File, e: React.MouseEvent) => {
    e.stopPropagation();
    
    try {
      // Show processing state
      setLoading(true);
      setError(null);
      
      // Update file status to processing
      setFiles(prevFiles => 
        prevFiles.map(f => 
          f.id === file.id 
            ? { ...f, processing_status: 'processing' }
            : f
        )
      );
      
      // Create FormData for file upload
      const formData = new FormData();
      
      // Fetch the file from the backend and create a File object
      const fileResponse = await fetch(`/api/files/${file.id}/download`);
      if (!fileResponse.ok) {
        throw new Error('Failed to fetch file for processing');
      }
      
      const fileBlob = await fileResponse.blob();
      const fileObject = new File([fileBlob], file.filename, { type: file.file_type });
      formData.append('file', fileObject);
      
      // Add password if file is password protected
      if (file.is_password_protected && file.password) {
        formData.append('password', file.password);
      }
      
      // Call the backend agent for processing
      const response = await fetch('/api/process-sync', {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Processing failed');
      }
      
      const result = await response.json();
      
      // Update file status to completed with extracted data
      setFiles(prevFiles => 
        prevFiles.map(f => 
          f.id === file.id 
            ? { 
                ...f, 
                processing_status: 'completed',
                extracted_data: result.extracted_data || {},
                processing_result: result
              }
            : f
        )
      );
      
      // Show success message
      console.log('File processed successfully:', result);
      
      // Show success notification with better styling
      const notification = document.createElement('div');
      notification.className = 'fixed top-4 right-4 bg-green-500 text-white px-6 py-3 rounded-lg shadow-lg z-50 transform transition-all duration-300 ease-in-out';
      notification.style.zIndex = '9999';
      notification.innerHTML = `
        <div class="flex items-center space-x-2">
          <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path>
          </svg>
          <span>File "${file.filename}" processed successfully!</span>
        </div>
      `;
      
      document.body.appendChild(notification);
      
      // Auto-remove after 5 seconds
      setTimeout(() => {
        notification.style.transform = 'translateX(100%)';
        notification.style.opacity = '0';
        setTimeout(() => {
          if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
          }
        }, 300);
      }, 5000);
      
      // Also show a console message for debugging
      console.log('Success notification displayed for:', file.filename);
      
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Processing failed';
      setError(errorMessage);
      
      // Update file status to failed
      setFiles(prevFiles => 
        prevFiles.map(f => 
          f.id === file.id 
            ? { ...f, processing_status: 'failed' }
            : f
        )
      );
      
      console.error('File processing failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleViewLogs = (file: File, e: React.MouseEvent) => {
    e.stopPropagation();
    // Navigate to logs page with file context
    navigate('/logs', { 
      state: { 
        selectedFile: file.id,
        selectedFolder: selectedFolder?.id,
        selectedClient: selectedClient?.id
      } 
    });
  };

  const handleViewArtifacts = (file: File, e: React.MouseEvent) => {
    e.stopPropagation();
    // Navigate to artifacts page with file context
    navigate('/artifacts', { 
      state: { 
        selectedFile: file.id,
        selectedFolder: selectedFolder?.id,
        selectedClient: selectedClient?.id
      } 
    });
  };

  const handlePasswordChange = (fileId: string, password: string) => {
    // Update the local state immediately for responsive UI
    setFiles(prevFiles => 
      prevFiles.map(file => 
        file.id === fileId 
          ? { ...file, password } 
          : file
      )
    );
  };

  const handlePasswordSave = async (fileId: string, password: string) => {
    try {
      const response = await fetch(`/api/files/${fileId}/password`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ password }),
      });

      if (!response.ok) {
        throw new Error('Failed to save password');
      }

      // Update the local state with the saved password
      setFiles(prevFiles => 
        prevFiles.map(file => 
          file.id === fileId 
            ? { ...file, password } 
            : file
        )
      );

      console.log('Password saved successfully for file:', fileId);
    } catch (err) {
      console.error('Failed to save password:', err);
      // Revert the local state change on error
      setFiles(prevFiles => 
        prevFiles.map(file => 
          file.id === fileId 
            ? { ...file, password: file.password || '' } 
            : file
        )
      );
    }
  };

  const handleProcessAllFiles = async () => {
    if (!selectedFolder || files.length === 0) {
      return;
    }

    if (!confirm(`Are you sure you want to process all ${files.length} files in this folder?`)) {
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      // Implement batch processing logic
      console.log(`Processing all ${files.length} files in folder: ${selectedFolder.name}`);
      
      // Create a batch job for all files in the folder
      const batchJobData = {
        folder_id: selectedFolder.id,
        client_id: selectedClient?.id,
        description: `Batch processing for folder: ${selectedFolder.name}`,
        agent_workflow: 'standard_processing',
        files: files.map(f => ({
          id: f.id,
          filename: f.filename,
          file_path: f.file_path
        }))
      };
      
      // Create batch job
      const batchResponse = await fetch('/api/batch-jobs', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(batchJobData),
      });
      
      if (!batchResponse.ok) {
        throw new Error('Failed to create batch job');
      }
      
      const batchJob = await batchResponse.json();
      console.log('Batch job created:', batchJob);
      
      // Process each file individually (this could be optimized with a bulk endpoint)
      const processingPromises = files.map(async (file) => {
        try {
          const response = await fetch(`/api/files/${file.id}/process`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              password: file.password || '',
              batch_job_id: batchJob.id
            }),
          });
          
          if (!response.ok) {
            throw new Error(`Failed to process file: ${file.filename}`);
          }
          
          const result = await response.json();
          console.log(`File ${file.filename} queued for processing:`, result);
          
          // Update file status to processing
          setFiles(prevFiles => 
            prevFiles.map(f => 
              f.id === file.id 
                ? { ...f, processing_status: 'processing' }
                : f
            )
          );
          
          return { success: true, file: file.filename, result };
          
        } catch (error) {
          console.error(`Failed to process file ${file.filename}:`, error);
          
          // Update file status to failed
          setFiles(prevFiles => 
            prevFiles.map(f => 
              f.id === file.id 
                ? { ...f, processing_status: 'failed' }
                : f
            )
          );
          
          return { success: false, file: file.filename, error: error instanceof Error ? error.message : 'Unknown error' };
        }
      });
      
      // Wait for all processing requests to complete
      const results = await Promise.all(processingPromises);
      
      // Count successes and failures
      const successful = results.filter(r => r.success).length;
      const failed = results.filter(r => !r.success).length;
      
      // Show results
      if (failed === 0) {
        alert(`✅ Successfully queued all ${files.length} files for processing!\n\nBatch Job ID: ${batchJob.id}`);
      } else {
        alert(`⚠️ Batch processing completed with some failures:\n\n✅ Successful: ${successful}\n❌ Failed: ${failed}\n\nBatch Job ID: ${batchJob.id}\n\nCheck the file list for individual file status.`);
      }
      
      console.log('Batch processing results:', results);
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to process all files');
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteAllFiles = async () => {
    if (!selectedFolder || files.length === 0) {
      return;
    }

    if (!confirm(`⚠️ WARNING: This will permanently delete ALL ${files.length} files in the folder "${selectedFolder.name}". This action cannot be undone!\n\nAre you absolutely sure?`)) {
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      // Delete all files one by one
      for (const file of files) {
        const response = await fetch(`/api/files/${file.id}`, {
          method: 'DELETE',
        });
        
        if (!response.ok) {
          throw new Error(`Failed to delete file: ${file.filename}`);
        }
      }
      
      // Clear the files list
      setFiles([]);
      setSelectedFile(null);
      
      console.log(`Successfully deleted all ${files.length} files from folder: ${selectedFolder.name}`);
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete all files');
    } finally {
      setLoading(false);
    }
  };

  const closeModal = () => {
    setShowDetailsModal(false);
    setModalFile(null);
  };

  const getFolderName = (folderId: string) => {
    const folder = folders.find(f => f.id === folderId);
    return folder?.name || 'Unknown Folder';
  };

  const getClientName = (clientId: string) => {
    const client = clients.find(c => c.id === clientId);
    return client?.name || 'Unknown Client';
  };



  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  if (loading && files.length === 0) {
    return (
      <div className="flex items-center justify-center p-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
        <span className="ml-2">Loading files...</span>
      </div>
    );
  }

  return (
    <div className="space-y-4">
             {/* Header */}
       <div className="flex justify-between items-center">
         <div className="text-left">
           <h2 className="text-2xl font-bold text-gray-900">File Management</h2>
           <p className="text-sm text-gray-600">Upload, organize, and manage your documents.</p>
         </div>
         <button
           onClick={() => setShowUploadForm(!showUploadForm)}
           disabled={!selectedClient || !selectedFolder}
           className={`px-6 py-3 rounded-lg transition-all duration-200 text-sm font-medium shadow-sm ${
             selectedClient && selectedFolder
               ? 'bg-blue-600 hover:bg-blue-700 text-white hover:shadow-md hover:-translate-y-0.5 active:translate-y-0'
               : 'bg-gray-400 text-gray-200 cursor-not-allowed'
           }`}
           title={!selectedClient ? 'Select a client first' : !selectedFolder ? 'Select a folder first' : 'Upload new files'}
         >
           Upload New File
         </button>
       </div>

       {/* Context Information Pane */}
       <div className="bg-gray-300 p-3 rounded-xl shadow-sm border border-gray-400">
         <div className="space-y-3">
           {/* Top Row - Client and Folder Dropdowns */}
           <div className="flex items-end gap-4">
             <div className="flex-1">
               <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">Select Client</label>
               <select
                 value={selectedClient?.id || ''}
                 onChange={(e) => {
                   const client = clients.find(c => c.id === e.target.value);
                   if (client) {
                     // Clear files when client changes
                     setFiles([]);
                     setSelectedFile(null);
                     onClientChange?.(client);
                   }
                 }}
                 className="w-full px-2 py-1.5 border border-gray-300 rounded text-xs text-gray-900 bg-white"
               >
                 <option value="">Select a client</option>
                 {clients.map(client => (
                   <option key={client.id} value={client.id}>
                     {client.name}
                   </option>
                 ))}
               </select>
             </div>
             
             <div className="flex-1">
               <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">Select Folder</label>
               <select
                 value={selectedFolder?.id || ''}
                 onChange={(e) => {
                   const folder = folders.find(f => f.id === e.target.value);
                   if (folder) {
                     // Clear files when folder changes
                     setFiles([]);
                     setSelectedFile(null);
                     onFolderChange?.(folder);
                   }
                 }}
                 className="w-full px-2 py-1.5 border border-gray-300 rounded text-xs text-gray-900 bg-white"
                 disabled={!selectedClient}
               >
                 <option value="">{selectedClient ? 'Select a folder' : 'Select a client first'}</option>
                 {selectedClient && folders
                   .filter(folder => folder.client_id === selectedClient.id)
                   .map(folder => (
                     <option key={folder.id} value={folder.id}>
                       {folder.name}
                     </option>
                   ))}
               </select>
             </div>
           </div>
           
           {/* Bottom Row - Additional Context */}
           {selectedFolder && (
             <div className="grid grid-cols-3 gap-3">
               <div>
                 <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">
                   Folder Status
                 </label>
                 <div className="px-2 py-1.5 bg-white border border-gray-200 rounded text-xs text-gray-900">
                   {selectedFolder.status}
                 </div>
               </div>
               
               <div>
                 <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">
                   Total Files
                 </label>
                 <div className="px-2 py-1.5 bg-white border border-gray-200 rounded text-xs text-gray-900">
                   {loading ? (
                     <div className="flex items-center space-x-1">
                       <div className="w-3 h-3 bg-gray-300 rounded-full animate-pulse"></div>
                       <span className="text-gray-400">...</span>
                     </div>
                   ) : (
                     files.length
                   )}
                 </div>
               </div>
               
               <div>
                 <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">
                   Processed
                 </label>
                 <div className="px-2 py-1.5 bg-white border border-gray-200 rounded text-xs text-gray-900">
                   {loading ? (
                     <div className="flex items-center space-x-1">
                       <div className="w-3 h-3 bg-gray-300 rounded-full animate-pulse"></div>
                       <span className="text-gray-400">...</span>
                     </div>
                   ) : (
                     `${files.filter(file => file.processing_status === 'Processed').length}/${files.length}`
                   )}
                 </div>
               </div>
             </div>
           )}
         </div>
       </div>

               {/* Upload File Form */}
        {showUploadForm && (
          <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-200">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-xl font-semibold text-gray-900">Upload New Files</h3>
              <button
                onClick={() => setShowUploadForm(false)}
                className="text-gray-400 hover:text-gray-600 transition-colors p-1"
                title="Close form"
              >
                {FaTimes({ size: 20 })}
              </button>
            </div>
            
            {/* Validation Message */}
            {(!selectedClient || !selectedFolder) && (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 text-center">
                <div className="flex items-center justify-center space-x-2 text-yellow-800">
                  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                    <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                  </svg>
                  <span className="font-medium">
                    {!selectedClient ? 'Please select a client first' : 'Please select a folder first'} to upload files
                  </span>
                </div>
              </div>
            )}

            {/* Drag & Drop Zone */}
            <div className="space-y-4">
              <div
                className={`border-2 border-dashed rounded-xl p-8 text-center transition-all duration-200 ${
                  isDragOver 
                    ? 'border-blue-400 bg-blue-50' 
                    : !selectedClient || !selectedFolder
                    ? 'border-gray-200 bg-gray-50 cursor-not-allowed'
                    : 'border-gray-300 hover:border-gray-400 hover:bg-blue-100 cursor-pointer'
                }`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={selectedClient && selectedFolder ? handleDrop : undefined}
                onClick={selectedClient && selectedFolder ? () => document.getElementById('file-input')?.click() : undefined}
              >
                <div className="flex flex-col items-center space-y-3">
                  <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center">
                    {FaUpload({ size: 24, color: "#2563eb" })}
                  </div>
                  <div>
                    <p className="text-lg font-medium text-gray-900">
                      Drop files here or click to browse
                    </p>
                    <p className="text-sm text-gray-500 mt-1">
                      Support for PDF, DOC, XLS, and other document formats
                    </p>
                  </div>
                  <p className="text-xs text-gray-400">
                    Drag and drop one or more files to upload them immediately
                  </p>
                </div>
              </div>
              
              {/* Hidden file input for click-to-browse functionality */}
              <input
                id="file-input"
                type="file"
                multiple
                accept=".pdf,.doc,.docx,.xls,.xlsx,.txt,.csv"
                onChange={handleFileInputChange}
                className="hidden"
              />
            </div>
          </div>
        )}

                 {/* Search and Filter */}
                   <div className="flex items-center space-x-3">
            <div className="relative flex-1">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                {FaSearch({ size: 16, color: "#9CA3AF" })}
              </div>
              <input
                type="text"
                placeholder="Search files by name or description..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full pl-10 pr-3 py-2 border border-gray-300 rounded-lg bg-yellow-50 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 text-sm transition-all duration-200"
              />
            </div>
            
            <div className="text-xs text-gray-600 flex items-center bg-gray-100 px-3 py-2 rounded-lg whitespace-nowrap">
              {!selectedClient ? 'Select a client first' : 
               !selectedFolder ? 'Select a folder to view files' : 
               `${filteredFiles.length} of ${files.length} files`}
            </div>
            
            {/* Action Icons - Right Aligned */}
            <div className="flex items-center space-x-2">
             <button
               onClick={handleProcessAllFiles}
               disabled={!selectedFolder || files.length === 0}
               className={`p-2 rounded-lg transition-all duration-200 ${
                 selectedFolder && files.length > 0
                   ? 'bg-green-600 hover:bg-green-700 text-white hover:shadow-md'
                   : 'bg-gray-300 text-gray-500 cursor-not-allowed'
               }`}
               title="Process all files"
             >
               {FaCog({ size: 16 })}
             </button>
             
             <button
               onClick={handleDeleteAllFiles}
               disabled={!selectedFolder || files.length === 0}
               className={`p-2 rounded-lg transition-all duration-200 ${
                 selectedFolder && files.length > 0
                   ? 'bg-red-600 hover:bg-red-700 text-white hover:shadow-md'
                   : 'bg-gray-300 text-gray-500 cursor-not-allowed'
               }`}
               title="Delete all files"
             >
               {FaTrash({ size: 16 })}
             </button>
           </div>
         </div>

      

                           {/* Files List */}
                <div className="bg-white rounded-xl shadow-lg border-2 border-gray-300 overflow-hidden">
           <div className="overflow-x-auto" style={{ height: '340px' }}>
             <table className="min-w-full divide-y divide-gray-300">
                          <thead className="bg-gray-900 sticky top-0 shadow-sm">
               <tr>
                                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    File Name
                  </th>
                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    Type
                  </th>
                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    Size
                  </th>
                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    Password Protected
                  </th>
                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    Processed
                  </th>
                  <th className="px-3 py-3 text-left text-xs font-semibold text-white uppercase tracking-wider border-b border-gray-700">
                    Actions
                  </th>
               </tr>
             </thead>
                          <tbody className="bg-white divide-y divide-gray-300">
               {filteredFiles.map((file, index) => (
                 <tr
                   key={file.id}
                   className={`hover:bg-blue-50 cursor-pointer transition-all duration-200 ${
                     selectedFile?.id === file.id 
                       ? 'bg-blue-100 border-l-4 border-l-blue-500 shadow-sm' 
                       : index % 2 === 0 
                         ? 'bg-white' 
                         : 'bg-gray-50'
                   }`}
                   onClick={() => handleFileSelect(file)}
                 >
                   <td className="px-3 py-2 whitespace-nowrap">
                     <div className="flex items-center space-x-2">
                       <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                         {FaFile({ size: 14, color: "#2563eb" })}
                       </div>
                       <div>
                         <div className="text-xs font-medium text-gray-900">{file.filename}</div>
                         {file.metadata?.description && (
                           <div className="text-xs text-gray-500 truncate max-w-xs">
                             {file.metadata.description}
                           </div>
                         )}
                       </div>
                     </div>
                   </td>
                                       <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                      {file.file_type || 'Unknown'}
                    </td>
                    <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                      {formatFileSize(file.file_size)}
                    </td>
                                         <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                       <div className="flex items-center space-x-2">
                         <span>{file.is_password_protected ? 'Yes' : 'No'}</span>
                         {file.is_password_protected && (
                           <div className="flex items-center space-x-1">
                             <input
                               type="password"
                               placeholder="Enter password"
                               className="px-2 py-1 text-xs border border-gray-300 rounded focus:outline-none focus:ring-1 focus:ring-blue-500"
                               value={file.password || ''}
                               onChange={(e) => handlePasswordChange(file.id, e.target.value)}
                               onBlur={() => handlePasswordSave(file.id, file.password || '')}
                             />
                             <button
                               onClick={() => handlePasswordSave(file.id, file.password || '')}
                               className="px-2 py-1 text-xs bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
                               title="Save password"
                             >
                               💾
                             </button>
                           </div>
                         )}
                       </div>
                     </td>
                    <td className="px-3 py-2 whitespace-nowrap text-xs text-gray-900">
                      {file.processing_status === 'processing' ? (
                        <div className="flex items-center space-x-2">
                          <div className="w-3 h-3 bg-blue-500 rounded-full animate-spin"></div>
                          <span className="text-blue-600">Processing...</span>
                        </div>
                      ) : (
                        <span className={`
                          ${file.processing_status === 'completed' ? 'text-green-600' : ''}
                          ${file.processing_status === 'failed' ? 'text-red-600' : ''}
                          ${file.processing_status === 'pending' ? 'text-gray-600' : ''}
                        `}>
                          {file.processing_status || 'Pending'}
                        </span>
                      )}
                    </td>
                   <td className="px-3 py-2 whitespace-nowrap text-xs font-medium">
                     <div className="flex space-x-1">
                                               <button
                          onClick={(e) => handleViewDetails(file, e)}
                          title="View Details"
                          className="text-blue-600 hover:text-blue-800 hover:bg-blue-50 transition-all duration-200 p-2 rounded-md group"
                        >
                          {FaEye({ size: 14 })}
                          <span className="sr-only">View Details</span>
                        </button>
                        <button
                          onClick={(e) => handleViewArtifacts(file, e)}
                          title="View Processing Artifacts"
                          className="text-indigo-600 hover:text-indigo-800 hover:bg-indigo-50 transition-all duration-200 p-2 rounded-md group"
                        >
                          {FaFileAlt({ size: 14 })}
                          <span className="sr-only">View Processing Artifacts</span>
                        </button>
                                               <button
                         onClick={(e) => handleDownload(file, e)}
                         disabled={file.processing_status === 'processing'}
                         title={file.processing_status === 'processing' ? 'Processing...' : 'Process with AI Agent'}
                         className={`transition-all duration-200 p-2 rounded-md group ${
                           file.processing_status === 'processing'
                             ? 'text-gray-400 cursor-not-allowed'
                             : 'text-green-600 hover:text-green-800 hover:bg-green-50'
                         }`}
                       >
                         {file.processing_status === 'processing' ? (
                           <div className="w-3 h-3 bg-gray-400 rounded-full animate-spin"></div>
                         ) : (
                           FaCog({ size: 14 })
                         )}
                         <span className="sr-only">
                           {file.processing_status === 'processing' ? 'Processing...' : 'Process with AI Agent'}
                         </span>
                       </button>
                       <button
                         onClick={(e) => handleViewLogs(file, e)}
                         title="View Logs"
                         className="text-purple-600 hover:text-purple-800 hover:bg-purple-50 transition-all duration-200 p-2 rounded-md group"
                       >
                         {FaList({ size: 14 })}
                         <span className="sr-only">View Logs</span>
                       </button>
                       <button
                         onClick={(e) => handleDelete(file, e)}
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
        
        {filteredFiles.length === 0 && (
          <div className="text-center py-12">
            <div className="mx-auto w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mb-4">
              {FaFileAlt({ size: 24, color: "#9CA3AF" })}
            </div>
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              {!selectedFolder ? 'Please select a folder to view files' : 
                searchTerm ? 'No files found' : 'No files yet'}
            </h3>
            <p className="text-gray-500 text-sm mb-4">
              {!selectedFolder 
                ? 'Select a folder from the context above to see its files.'
                : searchTerm 
                  ? `No files match "${searchTerm}". Try adjusting your search terms.`
                  : 'Get started by uploading your first file using the button above.'
              }
            </p>
            {selectedFolder && !searchTerm && (
              <button
                onClick={() => setShowUploadForm(true)}
                className="inline-flex items-center px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium rounded-md transition-colors duration-200"
              >
                Upload Your First File
              </button>
            )}
          </div>
        )}
      </div>

      {/* File Details Modal */}
      {showDetailsModal && modalFile && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto border border-gray-100">
            {/* Modal Header */}
            <div className="flex justify-between items-center p-6 border-b border-gray-200 bg-gradient-to-r from-gray-50 to-white">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                  {FaFile({ size: 16, color: "#2563eb" })}
                </div>
                <h3 className="text-xl font-bold text-gray-900">File Details</h3>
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
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">File Name</label>
                      <p className="text-base text-gray-900 font-medium bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        {modalFile.filename}
                      </p>
                    </div>
                                         <div className="space-y-2">
                       <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">File Type</label>
                       <div className="bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                         <span className="text-base text-gray-900">
                           {modalFile.file_type || 'Unknown'}
                         </span>
                       </div>
                     </div>
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">File Size</label>
                      <p className="text-base text-gray-900 bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        {formatFileSize(modalFile.file_size)}
                      </p>
                    </div>
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Status</label>
                      <div className="bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        <span className="inline-flex px-3 py-1 text-sm font-semibold rounded-full bg-green-100 text-green-800">
                          {modalFile.processing_status || 'Active'}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Folder and Client Information */}
                <div>
                  <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                    <div className="w-1 h-6 bg-green-500 rounded-full"></div>
                    Location Information
                  </h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Folder</label>
                      <p className="text-base text-gray-900 bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        {getFolderName(modalFile.folder_id)}
                      </p>
                    </div>
                    <div className="space-y-2">
                      <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Client</label>
                      <p className="text-base text-gray-900 bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                        {selectedClient?.name || 'Unknown Client'}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Description Section */}
                {modalFile.metadata?.description && (
                  <div>
                    <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                      <div className="w-1 h-6 bg-purple-500 rounded-full"></div>
                      Description
                    </h4>
                    <div className="bg-gray-50 px-4 py-3 rounded-lg border border-gray-200">
                      <p className="text-base text-gray-900">{modalFile.metadata.description}</p>
                    </div>
                  </div>
                )}

                {/* Metadata Section */}
                <div>
                  <h4 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                    <div className="w-1 h-6 bg-orange-500 rounded-full"></div>
                    Metadata
                  </h4>
                  <div className="bg-gradient-to-r from-orange-50 to-yellow-50 p-6 rounded-xl border border-orange-200">
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div className="space-y-2">
                        <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Created</label>
                        <div className="bg-white px-4 py-3 rounded-lg border border-orange-200 shadow-sm">
                          <p className="text-base text-gray-900">{new Date(modalFile.upload_timestamp).toLocaleString()}</p>
                        </div>
                      </div>
                      <div className="space-y-2">
                        <label className="block text-sm font-semibold text-gray-600 uppercase tracking-wide">Last Modified</label>
                        <div className="bg-white px-4 py-3 rounded-lg border border-orange-200 shadow-sm">
                          <p className="text-base text-gray-900">{new Date(modalFile.upload_timestamp).toLocaleString()}</p>
                        </div>
                      </div>
                    </div>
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
