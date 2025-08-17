import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import ClientManagement from '../../src/components/ClientManagement';

// Mock the services
jest.mock('../../src/services/fileService', () => ({
  getClients: jest.fn(),
  createClient: jest.fn(),
  updateClient: jest.fn(),
  deleteClient: jest.fn(),
}));

jest.mock('../../src/services/processingService', () => ({
  getApiBaseUrl: jest.fn(() => 'http://localhost:5001'),
}));

const mockClients = [
  {
    id: 'client-1',
    name: 'Test Client 1',
    gstin: '27TEST1234A1Z5',
    pan: 'TEST1234A',
    address: '123 Test Street',
    contact_info: {
      email: 'test1@example.com',
      phone: '+91-22-1234-5678',
      contact_person: 'Mr. Test User 1'
    },
    created_at: '2024-01-01T00:00:00',
    updated_at: '2024-01-01T00:00:00',
    source_document_id: null,
    extracted_metadata: {}
  },
  {
    id: 'client-2',
    name: 'Test Client 2',
    gstin: '27TEST5678B2Z6',
    pan: 'TEST5678B',
    address: '456 Test Avenue',
    contact_info: {
      email: 'test2@example.com',
      phone: '+91-22-8765-4321',
      contact_person: 'Ms. Test User 2'
    },
    created_at: '2024-01-02T00:00:00',
    updated_at: '2024-01-02T00:00:00',
    source_document_id: null,
    extracted_metadata: {}
  }
];

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('ClientManagement', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders client management component', () => {
    renderWithRouter(<ClientManagement />);
    
    expect(screen.getByText('Client Management')).toBeInTheDocument();
    expect(screen.getByText('Add New Client')).toBeInTheDocument();
  });

  it('displays add client form when add button is clicked', () => {
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    expect(screen.getByText('Create New Client')).toBeInTheDocument();
    expect(screen.getByLabelText('Company Name *')).toBeInTheDocument();
    expect(screen.getByLabelText('GSTIN *')).toBeInTheDocument();
    expect(screen.getByLabelText('PAN *')).toBeInTheDocument();
  });

  it('closes add client form when cancel button is clicked', async () => {
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    expect(screen.getByText('Create New Client')).toBeInTheDocument();
    
    const cancelButton = screen.getByText('Cancel');
    fireEvent.click(cancelButton);
    
    await waitFor(() => {
      expect(screen.queryByText('Create New Client')).not.toBeInTheDocument();
    });
  });

  it('validates required fields in add client form', async () => {
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    const submitButton = screen.getByText('Create Client');
    fireEvent.click(submitButton);
    
    // Should show validation errors
    await waitFor(() => {
      expect(screen.getByText('Company name is required')).toBeInTheDocument();
      expect(screen.getByText('GSTIN is required')).toBeInTheDocument();
      expect(screen.getByText('PAN is required')).toBeInTheDocument();
    });
  });

  it('submits client form with valid data', async () => {
    const mockCreateClient = require('../../src/services/fileService').createClient;
    mockCreateClient.mockResolvedValue({ id: 'new-client', name: 'New Client' });
    
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    // Fill in form
    fireEvent.change(screen.getByLabelText('Company Name *'), {
      target: { value: 'New Test Client' }
    });
    fireEvent.change(screen.getByLabelText('GSTIN *'), {
      target: { value: '27NEW1234C3Z7' }
    });
    fireEvent.change(screen.getByLabelText('PAN *'), {
      target: { value: 'NEW1234C' }
    });
    fireEvent.change(screen.getByLabelText('Address'), {
      target: { value: '789 New Test Road' }
    });
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'newtest@example.com' }
    });
    fireEvent.change(screen.getByLabelText('Phone'), {
      target: { value: '+91-22-1111-2222' }
    });
    fireEvent.change(screen.getByLabelText('Contact Person'), {
      target: { value: 'Mr. New Test User' }
    });
    
    const submitButton = screen.getByText('Create Client');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockCreateClient).toHaveBeenCalledWith({
        name: 'New Test Client',
        gstin: '27NEW1234C3Z7',
        pan: 'NEW1234C',
        address: '789 New Test Road',
        contact_info: {
          email: 'newtest@example.com',
          phone: '+91-22-1111-2222',
          contact_person: 'Mr. New Test User'
        }
      });
    });
  });

  it('displays client list when clients are loaded', async () => {
    const mockGetClients = require('../../src/services/fileService').getClients;
    mockGetClients.mockResolvedValue(mockClients);
    
    renderWithRouter(<ClientManagement />);
    
    await waitFor(() => {
      expect(screen.getByText('Test Client 1')).toBeInTheDocument();
      expect(screen.getByText('Test Client 2')).toBeInTheDocument();
    });
  });

  it('shows edit form when edit button is clicked', async () => {
    const mockGetClients = require('../../src/services/fileService').getClients;
    mockGetClients.mockResolvedValue(mockClients);
    
    renderWithRouter(<ClientManagement />);
    
    await waitFor(() => {
      expect(screen.getByText('Test Client 1')).toBeInTheDocument();
    });
    
    const editButtons = screen.getAllByText('Edit');
    fireEvent.click(editButtons[0]);
    
    expect(screen.getByText('Edit Client')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Test Client 1')).toBeInTheDocument();
  });

  it('updates client when edit form is submitted', async () => {
    const mockGetClients = require('../../src/services/fileService').getClients;
    const mockUpdateClient = require('../../src/services/fileService').updateClient;
    
    mockGetClients.mockResolvedValue(mockClients);
    mockUpdateClient.mockResolvedValue({ ...mockClients[0], name: 'Updated Client' });
    
    renderWithRouter(<ClientManagement />);
    
    await waitFor(() => {
      expect(screen.getByText('Test Client 1')).toBeInTheDocument();
    });
    
    const editButtons = screen.getAllByText('Edit');
    fireEvent.click(editButtons[0]);
    
    // Update name
    fireEvent.change(screen.getByDisplayValue('Test Client 1'), {
      target: { value: 'Updated Client' }
    });
    
    const updateButton = screen.getByText('Update Client');
    fireEvent.click(updateButton);
    
    await waitFor(() => {
      expect(mockUpdateClient).toHaveBeenCalledWith('client-1', {
        name: 'Updated Client',
        gstin: '27TEST1234A1Z5',
        pan: 'TEST1234A',
        address: '123 Test Street',
        contact_info: {
          email: 'test1@example.com',
          phone: '+91-22-1234-5678',
          contact_person: 'Mr. Test User 1'
        }
      });
    });
  });

  it('deletes client when delete button is clicked', async () => {
    const mockGetClients = require('../../src/services/fileService').getClients;
    const mockDeleteClient = require('../../src/services/fileService').deleteClient;
    
    mockGetClients.mockResolvedValue(mockClients);
    mockDeleteClient.mockResolvedValue(true);
    
    renderWithRouter(<ClientManagement />);
    
    await waitFor(() => {
      expect(screen.getByText('Test Client 1')).toBeInTheDocument();
    });
    
    const deleteButtons = screen.getAllByText('Delete');
    fireEvent.click(deleteButtons[0]);
    
    // Should show confirmation dialog
    expect(screen.getByText('Are you sure you want to delete this client?')).toBeInTheDocument();
    
    const confirmButton = screen.getByText('Delete');
    fireEvent.click(confirmButton);
    
    await waitFor(() => {
      expect(mockDeleteClient).toHaveBeenCalledWith('client-1');
    });
  });

  it('filters clients by search term', async () => {
    const mockGetClients = require('../../src/services/fileService').getClients;
    mockGetClients.mockResolvedValue(mockClients);
    
    renderWithRouter(<ClientManagement />);
    
    await waitFor(() => {
      expect(screen.getByText('Test Client 1')).toBeInTheDocument();
      expect(screen.getByText('Test Client 2')).toBeInTheDocument();
    });
    
    const searchInput = screen.getByPlaceholderText('Search clients...');
    fireEvent.change(searchInput, { target: { value: 'Client 1' } });
    
    await waitFor(() => {
      expect(screen.getByText('Test Client 1')).toBeInTheDocument();
      expect(screen.queryByText('Test Client 2')).not.toBeInTheDocument();
    });
  });

  it('handles API errors gracefully', async () => {
    const mockGetClients = require('../../src/services/fileService').getClients;
    mockGetClients.mockRejectedValue(new Error('API Error'));
    
    renderWithRouter(<ClientManagement />);
    
    await waitFor(() => {
      expect(screen.getByText('Error loading clients')).toBeInTheDocument();
    });
  });

  it('shows loading state while fetching clients', async () => {
    const mockGetClients = require('../../src/services/fileService').getClients;
    mockGetClients.mockImplementation(() => new Promise(resolve => setTimeout(resolve, 100)));
    
    renderWithRouter(<ClientManagement />);
    
    expect(screen.getByText('Loading clients...')).toBeInTheDocument();
  });

  it('validates GSTIN format', async () => {
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    // Test invalid GSTIN
    fireEvent.change(screen.getByLabelText('GSTIN *'), {
      target: { value: 'invalid-gstin' }
    });
    
    const submitButton = screen.getByText('Create Client');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Invalid GSTIN format')).toBeInTheDocument();
    });
  });

  it('validates PAN format', async () => {
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    // Test invalid PAN
    fireEvent.change(screen.getByLabelText('PAN *'), {
      target: { value: 'invalid-pan' }
    });
    
    const submitButton = screen.getByText('Create Client');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Invalid PAN format')).toBeInTheDocument();
    });
  });

  it('validates email format', async () => {
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    // Test invalid email
    fireEvent.change(screen.getByLabelText('Email'), {
      target: { value: 'invalid-email' }
    });
    
    const submitButton = screen.getByText('Create Client');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Invalid email format')).toBeInTheDocument();
    });
  });

  it('handles form submission errors', async () => {
    const mockCreateClient = require('../../src/services/fileService').createClient;
    mockCreateClient.mockRejectedValue(new Error('Creation failed'));
    
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    // Fill in form
    fireEvent.change(screen.getByLabelText('Company Name *'), {
      target: { value: 'Test Client' }
    });
    fireEvent.change(screen.getByLabelText('GSTIN *'), {
      target: { value: '27TEST1234A1Z5' }
    });
    fireEvent.change(screen.getByLabelText('PAN *'), {
      target: { value: 'TEST1234A' }
    });
    
    const submitButton = screen.getByText('Create Client');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Error creating client')).toBeInTheDocument();
    });
  });

  it('resets form after successful submission', async () => {
    const mockCreateClient = require('../../src/services/fileService').createClient;
    mockCreateClient.mockResolvedValue({ id: 'new-client', name: 'New Client' });
    
    renderWithRouter(<ClientManagement />);
    
    const addButton = screen.getByText('Add New Client');
    fireEvent.click(addButton);
    
    // Fill in form
    fireEvent.change(screen.getByLabelText('Company Name *'), {
      target: { value: 'New Test Client' }
    });
    fireEvent.change(screen.getByLabelText('GSTIN *'), {
      target: { value: '27NEW1234C3Z7' }
    });
    fireEvent.change(screen.getByLabelText('PAN *'), {
      target: { value: 'NEW1234C' }
    });
    
    const submitButton = screen.getByText('Create Client');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockCreateClient).toHaveBeenCalled();
    });
    
    // Form should be closed after successful submission
    await waitFor(() => {
      expect(screen.queryByText('Create New Client')).not.toBeInTheDocument();
    });
  });
});
