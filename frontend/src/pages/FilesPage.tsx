import React from 'react';
import { useLocation } from 'react-router-dom';
import { FileManagement } from '../components/FileManagement';
import { Client, Folder } from '../types/enhanced';

function FilesPage() {
  const location = useLocation();
  const [selectedFolder, setSelectedFolder] = React.useState<Folder | null>(null);
  const [selectedClient, setSelectedClient] = React.useState<Client | null>(null);

  // Check if folder and client data was passed via navigation state
  React.useEffect(() => {
    if (location.state?.selectedFolder) {
      setSelectedFolder(location.state.selectedFolder);
    }
    if (location.state?.selectedClient) {
      setSelectedClient(location.state.selectedClient);
    }
  }, [location.state]);

  // Auto-select first client if available
  const fetchAndSelectFirstClient = React.useCallback(async () => {
    try {
      const response = await fetch('/api/clients');
      if (response.ok) {
        const clients = await response.json();
        if (clients.length > 0 && !selectedClient) {
          setSelectedClient(clients[0]);
        }
      }
    } catch (error) {
      console.error('Failed to fetch clients for auto-selection:', error);
    }
  }, [selectedClient]);

  React.useEffect(() => {
    if (!selectedClient) {
      fetchAndSelectFirstClient();
    }
  }, [selectedClient, fetchAndSelectFirstClient]);

  // Auto-select first folder for selected client if available
  const fetchAndSelectFirstFolder = React.useCallback(async () => {
    if (selectedClient && !selectedFolder) {
      try {
        const response = await fetch(`/api/folders?client_id=${selectedClient.id}`);
        if (response.ok) {
          const folders = await response.json();
          if (folders.length > 0) {
            setSelectedFolder(folders[0]);
          }
        }
      } catch (error) {
        console.error('Failed to fetch folders for auto-selection:', error);
      }
    }
  }, [selectedClient, selectedFolder]);

  React.useEffect(() => {
    fetchAndSelectFirstFolder();
  }, [fetchAndSelectFirstFolder]);

  const handleFileSelect = React.useCallback((file: any) => {
    // Handle file selection - could be used for navigation to file details or processing
    console.log('Selected file:', file);
  }, []);

  const handleClientChange = React.useCallback((client: Client) => {
    setSelectedClient(client);
    setSelectedFolder(null); // Clear folder selection when client changes
  }, []);

  const handleFolderChange = React.useCallback((folder: Folder) => {
    setSelectedFolder(folder);
  }, []);

  return (
    <FileManagement
      selectedFolder={selectedFolder}
      selectedClient={selectedClient}
      onFileSelect={handleFileSelect}
      onClientChange={handleClientChange}
      onFolderChange={handleFolderChange}
    />
  );
}

export default FilesPage;
