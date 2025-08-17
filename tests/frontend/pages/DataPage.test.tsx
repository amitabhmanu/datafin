import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import DataPage from '../../../src/pages/DataPage';

// Mock the services
jest.mock('../../../src/services/fileService', () => ({
  getFiles: jest.fn(),
  getFileData: jest.fn(),
  deleteFile: jest.fn(),
}));

jest.mock('../../../src/services/processingService', () => ({
  processFile: jest.fn(),
  getProcessingStatus: jest.fn(),
}));

const mockFiles = [
  {
    id: 'file-1',
    name: 'test-document.pdf',
    size: 1024000,
    uploaded_at: '2024-01-01T00:00:00',
    status: 'processed',
    client_id: 'client-1'
  },
  {
    id: 'file-2',
    name: 'another-doc.pdf',
    size: 2048000,
    uploaded_at: '2024-01-02T00:00:00',
    status: 'pending',
    client_id: 'client-2'
  }
];

const mockFileData = {
  id: 'file-1',
  extracted_data: {
    client_name: 'Test Client',
    gstin: '27TEST1234A1Z5',
    pan: 'TEST1234A'
  },
  processing_metadata: {
    chunks: 5,
    processing_time: 120
  }
};

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('DataPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders data page with title', () => {
    renderWithRouter(<DataPage />);
    expect(screen.getByText('Data Management')).toBeInTheDocument();
  });

  it('displays file list when files are available', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      expect(screen.getByText('another-doc.pdf')).toBeInTheDocument();
    });
  });

  it('shows file details correctly', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<DataPage />);
    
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
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Jan 1, 2024')).toBeInTheDocument();
      expect(screen.getByText('Jan 2, 2024')).toBeInTheDocument();
    });
  });

  it('shows file actions for each file', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const viewButtons = screen.getAllByText('View');
      const deleteButtons = screen.getAllByText('Delete');
      
      expect(viewButtons).toHaveLength(2);
      expect(deleteButtons).toHaveLength(2);
    });
  });

  it('opens file details modal when view button is clicked', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    const mockGetFileData = require('../../../src/services/fileService').getFileData;
    mockGetFiles.mockResolvedValue(mockFiles);
    mockGetFileData.mockResolvedValue(mockFileData);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const viewButtons = screen.getAllByText('View');
      fireEvent.click(viewButtons[0]);
    });
    
    await waitFor(() => {
      expect(screen.getByText('File Details')).toBeInTheDocument();
      expect(screen.getByText('Test Client')).toBeInTheDocument();
      expect(screen.getByText('27TEST1234A1Z5')).toBeInTheDocument();
    });
  });

  it('closes file details modal when close button is clicked', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    const mockGetFileData = require('../../../src/services/fileService').getFileData;
    mockGetFiles.mockResolvedValue(mockFiles);
    mockGetFileData.mockResolvedValue(mockFileData);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const viewButtons = screen.getAllByText('View');
      fireEvent.click(viewButtons[0]);
    });
    
    await waitFor(() => {
      const closeButton = screen.getByText('Close');
      fireEvent.click(closeButton);
    });
    
    await waitFor(() => {
      expect(screen.queryByText('File Details')).not.toBeInTheDocument();
    });
  });

  it('deletes file when delete button is clicked', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    const mockDeleteFile = require('../../../src/services/fileService').deleteFile;
    mockGetFiles.mockResolvedValue(mockFiles);
    mockDeleteFile.mockResolvedValue({ success: true });
    
    renderWithRouter(<DataPage />);
    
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
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const deleteButtons = screen.getAllByText('Delete');
      fireEvent.click(deleteButtons[0]);
    });
    
    expect(screen.getByText('Are you sure you want to delete this file?')).toBeInTheDocument();
    expect(screen.getByText('Cancel')).toBeInTheDocument();
    expect(screen.getByText('Delete')).toBeInTheDocument();
  });

  it('filters files by status', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const statusFilter = screen.getByLabelText('Filter by Status');
      fireEvent.change(statusFilter, { target: { value: 'processed' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      expect(screen.queryByText('another-doc.pdf')).not.toBeInTheDocument();
    });
  });

  it('searches files by name', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const searchInput = screen.getByPlaceholderText('Search files...');
      fireEvent.change(searchInput, { target: { value: 'test' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
      expect(screen.queryByText('another-doc.pdf')).not.toBeInTheDocument();
    });
  });

  it('shows empty state when no files are available', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue([]);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      expect(screen.getByText('No files found')).toBeInTheDocument();
      expect(screen.getByText('Upload a file to get started')).toBeInTheDocument();
    });
  });

  it('displays processing metadata in file details', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    const mockGetFileData = require('../../../src/services/fileService').getFileData;
    mockGetFiles.mockResolvedValue(mockFiles);
    mockGetFileData.mockResolvedValue(mockFileData);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const viewButtons = screen.getAllByText('View');
      fireEvent.click(viewButtons[0]);
    });
    
    await waitFor(() => {
      expect(screen.getByText('Processing Metadata')).toBeInTheDocument();
      expect(screen.getByText('5 chunks')).toBeInTheDocument();
      expect(screen.getByText('120 seconds')).toBeInTheDocument();
    });
  });

  it('handles file processing errors gracefully', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockRejectedValue(new Error('Failed to fetch files'));
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Error loading files')).toBeInTheDocument();
      expect(screen.getByText('Please try again later')).toBeInTheDocument();
    });
  });

  it('refreshes file list when refresh button is clicked', async () => {
    const mockGetFiles = require('../../../src/services/fileService').getFiles;
    mockGetFiles.mockResolvedValue(mockFiles);
    
    renderWithRouter(<DataPage />);
    
    await waitFor(() => {
      const refreshButton = screen.getByText('Refresh');
      fireEvent.click(refreshButton);
    });
    
    expect(mockGetFiles).toHaveBeenCalledTimes(2);
  });
});
