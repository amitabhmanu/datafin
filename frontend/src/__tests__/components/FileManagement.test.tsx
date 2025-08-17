/**
 * Tests for FileManagement component
 */

import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { FileManagement } from '../../components/FileManagement';
import { AppProvider } from '../../context/AppContext';

// Mock the global fetch function
global.fetch = jest.fn();

const renderFileManagement = (props = {}) => {
  return render(
    <BrowserRouter>
      <AppProvider>
        <FileManagement
          selectedFolder={null}
          selectedClient={null}
          onFileSelect={jest.fn()}
          onClientChange={jest.fn()}
          onFolderChange={jest.fn()}
          {...props}
        />
      </AppProvider>
    </BrowserRouter>
  );
};

describe('FileManagement Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    
    // Mock fetch to return empty arrays initially
    (global.fetch as jest.Mock).mockResolvedValue({
      ok: true,
      json: async () => []
    });
  });

  it('renders without crashing', () => {
    renderFileManagement();
    expect(screen.getByTestId('browser-router')).toBeInTheDocument();
  });

  it('renders with AppProvider context', async () => {
    renderFileManagement();
    
    // Wait for the component to finish loading
    await waitFor(() => {
      expect(screen.getByTestId('browser-router')).toBeInTheDocument();
    });
  });
});
