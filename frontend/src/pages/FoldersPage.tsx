import React from 'react';
import { useLocation } from 'react-router-dom';
import { FolderManagement } from '../components/FolderManagement';
import { Client, Folder } from '../types/enhanced';

function FoldersPage() {
  const location = useLocation();
  const [selectedClient, setSelectedClient] = React.useState<Client | null>(null);

  // Check if client data was passed via navigation state
  React.useEffect(() => {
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

  const handleFolderSelect = React.useCallback((folder: any) => {
    // Handle folder selection - could be used for navigation to batch processing
    console.log('Selected folder:', folder);
  }, []);

  const handleClientChange = React.useCallback((client: Client) => {
    setSelectedClient(client);
  }, []);

  return (
    <FolderManagement
      selectedClient={selectedClient}
      onFolderSelect={handleFolderSelect}
      onClientChange={handleClientChange}
    />
  );
}

export default FoldersPage;
