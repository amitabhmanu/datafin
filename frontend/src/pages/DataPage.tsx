import React, { useState, useEffect, useCallback } from 'react';
import { useLocation } from 'react-router-dom';
import type { File, Folder, Client } from '../types/enhanced';
import { FaEye, FaFile, FaFileAlt, FaDownload, FaList, FaFolder, FaCog, FaDatabase } from 'react-icons/fa';

interface DataPageProps {}

function DataPage({}: DataPageProps) {
  const location = useLocation();
  const [selectedFolder, setSelectedFolder] = useState<Folder | null>(null);
  const [selectedClient, setSelectedClient] = useState<Client | null>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [folders, setFolders] = useState<Folder[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [extractedData, setExtractedData] = useState<any>(null);
  const [loadingData, setLoadingData] = useState(false);
  
  // Add logging state for debugging
  const [debugLogs, setDebugLogs] = useState<string[]>([]);

  // Helper function to add debug logs
  const addDebugLog = useCallback((message: string) => {
    const timestamp = new Date().toISOString();
    const logEntry = `[${timestamp}] ${message}`;
    console.log(logEntry);
    setDebugLogs(prev => [...prev.slice(-9), logEntry]); // Keep last 10 logs
  }, []);

  // Check if folder and client data was passed via navigation state
  useEffect(() => {
    addDebugLog('DataPage: useEffect - location.state changed');
    addDebugLog(`DataPage: location.state = ${JSON.stringify(location.state)}`);
    
    if (location.state?.selectedFolder) {
      addDebugLog(`DataPage: Setting selectedFolder from location.state: ${JSON.stringify(location.state.selectedFolder)}`);
      setSelectedFolder(location.state.selectedFolder);
    }
    if (location.state?.selectedClient) {
      addDebugLog(`DataPage: Setting selectedClient from location.state: ${JSON.stringify(location.state.selectedClient)}`);
      setSelectedClient(location.state.selectedClient);
    }
  }, [location.state, addDebugLog]);

  // Auto-select first client if available
  const fetchAndSelectFirstClient = useCallback(async () => {
    addDebugLog('DataPage: fetchAndSelectFirstClient called');
    try {
      const response = await fetch('/api/clients');
      if (response.ok) {
        const clients = await response.json();
        addDebugLog(`DataPage: Fetched ${clients.length} clients`);
        if (clients.length > 0 && !selectedClient) {
          addDebugLog(`DataPage: Auto-selecting first client: ${JSON.stringify(clients[0])}`);
          setSelectedClient(clients[0]);
        }
      }
    } catch (error) {
      addDebugLog(`DataPage: Failed to fetch clients for auto-selection: ${error}`);
      console.error('Failed to fetch clients for auto-selection:', error);
    }
  }, [selectedClient, addDebugLog]);

  useEffect(() => {
    addDebugLog('DataPage: useEffect - fetchAndSelectFirstClient');
    if (!selectedClient) {
      fetchAndSelectFirstClient();
    }
  }, [selectedClient, fetchAndSelectFirstClient]);

  // Auto-select first folder for selected client if available
  const fetchAndSelectFirstFolder = useCallback(async () => {
    addDebugLog(`DataPage: fetchAndSelectFirstFolder called - selectedClient: ${selectedClient?.id}, selectedFolder: ${selectedFolder?.id}`);
    if (selectedClient && !selectedFolder) {
      try {
        const response = await fetch(`/api/folders?client_id=${selectedClient.id}`);
        if (response.ok) {
          const folders = await response.json();
          addDebugLog(`DataPage: Fetched ${folders.length} folders for client ${selectedClient.id}`);
          if (folders.length > 0) {
            addDebugLog(`DataPage: Auto-selecting first folder: ${JSON.stringify(folders[0])}`);
            setSelectedFolder(folders[0]);
          }
        }
      } catch (error) {
        addDebugLog(`DataPage: Failed to fetch folders for auto-selection: ${error}`);
        console.error('Failed to fetch folders for auto-selection:', error);
      }
    }
  }, [selectedClient, selectedFolder, addDebugLog]);

  useEffect(() => {
    addDebugLog('DataPage: useEffect - fetchAndSelectFirstFolder');
    fetchAndSelectFirstFolder();
  }, [fetchAndSelectFirstFolder]);

  // Fetch clients
  const fetchClients = useCallback(async () => {
    addDebugLog('DataPage: fetchClients called');
    try {
      const response = await fetch('/api/clients');
      if (!response.ok) {
        throw new Error('Failed to fetch clients');
      }
      const data = await response.json();
      addDebugLog(`DataPage: Fetched ${data.length} clients successfully`);
      setClients(data);
    } catch (err) {
      addDebugLog(`DataPage: Failed to fetch clients: ${err}`);
      console.error('Failed to fetch clients:', err);
    }
  }, [addDebugLog]);

  // Fetch folders
  const fetchFolders = useCallback(async () => {
    addDebugLog('DataPage: fetchFolders called');
    try {
      const response = await fetch('/api/folders');
      if (!response.ok) {
        throw new Error('Failed to fetch folders');
      }
      const data = await response.json();
      addDebugLog(`DataPage: Fetched ${data.length} folders successfully`);
      setFolders(data);
    } catch (err) {
      addDebugLog(`DataPage: Failed to fetch folders: ${err}`);
      console.error('Failed to fetch folders:', err);
    }
  }, [addDebugLog]);

  // Fetch files for selected folder
  const fetchFiles = useCallback(async (folderId: string) => {
    addDebugLog(`DataPage: fetchFiles called for folderId: ${folderId}`);
    if (!folderId) {
      addDebugLog('DataPage: fetchFiles - no folderId provided, returning early');
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      // Use the correct endpoint for getting files in a folder
      const response = await fetch(`/api/folders/${folderId}/files`);
      addDebugLog(`DataPage: fetchFiles response status: ${response.status}`);
      
      if (!response.ok) {
        throw new Error('Failed to fetch files');
      }
      
      const data = await response.json();
      addDebugLog(`DataPage: fetchFiles response data: ${JSON.stringify(data)}`);
      
      // Ensure data is an array
      const filesArray = Array.isArray(data) ? data : [];
      addDebugLog(`DataPage: Setting files array with ${filesArray.length} files`);
      setFiles(filesArray);
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Failed to fetch files';
      addDebugLog(`DataPage: fetchFiles error: ${errorMsg}`);
      setError(errorMsg);
      setFiles([]); // Set empty array on error
    } finally {
      setLoading(false);
    }
  }, [addDebugLog]);

  // Fetch extracted data for selected file
  const fetchExtractedData = useCallback(async (fileId: string) => {
    addDebugLog(`DataPage: fetchExtractedData called for fileId: ${fileId}`);
    if (!fileId) {
      addDebugLog('DataPage: fetchExtractedData - no fileId provided, returning early');
      return;
    }
    
    try {
      setLoadingData(true);
      setError(null);
      
      // Fetch from the processing artifacts service
      addDebugLog(`DataPage: Fetching from /api/files/${fileId}/extracted-data`);
      const response = await fetch(`/api/files/${fileId}/extracted-data`);
      addDebugLog(`DataPage: Extracted data API response status: ${response.status}`);
      
      if (response.ok) {
        const data = await response.json();
        addDebugLog(`DataPage: Successfully fetched extracted data: ${JSON.stringify(data)}`);
        setExtractedData(data);
      } else {
        addDebugLog(`DataPage: No extracted data available for this file`);
        setExtractedData(null);
      }
    } catch (err) {
      addDebugLog(`DataPage: fetchExtractedData error: ${err}`);
      console.error('Failed to fetch extracted data:', err);
      setExtractedData(null);
    } finally {
      setLoadingData(false);
    }
  }, [addDebugLog]);

  // Load data when dependencies change
  useEffect(() => {
    addDebugLog('DataPage: useEffect - fetchClients and fetchFolders');
    fetchClients();
    fetchFolders();
  }, [fetchClients, fetchFolders]);

  useEffect(() => {
    addDebugLog(`DataPage: useEffect - selectedFolder changed: ${selectedFolder?.id}`);
    if (selectedFolder) {
      fetchFiles(selectedFolder.id);
    }
  }, [selectedFolder, fetchFiles]);

  useEffect(() => {
    addDebugLog(`DataPage: useEffect - selectedFile changed: ${selectedFile?.id}`);
    if (selectedFile) {
      fetchExtractedData(selectedFile.id);
    }
  }, [selectedFile, fetchExtractedData]);

  const handleFileSelect = useCallback((file: File) => {
    addDebugLog(`DataPage: handleFileSelect called with file: ${JSON.stringify(file)}`);
    setSelectedFile(file);
    
    // Fetch extracted data for the selected file
    if (file.id) {
      addDebugLog(`DataPage: Triggering fetchExtractedData for file: ${file.id}`);
      fetchExtractedData(file.id);
    }
  }, [addDebugLog, fetchExtractedData]);

  const handleClientChange = useCallback((client: Client) => {
    addDebugLog(`DataPage: handleClientChange called with client: ${JSON.stringify(client)}`);
    setSelectedClient(client);
    setSelectedFolder(null);
    setSelectedFile(null);
    setExtractedData(null);
  }, [addDebugLog]);

  const handleFolderChange = useCallback((folder: Folder) => {
    addDebugLog(`DataPage: handleFolderChange called with folder: ${JSON.stringify(folder)}`);
    setSelectedFolder(folder);
    setSelectedFile(null);
    setExtractedData(null);
  }, [addDebugLog]);

  const filteredFiles = Array.isArray(files) ? files : [];

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };



  const handleIframeError = useCallback((event: React.SyntheticEvent<HTMLIFrameElement>) => {
    addDebugLog(`DataPage: iframe error for file: ${selectedFile?.filename}`);
    addDebugLog(`DataPage: iframe error event: ${JSON.stringify(event)}`);
    console.error('PDF iframe error:', event);
  }, [selectedFile, addDebugLog]);

  const handleIframeLoadStart = useCallback((fileId: string) => {
    addDebugLog(`DataPage: iframe load started for file: ${fileId}`);
    addDebugLog(`DataPage: iframe URL: /api/files/${fileId}/content`);
    addDebugLog(`DataPage: iframe load start timestamp: ${new Date().toISOString()}`);
  }, [addDebugLog]);

  const handleIframeLoad = useCallback((event: React.SyntheticEvent<HTMLIFrameElement>) => {
    addDebugLog(`DataPage: iframe loaded successfully for file: ${selectedFile?.filename}`);
    addDebugLog(`DataPage: iframe src: ${event.currentTarget.src}`);
    addDebugLog(`DataPage: iframe contentWindow: ${event.currentTarget.contentWindow ? 'available' : 'not available'}`);
    addDebugLog(`DataPage: iframe load complete timestamp: ${new Date().toISOString()}`);
    
    // Try to access iframe content to verify it loaded
    try {
      const iframe = event.currentTarget;
      if (iframe.contentDocument) {
        addDebugLog(`DataPage: iframe contentDocument available`);
        addDebugLog(`DataPage: iframe contentDocument title: ${iframe.contentDocument.title || 'No title'}`);
      } else {
        addDebugLog(`DataPage: iframe contentDocument not available (cross-origin or not loaded)`);
      }
    } catch (error) {
      addDebugLog(`DataPage: iframe content access error: ${error}`);
    }
  }, [selectedFile, addDebugLog]);

  if (loading && (!Array.isArray(files) || files.length === 0)) {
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
          <h2 className="text-2xl font-bold text-gray-900">Data Explorer</h2>
          <p className="text-sm text-gray-600">View and analyze extracted data from your documents.</p>
        </div>
        <div className="flex items-center space-x-2">
          {FaDatabase({ size: 24, color: "#2563eb" })}
        </div>
      </div>

      {/* Debug Logs Panel */}
      <div className="bg-gray-100 p-3 rounded-lg border border-gray-300">
        <h4 className="text-sm font-semibold text-gray-700 mb-2">Debug Logs (Last 10)</h4>
        <div className="text-xs text-gray-600 max-h-32 overflow-y-auto bg-white p-2 rounded border">
          {debugLogs.length === 0 ? (
            <p>No debug logs yet...</p>
          ) : (
            debugLogs.map((log, index) => (
              <div key={index} className="mb-1 font-mono">
                {log}
              </div>
            ))
          )}
        </div>
      </div>

      {/* Context Information Pane */}
      <div className="bg-gray-300 p-3 rounded-xl shadow-sm border border-gray-400">
        <div className="space-y-3">
          {/* Three Dropdowns Row */}
          <div className="flex items-end gap-4">
            <div className="flex-1">
              <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">Select Client</label>
              <select
                value={selectedClient?.id || ''}
                onChange={(e) => {
                  const client = clients.find(c => c.id === e.target.value);
                  if (client) {
                    handleClientChange(client);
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
                    handleFolderChange(folder);
                  }
                }}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-xs text-gray-900 bg-white"
                disabled={!selectedClient}
              >
                <option value="">{!selectedClient ? 'Select a client first' : 'Select a folder'}</option>
                {folders
                  .filter(folder => !selectedClient || folder.client_id === selectedClient.id)
                  .map(folder => (
                    <option key={folder.id} value={folder.id}>
                      {folder.name}
                    </option>
                  ))}
              </select>
            </div>

            <div className="flex-1">
              <label className="block text-xs font-semibold text-gray-600 uppercase tracking-wide mb-1">Select File</label>
              <select
                value={selectedFile?.id || ''}
                onChange={(e) => {
                  const file = files.find(f => f.id === e.target.value);
                  if (file) {
                    handleFileSelect(file);
                  }
                }}
                className="w-full px-2 py-1.5 border border-gray-300 rounded text-xs text-gray-900 bg-white"
                disabled={!selectedFolder || files.length === 0}
              >
                <option value="">{!selectedFolder ? 'Select a folder first' : files.length === 0 ? 'No files available' : 'Select a file'}</option>
                {files.map(file => (
                  <option key={file.id} value={file.id}>
                    {file.filename}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* Split Pane View */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-96">
        {/* Left Pane - Original File Content */}
        <div className="bg-white rounded-xl shadow-lg border-2 border-gray-300 overflow-hidden">
          <div className="bg-gray-900 px-4 py-3 border-b border-gray-700">
            <h3 className="text-sm font-semibold text-white uppercase tracking-wide">Original Document</h3>
          </div>
          <div className="h-full overflow-y-auto">
            {!selectedFile ? (
              <div className="text-center text-gray-500 mt-8">
                {FaFileAlt({ size: 48, color: "#D1D5DB" })}
                <p>Select a document to view original content</p>
              </div>
            ) : (
              <div className="h-full">
                {selectedFile.file_type === 'application/pdf' ? (
                  <div className="h-full">
                    <div className="p-2 bg-blue-50 border-b border-blue-200 text-xs text-blue-700">
                      <p>Loading PDF: {selectedFile.filename}</p>
                      <p>File ID: {selectedFile.id}</p>
                      <p>File Path: {selectedFile.file_path}</p>
                      <p>File Size: {formatFileSize(selectedFile.file_size)}</p>
                      <p>Content URL: /api/files/{selectedFile.id}/content</p>
                    </div>
                    
                                         {/* Try iframe first, fallback to object tag */}
                     <div className="h-full">
                       <div className="text-xs text-gray-500 mb-2">
                         Iframe Debug: src={selectedFile.id ? `/api/files/${selectedFile.id}/content` : 'undefined'}
                       </div>
                       <iframe
                         src={`/api/files/${selectedFile.id}/content`}
                         className="w-full h-full border-0"
                         title={selectedFile.filename}
                         onLoad={handleIframeLoad}
                         onError={handleIframeError}
                         onLoadStart={() => handleIframeLoadStart(selectedFile.id)}
                         style={{ minHeight: '400px', border: '1px solid #ccc' }}
                       />
                      
                                             {/* Fallback: Direct link to open PDF */}
                       <div className="mt-2 text-center space-x-2">
                         <a 
                           href={`/api/files/${selectedFile.id}/content`}
                           target="_blank"
                           rel="noopener noreferrer"
                           className="inline-flex items-center px-3 py-1 bg-blue-600 text-white text-xs rounded hover:bg-blue-700"
                           onClick={() => addDebugLog(`DataPage: Opening PDF in new tab: ${selectedFile.filename}`)}
                         >
                           Open PDF in New Tab
                         </a>
                         
                         <button
                           onClick={async () => {
                             addDebugLog(`DataPage: Testing PDF endpoint for file: ${selectedFile.id}`);
                             try {
                               const response = await fetch(`/api/files/${selectedFile.id}/content`);
                               addDebugLog(`DataPage: PDF test response status: ${response.status}`);
                               addDebugLog(`DataPage: PDF test response headers: ${JSON.stringify(Object.fromEntries(response.headers.entries()))}`);
                               addDebugLog(`DataPage: PDF test response size: ${response.headers.get('content-length') || 'unknown'} bytes`);
                             } catch (error) {
                               addDebugLog(`DataPage: PDF test error: ${error}`);
                             }
                           }}
                           className="inline-flex items-center px-3 py-1 bg-green-600 text-white text-xs rounded hover:bg-green-700"
                         >
                           Test PDF Endpoint
                         </button>
                       </div>
                    </div>
                  </div>
                ) : (
                  <div className="p-4">
                    <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                      <div className="flex items-center space-x-3 mb-3">
                        <div className="w-8 h-8 bg-blue-100 rounded-lg flex items-center justify-center">
                          {FaFile({ size: 16, color: "#2563eb" })}
                        </div>
                        <div>
                          <h4 className="text-sm font-medium text-gray-900">{selectedFile.filename}</h4>
                          <p className="text-xs text-gray-500">
                            {selectedFile.file_type} • {formatFileSize(selectedFile.file_size)}
                          </p>
                        </div>
                      </div>
                      <div className="text-sm text-gray-600">
                        <p>File preview not available for this file type.</p>
                        <p className="mt-2">File ID: {selectedFile.id}</p>
                        <p>Status: {selectedFile.processing_status || 'Pending'}</p>
                        <p>File Path: {selectedFile.file_path}</p>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Right Pane - Extracted Data */}
        <div className="bg-white rounded-xl shadow-lg border-2 border-gray-300 overflow-hidden">
          <div className="bg-gray-900 px-4 py-3 border-b border-gray-700">
            <h3 className="text-sm font-semibold text-white uppercase tracking-wide">Extracted Data</h3>
          </div>
          <div className="p-4 h-full overflow-y-auto">
            {!selectedFile ? (
              <div className="text-center text-gray-500 mt-8">
                {FaFileAlt({ size: 48, color: "#D1D5DB" })}
                <p>Select a document to view extracted data</p>
              </div>
            ) : loadingData ? (
              <div className="flex items-center justify-center h-full">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
                <span className="ml-2">Loading extracted data...</span>
              </div>
            ) : extractedData ? (
              <div className="space-y-4">
                <div className="bg-green-50 border border-green-200 rounded-lg p-3">
                  <div className="flex items-center space-x-2 text-green-800">
                    {FaFileAlt({ size: 16, color: "#166534" })}
                    <span className="text-sm font-medium">Data extracted successfully</span>
                  </div>
                </div>
                
                <div className="bg-gray-50 rounded-lg p-3">
                  <h4 className="text-sm font-medium text-gray-900 mb-2">Extracted JSON Data</h4>
                  <pre className="text-xs overflow-auto max-h-64 bg-white p-3 rounded border">
                    {JSON.stringify(extractedData, null, 2)}
                  </pre>
                </div>
              </div>
            ) : (
              <div className="text-center text-gray-500 mt-8">
                {FaFileAlt({ size: 48, color: "#D1D5DB" })}
                <p>No extracted data available for this document</p>
                <p className="text-xs mt-1">The document may not have been processed yet</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-center space-x-2 text-red-800">
            <span className="font-medium">Error:</span>
            <span>{error}</span>
          </div>
        </div>
      )}
    </div>
  );
}

export default DataPage;
