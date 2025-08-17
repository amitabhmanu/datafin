import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import FoldersPage from '../../../src/pages/FoldersPage';

// Mock the services
jest.mock('../../../src/services/fileService', () => ({
  getFolders: jest.fn(),
  createFolder: jest.fn(),
  updateFolder: jest.fn(),
  deleteFolder: jest.fn(),
}));

const mockFolders = [
  {
    id: 'folder-1',
    name: 'Test Folder 1',
    description: 'A test folder for documents',
    created_at: '2024-01-01T10:00:00',
    updated_at: '2024-01-01T10:00:00',
    file_count: 5,
    client_id: 'client-1'
  },
  {
    id: 'folder-2',
    name: 'Test Folder 2',
    description: 'Another test folder',
    created_at: '2024-01-02T10:00:00',
    updated_at: '2024-01-02T10:00:00',
    file_count: 3,
    client_id: 'client-2'
  }
];

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('FoldersPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders folders page with title', () => {
    renderWithRouter(<FoldersPage />);
    expect(screen.getByText('Folder Management')).toBeInTheDocument();
  });

  it('displays folders list when available', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Test Folder 1')).toBeInTheDocument();
      expect(screen.getByText('Test Folder 2')).toBeInTheDocument();
    });
  });

  it('shows folder descriptions', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      expect(screen.getByText('A test folder for documents')).toBeInTheDocument();
      expect(screen.getByText('Another test folder')).toBeInTheDocument();
    });
  });

  it('displays folder creation date', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Jan 1, 2024')).toBeInTheDocument();
      expect(screen.getByText('Jan 2, 2024')).toBeInTheDocument();
    });
  });

  it('shows file count for each folder', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      expect(screen.getByText('5 files')).toBeInTheDocument();
      expect(screen.getByText('3 files')).toBeInTheDocument();
    });
  });

  it('shows folder actions for each folder', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const editButtons = screen.getAllByText('Edit');
      const deleteButtons = screen.getAllByText('Delete');
      
      expect(editButtons).toHaveLength(2);
      expect(deleteButtons).toHaveLength(2);
    });
  });

  it('shows add new folder button', () => {
    renderWithRouter(<FoldersPage />);
    expect(screen.getByText('Add New Folder')).toBeInTheDocument();
  });

  it('opens new folder form when add button is clicked', () => {
    renderWithRouter(<FoldersPage />);
    
    const addButton = screen.getByText('Add New Folder');
    fireEvent.click(addButton);
    
    expect(screen.getByText('Create New Folder')).toBeInTheDocument();
    expect(screen.getByLabelText('Folder Name *')).toBeInTheDocument();
    expect(screen.getByLabelText('Description')).toBeInTheDocument();
  });

  it('closes new folder form when cancel button is clicked', async () => {
    renderWithRouter(<FoldersPage />);
    
    const addButton = screen.getByText('Add New Folder');
    fireEvent.click(addButton);
    
    expect(screen.getByText('Create New Folder')).toBeInTheDocument();
    
    const cancelButton = screen.getByText('Cancel');
    fireEvent.click(cancelButton);
    
    await waitFor(() => {
      expect(screen.queryByText('Create New Folder')).not.toBeInTheDocument();
    });
  });

  it('creates folder when form is submitted', async () => {
    const mockCreateFolder = require('../../../src/services/fileService').createFolder;
    mockCreateFolder.mockResolvedValue({ success: true, folder_id: 'new-folder' });
    
    renderWithRouter(<FoldersPage />);
    
    const addButton = screen.getByText('Add New Folder');
    fireEvent.click(addButton);
    
    const nameInput = screen.getByLabelText('Folder Name *');
    const descriptionInput = screen.getByLabelText('Description');
    
    fireEvent.change(nameInput, { target: { value: 'New Test Folder' } });
    fireEvent.change(descriptionInput, { target: { value: 'A new test folder' } });
    
    const submitButton = screen.getByText('Create Folder');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockCreateFolder).toHaveBeenCalledWith({
        name: 'New Test Folder',
        description: 'A new test folder'
      });
    });
  });

  it('shows success message when folder is created', async () => {
    const mockCreateFolder = require('../../../src/services/fileService').createFolder;
    mockCreateFolder.mockResolvedValue({ success: true, folder_id: 'new-folder' });
    
    renderWithRouter(<FoldersPage />);
    
    const addButton = screen.getByText('Add New Folder');
    fireEvent.click(addButton);
    
    const nameInput = screen.getByLabelText('Folder Name *');
    fireEvent.change(nameInput, { target: { value: 'New Test Folder' } });
    
    const submitButton = screen.getByText('Create Folder');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Folder created successfully')).toBeInTheDocument();
    });
  });

  it('shows error message when folder creation fails', async () => {
    const mockCreateFolder = require('../../../src/services/fileService').createFolder;
    mockCreateFolder.mockRejectedValue(new Error('Failed to create folder'));
    
    renderWithRouter(<FoldersPage />);
    
    const addButton = screen.getByText('Add New Folder');
    fireEvent.click(addButton);
    
    const nameInput = screen.getByLabelText('Folder Name *');
    fireEvent.change(nameInput, { target: { value: 'New Test Folder' } });
    
    const submitButton = screen.getByText('Create Folder');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Failed to create folder')).toBeInTheDocument();
    });
  });

  it('opens edit folder form when edit button is clicked', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const editButtons = screen.getAllByText('Edit');
      fireEvent.click(editButtons[0]);
    });
    
    expect(screen.getByText('Edit Folder')).toBeInTheDocument();
    expect(screen.getByDisplayValue('Test Folder 1')).toBeInTheDocument();
    expect(screen.getByDisplayValue('A test folder for documents')).toBeInTheDocument();
  });

  it('updates folder when edit form is submitted', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    const mockUpdateFolder = require('../../../src/services/fileService').updateFolder;
    mockGetFolders.mockResolvedValue(mockFolders);
    mockUpdateFolder.mockResolvedValue({ success: true });
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const editButtons = screen.getAllByText('Edit');
      fireEvent.click(editButtons[0]);
    });
    
    const nameInput = screen.getByDisplayValue('Test Folder 1');
    fireEvent.change(nameInput, { target: { value: 'Updated Folder Name' } });
    
    const submitButton = screen.getByText('Update Folder');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockUpdateFolder).toHaveBeenCalledWith('folder-1', {
        name: 'Updated Folder Name',
        description: 'A test folder for documents'
      });
    });
  });

  it('deletes folder when delete button is clicked', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    const mockDeleteFolder = require('../../../src/services/fileService').deleteFolder;
    mockGetFolders.mockResolvedValue(mockFolders);
    mockDeleteFolder.mockResolvedValue({ success: true });
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const deleteButtons = screen.getAllByText('Delete');
      fireEvent.click(deleteButtons[0]);
    });
    
    await waitFor(() => {
      expect(mockDeleteFolder).toHaveBeenCalledWith('folder-1');
    });
  });

  it('shows confirmation dialog before deleting folder', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const deleteButtons = screen.getAllByText('Delete');
      fireEvent.click(deleteButtons[0]);
    });
    
    expect(screen.getByText('Are you sure you want to delete this folder?')).toBeInTheDocument();
    expect(screen.getByText('Cancel')).toBeInTheDocument();
    expect(screen.getByText('Delete')).toBeInTheDocument();
  });

  it('filters folders by client ID', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const clientFilter = screen.getByLabelText('Filter by Client');
      fireEvent.change(clientFilter, { target: { value: 'client-1' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Test Folder 1')).toBeInTheDocument();
      expect(screen.queryByText('Test Folder 2')).not.toBeInTheDocument();
    });
  });

  it('searches folders by name', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const searchInput = screen.getByPlaceholderText('Search folders...');
      fireEvent.change(searchInput, { target: { value: 'Test Folder 1' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Test Folder 1')).toBeInTheDocument();
      expect(screen.queryByText('Test Folder 2')).not.toBeInTheDocument();
    });
  });

  it('shows empty state when no folders are available', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue([]);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      expect(screen.getByText('No folders found')).toBeInTheDocument();
      expect(screen.getByText('Create a folder to get started')).toBeInTheDocument();
    });
  });

  it('handles folder loading errors gracefully', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockRejectedValue(new Error('Failed to fetch folders'));
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Error loading folders')).toBeInTheDocument();
      expect(screen.getByText('Please try again later')).toBeInTheDocument();
    });
  });

  it('refreshes folder list when refresh button is clicked', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const refreshButton = screen.getByText('Refresh');
      fireEvent.click(refreshButton);
    });
    
    expect(mockGetFolders).toHaveBeenCalledTimes(2);
  });

  it('displays folder count information', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Total Folders: 2')).toBeInTheDocument();
    });
  });

  it('updates folder count when filters are applied', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const searchInput = screen.getByPlaceholderText('Search folders...');
      fireEvent.change(searchInput, { target: { value: 'Test Folder 1' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Total Folders: 1')).toBeInTheDocument();
    });
  });

  it('validates required fields in folder form', async () => {
    renderWithRouter(<FoldersPage />);
    
    const addButton = screen.getByText('Add New Folder');
    fireEvent.click(addButton);
    
    const submitButton = screen.getByText('Create Folder');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Folder name is required')).toBeInTheDocument();
    });
  });

  it('shows folder navigation links', async () => {
    const mockGetFolders = require('../../../src/services/fileService').getFolders;
    mockGetFolders.mockResolvedValue(mockFolders);
    
    renderWithRouter(<FoldersPage />);
    
    await waitFor(() => {
      const folderLinks = screen.getAllByText('Test Folder 1');
      expect(folderLinks).toHaveLength(1);
    });
  });
});
