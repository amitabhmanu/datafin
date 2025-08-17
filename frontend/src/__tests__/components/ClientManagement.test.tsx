import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { ClientManagement } from '../../components/ClientManagement';
import { AppProvider } from '../../context/AppContext';

// Mock the global fetch function
global.fetch = jest.fn();

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      <AppProvider>
        {component}
      </AppProvider>
    </BrowserRouter>
  );
};

describe('ClientManagement', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    
    // Mock fetch to return empty clients array initially
    (global.fetch as jest.Mock).mockResolvedValue({
      ok: true,
      json: async () => []
    });
  });

  it('renders client management component', () => {
    renderWithRouter(<ClientManagement />);
    
    expect(screen.getByText('Client Management')).toBeInTheDocument();
    expect(screen.getByText('Add New Client')).toBeInTheDocument();
  });

  it('displays add client form when add button is clicked', async () => {
    renderWithRouter(<ClientManagement />);
    
    // Wait for initial loading to finish
    await waitFor(() => {
      expect(screen.queryByText('Creating...')).not.toBeInTheDocument();
    });
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    expect(screen.getByText('Create New Client')).toBeInTheDocument();
    expect(screen.getByLabelText('Client Name *')).toBeInTheDocument();
    expect(screen.getByLabelText('GSTIN')).toBeInTheDocument();
    expect(screen.getByLabelText('PAN')).toBeInTheDocument();
    expect(screen.getByLabelText('Address')).toBeInTheDocument();
  });

  it('closes add client form when close button is clicked', async () => {
    renderWithRouter(<ClientManagement />);
    
    // Wait for initial loading to finish
    await waitFor(() => {
      expect(screen.queryByText('Creating...')).not.toBeInTheDocument();
    });
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    expect(screen.getByText('Create New Client')).toBeInTheDocument();
    
    const closeButton = screen.getByTitle('Close form');
    fireEvent.click(closeButton);
    
    await waitFor(() => {
      expect(screen.queryByText('Create New Client')).not.toBeInTheDocument();
    });
  });

  it('shows form fields with correct labels', async () => {
    renderWithRouter(<ClientManagement />);
    
    // Wait for initial loading to finish
    await waitFor(() => {
      expect(screen.queryByText('Creating...')).not.toBeInTheDocument();
    });
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    // Check that all form fields are present
    expect(screen.getByLabelText('Client Name *')).toBeInTheDocument();
    expect(screen.getByLabelText('GSTIN')).toBeInTheDocument();
    expect(screen.getByLabelText('PAN')).toBeInTheDocument();
    expect(screen.getByLabelText('Address')).toBeInTheDocument();
    
    // Check that the submit button shows "Create Client" when not loading
    expect(screen.getByRole('button', { name: /create client/i })).toBeInTheDocument();
  });
});
