import React from 'react';
import { BatchProcessing } from '../components/BatchProcessing';
import { Client, Folder } from '../types/enhanced';

function BatchProcessingPage() {
  const [selectedClient, setSelectedClient] = React.useState<Client | null>(null);
  const [selectedFolder, setSelectedFolder] = React.useState<Folder | null>(null);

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

  return (
    <div className="space-y-6">
      <BatchProcessing
        selectedClient={selectedClient}
        selectedFolder={selectedFolder}
        onClientChange={setSelectedClient}
        onFolderChange={setSelectedFolder}
      />
    </div>
  );
}

export default BatchProcessingPage;
