/**
 * Tests for FileManagement component
 */

import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import { FileManagement } from '../../../frontend/src/components/FileManagement';
import { AppContext } from '../../../frontend/src/context/AppContext';
import type { File, Folder, Client } from '../../../frontend/src/types/enhanced';

// Mock react-icons
jest.mock('react-icons/fa', () => ({
  FaEye: () => <span data-testid="fa-eye">👁️</span>,
  FaFile: () => <span data-testid="fa-file">📄</span>,
  FaTrash: () => <span data-testid="fa-trash">🗑️</span>,
  FaTimes: () => <span data-testid="fa-times">✖️</span>,
  FaSearch: () => <span data-testid="fa-search">🔍</span>,
  FaFileAlt: () => <span data-testid="fa-file-alt">📝</span>,
  FaUpload: () => <span data-testid="fa-upload">📤</span>,
  FaDownload: () => <span data-testid="fa-download">📥</span>,
  FaList: () => <span data-testid="fa-list">📋</span>,
  FaFolder: () => <span data-testid="fa-folder">📁</span>,
  FaCog: () => <span data-testid="fa-cog">⚙️</span>,
}));

// Mock fetch
global.fetch = jest.fn();

// Mock useNavigate
const mockNavigate = jest.fn();
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: () => mockNavigate,
  useLocation: () => ({ state: {} }),
}));

// Sample test data
const mockClient: Client = {
  id: 'client-1',
  name: 'Test Client',
  gstin: '22AAAAA0000A1Z5',
  pan: 'ABCDE1234F',
  address: '123 Test Street',
  contact_info: { phone: '1234567890', email: 'test@example.com' },
  created_at: new Date('2024-01-01'),
  updated_at: new Date('2024-01-01'),
  source_document_id: 'doc-1',
  extracted_metadata: { industry: 'Technology' }
};

const mockFolder: Folder = {
  id: 'folder-1',
  name: 'Test Folder',
  client_id: 'client-1',
  description: 'Test folder description',
  created_at: new Date('2024-01-01'),
  updated_at: new Date('2024-01-01'),
  status: 'active',
  total_files: 5,
  processed_files: 3
};

const mockFile: File = {
  id: 'file-1',
  filename: 'test-document.pdf',
  folder_id: 'folder-1',
  client_id: 'client-1',
  file_path: '/path/to/test-document.pdf',
  file_size: 1024000,
  file_type: 'application/pdf',
  is_password_protected: false,
  password: null,
  upload_timestamp: new Date('2024-01-01'),
  processing_status: 'completed',
  extracted_data: { text: 'Sample extracted text' },
  chunks: [],
  metadata: { pages: 10 },
  chunks_directory: '/path/to/chunks',
  extracted_data_directory: '/path/to/extracted',
  consolidated_data_path: '/path/to/consolidated.json',
  processing_logs: [],
  chunk_count: 5,
  processing_started_at: new Date('2024-01-01'),
  processing_completed_at: new Date('2024-01-01')
};

const mockAppContextValue = {
  state: {
    selectedClient: mockClient,
    selectedFolder: mockFolder,
    files: [mockFile],
    folders: [mockFolder],
    clients: [mockClient]
  },
  setSelectedClient: jest.fn(),
  setSelectedFolder: jest.fn(),
  setFiles: jest.fn(),
  setFolders: jest.fn(),
  setClients: jest.fn()
};

const renderFileManagement = (props = {}) => {
  return render(
    <BrowserRouter>
      <AppContext.Provider value={mockAppContextValue}>
        <FileManagement
          selectedFolder={mockFolder}
          selectedClient={mockClient}
          onFileSelect={jest.fn()}
          onClientChange={jest.fn()}
          onFolderChange={jest.fn()}
          {...props}
        />
      </AppContext.Provider>
    </BrowserRouter>
  );
};

describe('FileManagement Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (global.fetch as jest.Mock).mockClear();
  });

  describe('Component Rendering', () => {
    it('renders without crashing', () => {
      renderFileManagement();
      expect(screen.getByText('File Management')).toBeInTheDocument();
    });

    it('displays the correct title', () => {
      renderFileManagement();
      expect(screen.getByText('File Management')).toBeInTheDocument();
    });

    it('shows upload button', () => {
      renderFileManagement();
      expect(screen.getByText('Upload File')).toBeInTheDocument();
    });

    it('shows search input', () => {
      renderFileManagement();
      expect(screen.getByPlaceholderText('Search files...')).toBeInTheDocument();
    });

    it('displays file list when files exist', async () => {
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => [mockFile]
      });

      renderFileManagement();
      
      await waitFor(() => {
        expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      });
    });

    it('displays empty state when no files exist', async () => {
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => []
      });

      renderFileManagement();
      
      await waitFor(() => {
        expect(screen.getByText('No files found')).toBeInTheDocument();
      });
    });
  });

  describe('File Upload Functionality', () => {
    it('opens upload form when upload button is clicked', async () => {
      const user = userEvent.setup();
      renderFileManagement();

      const uploadButton = screen.getByText('Upload File');
      await user.click(uploadButton);

      expect(screen.getByText('Upload New File')).toBeInTheDocument();
      expect(screen.getByLabelText('File Name')).toBeInTheDocument();
      expect(screen.getByLabelText('Folder')).toBeInTheDocument();
      expect(screen.getByLabelText('Description')).toBeInTheDocument();
    });

    it('closes upload form when cancel button is clicked', async () => {
      const user = userEvent.setup();
      renderFileManagement();

      // Open upload form
      const uploadButton = screen.getByText('Upload File');
      await user.click(uploadButton);

      // Close upload form
      const cancelButton = screen.getByText('Cancel');
      await user.click(cancelButton);

      expect(screen.queryByText('Upload New File')).not.toBeInTheDocument();
    });

    it('submits upload form with correct data', async () => {
      const user = userEvent.setup();
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => ({ success: true })
      });

      renderFileManagement();

      // Open upload form
      const uploadButton = screen.getByText('Upload File');
      await user.click(uploadButton);

      // Fill form
      await user.type(screen.getByLabelText('File Name'), 'new-file.pdf');
      await user.selectOptions(screen.getByLabelText('Folder'), 'folder-1');
      await user.type(screen.getByLabelText('Description'), 'Test description');

      // Submit form
      const submitButton = screen.getByText('Upload');
      await user.click(submitButton);

      await waitFor(() => {
        expect(global.fetch).toHaveBeenCalledWith('/api/files', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            name: 'new-file.pdf',
            folder_id: 'folder-1',
            description: 'Test description',
            file_type: '',
            file_size: 0
          })
        });
      });
    });

    it('handles upload form validation errors', async () => {
      const user = userEvent.setup();
      renderFileManagement();

      // Open upload form
      const uploadButton = screen.getByText('Upload File');
      await user.click(uploadButton);

      // Try to submit without required fields
      const submitButton = screen.getByText('Upload');
      await user.click(submitButton);

      // Should show validation errors
      expect(screen.getByText('File name is required')).toBeInTheDocument();
      expect(screen.getByText('Folder is required')).toBeInTheDocument();
    });
  });

  describe('File Search Functionality', () => {
    it('filters files based on search term', async () => {
      const user = userEvent.setup();
      const mockFiles = [
        { ...mockFile, filename: 'document1.pdf' },
        { ...mockFile, id: 'file-2', filename: 'document2.pdf' },
        { ...mockFile, id: 'file-3', filename: 'report.pdf' }
      ];

      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => mockFiles
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('document1.pdf')).toBeInTheDocument();
        expect(screen.getByText('document2.pdf')).toBeInTheDocument();
        expect(screen.getByText('report.pdf')).toBeInTheDocument();
      });

      // Search for documents
      const searchInput = screen.getByPlaceholderText('Search files...');
      await user.type(searchInput, 'document');

      await waitFor(() => {
        expect(screen.getByText('document1.pdf')).toBeInTheDocument();
        expect(screen.getByText('document2.pdf')).toBeInTheDocument();
        expect(screen.queryByText('report.pdf')).not.toBeInTheDocument();
      });
    });

    it('clears search results when search term is empty', async () => {
      const user = userEvent.setup();
      const mockFiles = [
        { ...mockFile, filename: 'document1.pdf' },
        { ...mockFile, id: 'file-2', filename: 'document2.pdf' }
      ];

      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => mockFiles
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('document1.pdf')).toBeInTheDocument();
        expect(screen.getByText('document2.pdf')).toBeInTheDocument();
      });

      // Search for documents
      const searchInput = screen.getByPlaceholderText('Search files...');
      await user.type(searchInput, 'document');

      // Clear search
      await user.clear(searchInput);

      await waitFor(() => {
        expect(screen.getByText('document1.pdf')).toBeInTheDocument();
        expect(screen.getByText('document2.pdf')).toBeInTheDocument();
      });
    });
  });

  describe('File Operations', () => {
    it('opens file details modal when view button is clicked', async () => {
      const user = userEvent.setup();
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => [mockFile]
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      });

      // Click view button
      const viewButton = screen.getByTestId('fa-eye').closest('button');
      expect(viewButton).toBeInTheDocument();
      await user.click(viewButton!);

      // Modal should open
      expect(screen.getByText('File Details')).toBeInTheDocument();
      expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
    });

    it('closes file details modal when close button is clicked', async () => {
      const user = userEvent.setup();
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => [mockFile]
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      });

      // Open modal
      const viewButton = screen.getByTestId('fa-eye').closest('button');
      await user.click(viewButton!);

      // Close modal
      const closeButton = screen.getByTestId('fa-times').closest('button');
      await user.click(closeButton!);

      expect(screen.queryByText('File Details')).not.toBeInTheDocument();
    });

    it('deletes file when delete button is clicked', async () => {
      const user = userEvent.setup();
      (global.fetch as jest.Mock)
        .mockResolvedValueOnce({
          ok: true,
          json: async () => [mockFile]
        })
        .mockResolvedValueOnce({
          ok: true,
          json: async () => ({ success: true })
        });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      });

      // Click delete button
      const deleteButton = screen.getByTestId('fa-trash').closest('button');
      expect(deleteButton).toBeInTheDocument();
      await user.click(deleteButton!);

      // Confirm deletion
      const confirmButton = screen.getByText('Delete');
      await user.click(confirmButton);

      await waitFor(() => {
        expect(global.fetch).toHaveBeenCalledWith('/api/files/file-1', {
          method: 'DELETE'
        });
      });
    });

    it('downloads file when download button is clicked', async () => {
      const user = userEvent.setup();
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => [mockFile]
      });

      // Mock window.open
      const mockOpen = jest.fn();
      Object.defineProperty(window, 'open', {
        value: mockOpen,
        writable: true
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      });

      // Click download button
      const downloadButton = screen.getByTestId('fa-download').closest('button');
      expect(downloadButton).toBeInTheDocument();
      await user.click(downloadButton!);

      expect(mockOpen).toHaveBeenCalledWith('/api/files/file-1/download', '_blank');
    });
  });

  describe('Drag and Drop Functionality', () => {
    it('shows drag over state when file is dragged over', async () => {
      renderFileManagement();

      const dropZone = screen.getByTestId('file-drop-zone');
      
      fireEvent.dragOver(dropZone);
      
      expect(screen.getByText('Drop files here to upload')).toBeInTheDocument();
    });

    it('hides drag over state when file is dragged out', async () => {
      renderFileManagement();

      const dropZone = screen.getByTestId('file-drop-zone');
      
      fireEvent.dragOver(dropZone);
      fireEvent.dragLeave(dropZone);
      
      expect(screen.queryByText('Drop files here to upload')).not.toBeInTheDocument();
    });

    it('handles file drop correctly', async () => {
      const user = userEvent.setup();
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => ({ success: true })
      });

      renderFileManagement();

      const dropZone = screen.getByTestId('file-drop-zone');
      
      const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
      
      fireEvent.drop(dropZone, {
        dataTransfer: {
          files: [file]
        }
      });

      await waitFor(() => {
        expect(global.fetch).toHaveBeenCalledWith('/api/files/upload', expect.any(FormData));
      });
    });
  });

  describe('File Status Display', () => {
    it('displays correct processing status', async () => {
      const mockFilesWithStatus = [
        { ...mockFile, processing_status: 'pending' },
        { ...mockFile, id: 'file-2', processing_status: 'processing' },
        { ...mockFile, id: 'file-3', processing_status: 'completed' },
        { ...mockFile, id: 'file-4', processing_status: 'failed' }
      ];

      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => mockFilesWithStatus
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('Pending')).toBeInTheDocument();
        expect(screen.getByText('Processing')).toBeInTheDocument();
        expect(screen.getByText('Completed')).toBeInTheDocument();
        expect(screen.getByText('Failed')).toBeInTheDocument();
      });
    });

    it('shows password protection indicator', async () => {
      const protectedFile = { ...mockFile, is_password_protected: true };
      
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => [protectedFile]
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('🔒')).toBeInTheDocument();
      });
    });
  });

  describe('Error Handling', () => {
    it('displays error message when API call fails', async () => {
      (global.fetch as jest.Mock).mockRejectedValueOnce(new Error('API Error'));

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('Failed to fetch files')).toBeInTheDocument();
      });
    });

    it('handles network errors gracefully', async () => {
      (global.fetch as jest.Mock).mockRejectedValueOnce(new Error('Network Error'));

      renderFileManagement();

      await waitFor(() => {
        expect(screen.getByText('Failed to fetch files')).toBeInTheDocument();
      });
    });
  });

  describe('Loading States', () => {
    it('shows loading spinner while fetching files', async () => {
      (global.fetch as jest.Mock).mockImplementationOnce(() => 
        new Promise(resolve => setTimeout(resolve, 100))
      );

      renderFileManagement();

      expect(screen.getByTestId('loading-spinner')).toBeInTheDocument();
    });

    it('hides loading spinner when files are loaded', async () => {
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => [mockFile]
      });

      renderFileManagement();

      await waitFor(() => {
        expect(screen.queryByTestId('loading-spinner')).not.toBeInTheDocument();
      });
    });
  });

  describe('Context Integration', () => {
    it('uses selected client from context', () => {
      renderFileManagement();
      
      expect(screen.getByText('Test Client')).toBeInTheDocument();
    });

    it('uses selected folder from context', () => {
      renderFileManagement();
      
      expect(screen.getByText('Test Folder')).toBeInTheDocument();
    });

    it('calls onFileSelect when file is selected', async () => {
      const mockOnFileSelect = jest.fn();
      (global.fetch as jest.Mock).mockResolvedValueOnce({
        ok: true,
        json: async () => [mockFile]
      });

      renderFileManagement({ onFileSelect: mockOnFileSelect });

      await waitFor(() => {
        expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      });

      // Click on file
      const fileElement = screen.getByText('test-document.pdf');
      await userEvent.click(fileElement);

      expect(mockOnFileSelect).toHaveBeenCalledWith(mockFile);
    });
  });

  describe('Responsive Design', () => {
    it('adapts to different screen sizes', () => {
      // Mock window resize
      Object.defineProperty(window, 'innerWidth', {
        writable: true,
        configurable: true,
        value: 768
      });

      renderFileManagement();

      // Component should render without errors
      expect(screen.getByText('File Management')).toBeInTheDocument();
    });
  });
});
