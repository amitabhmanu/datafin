import React from 'react';
import { ClientManagement } from '../components/ClientManagement';

function ClientsPage() {
  const handleClientSelect = (client: any) => {
    // Handle client selection - could be used for navigation to folders
    console.log('Selected client:', client);
  };

  return (
    <div className="space-y-6">
      <ClientManagement onClientSelect={handleClientSelect} />
    </div>
  );
}

export default ClientsPage;
