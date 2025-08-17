import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import FilesPage from '../../../src/pages/FilesPage';

// Mock the services
jest.mock('../../../src/services/fileService', () => ({
  getFiles: jest.fn(),
  uploadFile: jest.fn(),
  deleteFile: jest.fn(),
  moveFile: jest.fn(),
}));

const mockFiles = [
  {
    id: 'file-1',
    name: 'document1.pdf',
    size: 1024000,
    uploaded_at: '2024-01-01T10:00:00',
    status: 'processed',
    client_id: 'client-1',
    folder_id: 'folder-1',
    file_type: 'pdf'
  },
  {
    id: 'file-2',
    name: 'document2.pdf',
    size: 2048000,
    uploaded_at: '2024-01-02T10:00:00',
    status: 'pending',
    client_id: 'client-2',
    folder_id: 'folder-2',
    file_type: 'pdf'
  }
];

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('FilesPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders files page with title', () => {
    renderWithRouter(<FilesPage />);
    expect(screen.getByText('File Management')).toBeInTheDocument();
  });

  it('displays files list when available', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      expect(screen.getByText('document1.pdf')).toBeInTheDocument();
      expect(screen.getByText('document2.pdf')).toBeInTheDocument();
    });
  });

  it('shows file details correctly', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      expect(screen.getByText('1.0 MB')).toBeInTheDocument();
      expect(screen.getByText('2.0 MB')).toBeInTheDocument();
      expect(screen.getByText('processed')).toBeInTheDocument();
      expect(screen.getByText('pending')).toBeInTheDocument();
    });
  });

  it('displays file upload date', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Jan 1, 2024')).toBeInTheDocument();
      expect(screen.getByText('Jan 2, 2024')).toBeInTheDocument();
    });
  });

  it('shows file actions for each file', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const viewButtons = screen.getAllByText('View');
      const deleteButtons = screen.getAllByText('Delete');
      const moveButtons = screen.getAllByText('Move');
      
      expect(viewButtons).toHaveLength(2);
      expect(deleteButtons).toHaveLength(2);
      expect(moveButtons).toHaveLength(2);
    });
  });

  it('shows upload file button', () => {
    renderWithRouter(<FilesPage />);
    expect(screen.getByText('Upload File')).toBeInTheDocument();
  });

  it('opens file upload form when upload button is clicked', () => {
    renderWithRouter(<FilesPage />);
    
    const uploadButton = screen.getByText('Upload File');
    fireEvent.click(uploadButton);
    
    expect(screen.getByText('Upload New File')).toBeInTheDocument();
    expect(screen.getByLabelText('Select File')).toBeInTheDocument();
  });

  it('closes file upload form when cancel button is clicked', async () => {
    renderWithRouter(<FilesPage />);
    
    const uploadButton = screen.getByText('Upload File');
    fireEvent.click(uploadButton);
    
    expect(screen.getByText('Upload New File')).toBeInTheDocument();
    
    const cancelButton = screen.getByText('Cancel');
    fireEvent.click(cancelButton);
    
    await waitFor(() => {
      expect(screen.queryByText('Upload New File')).not.toBeInTheDocument();
    });
  });

  it('uploads file when form is submitted', async () => {
    const mockUploadFile = require('../../../src/services/fileService').uploadFile;
    mockUploadFile.mockResolvedValue({ success: true, file_id: 'new-file' });
    
    renderWithRouter(<FilesPage />);
    
    const uploadButton = screen.getByText('Upload File');
    fireEvent.click(uploadButton);
    
    const fileInput = screen.getByLabelText('Select File');
    const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    const submitButton = screen.getByText('Upload');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockUploadFile).toHaveBeenCalledWith(file);
    });
  });

  it('shows success message when file is uploaded', async () => {
    const mockUploadFile = require('../../../src/services/fileService').uploadFile;
    mockUploadFile.mockResolvedValue({ success: true, file_id: 'new-file' });
    
    renderWithRouter(<FilesPage />);
    
    const uploadButton = screen.getByText('Upload File');
    fireEvent.click(uploadButton);
    
    const fileInput = screen.getByLabelText('Select File');
    const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    const submitButton = screen.getByText('Upload');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('File uploaded successfully')).toBeInTheDocument();
    });
  });

  it('shows error message when file upload fails', async () => {
    const mockUploadFile = require('../../../src/services/fileService').uploadFile;
    mockUploadFile.mockRejectedValue(new Error('Failed to upload file'));
    
    renderWithRouter(<FilesPage />);
    
    const uploadButton = screen.getByText('Upload File');
    fireEvent.click(uploadButton);
    
    const fileInput = screen.getByLabelText('Select File');
    const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
    
    fireEvent.change(fileInput, { target: { files: [file] } });
    
    const submitButton = screen.getByText('Upload');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Failed to upload file')).toBeInTheDocument();
    });
  });

  it('deletes file when delete button is clicked', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    const mockDeleteFile = require('../../../src/services/fileService').deleteFile;
    mockGetFiles.mockResolvedValue(mockFiles);
    mockDeleteFile.mockResolvedValue({ success: true });
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const deleteButtons = screen.getAllByText('Delete');
      fireEvent.click(deleteButtons[0]);
    });
    
    await waitFor(() => {
      expect(mockDeleteFile).toHaveBeenCalledWith('file-1');
    });
  });

  it('shows confirmation dialog before deleting file', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const deleteButtons = screen.getAllByText('Delete');
      fireEvent.click(deleteButtons[0]);
    });
    
    expect(screen.getByText('Are you sure you want to delete this file?')).toBeInTheDocument();
    expect(screen.getByText('Cancel')).toBeInTheDocument();
    expect(screen.getByText('Delete')).toBeInTheDocument();
  });

  it('moves file when move button is clicked', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    const mockMoveFile = require('../../../src/services/fileService').moveFile;
    mockGetFiles.mockResolvedValue(mockFiles);
    mockMoveFile.mockResolvedValue({ success: true });
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const moveButtons = screen.getAllByText('Move');
      fireEvent.click(moveButtons[0]);
    });
    
    expect(screen.getByText('Move File')).toBeInTheDocument();
    expect(screen.getByLabelText('Select Destination Folder')).toBeInTheDocument();
  });

  it('executes file move when move form is submitted', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    const mockMoveFile = require('../../../src/services/fileService').moveFile;
    mockGetFiles.mockResolvedValue(mockFiles);
    mockMoveFile.mockResolvedValue({ success: true });
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const moveButtons = screen.getAllByText('Move');
      fireEvent.click(moveButtons[0]);
    });
    
    const folderSelect = screen.getByLabelText('Select Destination Folder');
    fireEvent.change(folderSelect, { target: { value: 'folder-2' } });
    
    const submitButton = screen.getByText('Move File');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockMoveFile).toHaveBeenCalledWith('file-1', 'folder-2');
    });
  });

  it('filters files by status', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const statusFilter = screen.getByLabelText('Filter by Status');
      fireEvent.change(statusFilter, { target: { value: 'processed' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('document1.pdf')).toBeInTheDocument();
      expect(screen.queryByText('document2.pdf')).not.toBeInTheDocument();
    });
  });

  it('filters files by file type', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const typeFilter = screen.getByLabelText('Filter by Type');
      fireEvent.change(typeFilter, { target: { value: 'pdf' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('document1.pdf')).toBeInTheDocument();
      expect(screen.getByText('document2.pdf')).toBeInTheDocument();
    });
  });

  it('searches files by name', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const searchInput = screen.getByPlaceholderText('Search files...');
      fireEvent.change(searchInput, { target: { value: 'document1' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('document1.pdf')).toBeInTheDocument();
      expect(screen.queryByText('document2.pdf')).not.toBeInTheDocument();
    });
  });

  it('shows empty state when no files are available', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue([]);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      expect(screen.getByText('No files found')).toBeInTheDocument();
      expect(screen.getByText('Upload a file to get started')).toBeInTheDocument();
    });
  });

  it('handles file loading errors gracefully', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockRejectedValue(new Error('Failed to fetch files'));
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Error loading files')).toBeInTheDocument();
      expect(screen.getByText('Please try again later')).toBeInTheDocument();
    });
  });

  it('refreshes file list when refresh button is clicked', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const refreshButton = screen.getByText('Refresh');
      fireEvent.click(refreshButton);
    });
    
    expect(mockGetFiles).toHaveBeenCalledTimes(2);
  });

  it('displays file count information', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Total Files: 2')).toBeInTheDocument();
    });
  });

  it('updates file count when filters are applied', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const statusFilter = screen.getByLabelText('Filter by Status');
      fireEvent.change(statusFilter, { target: { value: 'processed' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Total Files: 1')).toBeInTheDocument();
    });
  });

  it('shows file type badges', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const typeBadges = screen.getAllByText('PDF');
      expect(typeBadges).toHaveLength(2);
    });
  });

  it('displays file size in appropriate units', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      expect(screen.getByText('1.0 MB')).toBeInTheDocument();
      expect(screen.getByText('2.0 MB')).toBeInTheDocument();
    });
  });

  it('validates file upload form', async () => {
    renderWithRouter(<FilesPage />);
    
    const uploadButton = screen.getByText('Upload File');
    fireEvent.click(uploadButton);
    
    const submitButton = screen.getByText('Upload');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Please select a file to upload')).toBeInTheDocument();
    });
  });

  it('shows file navigation links', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<FilesPage />);
    
    await waitFor(() => {
      const fileLinks = screen.getAllByText('document1.pdf');
      expect(fileLinks).toHaveLength(1);
    });
  });
});
