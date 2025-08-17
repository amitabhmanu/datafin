import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import BatchProcessingPage from '../../../src/pages/BatchProcessingPage';

// Mock the services
jest.mock('../../../src/services/processingService', () => ({
  startBatchProcessing: jest.fn(),
  getBatchJobs: jest.fn(),
  cancelBatchJob: jest.fn(),
}));

jest.mock('../../../src/services/fileService', () => ({
  getFiles: jest.fn(),
  uploadFiles: jest.fn(),
}));

const mockBatchJobs = [
  {
    id: 'batch-1',
    name: 'Test Batch 1',
    status: 'running',
    progress: 45,
    total_files: 10,
    processed_files: 4,
    created_at: '2024-01-01T10:00:00',
    estimated_completion: '2024-01-01T10:30:00'
  },
  {
    id: 'batch-2',
    name: 'Test Batch 2',
    status: 'completed',
    progress: 100,
    total_files: 5,
    processed_files: 5,
    created_at: '2024-01-01T09:00:00',
    completed_at: '2024-01-01T09:15:00'
  }
];

const mockFiles = [
  { id: 'file-1', name: 'document1.pdf', size: 1024000 },
  { id: 'file-2', name: 'document2.pdf', size: 2048000 }
];

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('BatchProcessingPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders batch processing page with title', () => {
    renderWithRouter(<BatchProcessingPage />);
    expect(screen.getByText('Batch Processing')).toBeInTheDocument();
  });

  it('displays batch jobs list when available', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Test Batch 1')).toBeInTheDocument();
      expect(screen.getByText('Test Batch 2')).toBeInTheDocument();
    });
  });

  it('shows batch job status correctly', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('running')).toBeInTheDocument();
      expect(screen.getByText('completed')).toBeInTheDocument();
    });
  });

  it('displays batch job progress bars', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('45%')).toBeInTheDocument();
      expect(screen.getByText('100%')).toBeInTheDocument();
    });
  });

  it('shows file count information', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('4 / 10 files processed')).toBeInTheDocument();
      expect(screen.getByText('5 / 5 files processed')).toBeInTheDocument();
    });
  });

  it('displays batch job creation date', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Jan 1, 2024 10:00:00')).toBeInTheDocument();
      expect(screen.getByText('Jan 1, 2024 09:00:00')).toBeInTheDocument();
    });
  });

  it('shows start new batch button', () => {
    renderWithRouter(<BatchProcessingPage />);
    expect(screen.getByText('Start New Batch')).toBeInTheDocument();
  });

  it('opens new batch form when start button is clicked', () => {
    renderWithRouter(<BatchProcessingPage />);
    
    const startButton = screen.getByText('Start New Batch');
    fireEvent.click(startButton);
    
    expect(screen.getByText('Create New Batch Job')).toBeInTheDocument();
    expect(screen.getByLabelText('Batch Name')).toBeInTheDocument();
  });

  it('closes new batch form when cancel button is clicked', async () => {
    renderWithRouter(<BatchProcessingPage />);
    
    const startButton = screen.getByText('Start New Batch');
    fireEvent.click(startButton);
    
    expect(screen.getByText('Create New Batch Job')).toBeInTheDocument();
    
    const cancelButton = screen.getByText('Cancel');
    fireEvent.click(cancelButton);
    
    await waitFor(() => {
      expect(screen.queryByText('Create New Batch Job')).not.toBeInTheDocument();
    });
  });

  it('starts batch processing when form is submitted', async () => {
    const mockStartBatchProcessing = require('../../../src/services/processingService').startBatchProcessing;
    mockStartBatchProcessing.mockResolvedValue({ success: true, job_id: 'new-batch' });
    
    renderWithRouter(<BatchProcessingPage />);
    
    const startButton = screen.getByText('Start New Batch');
    fireEvent.click(startButton);
    
    const nameInput = screen.getByLabelText('Batch Name');
    fireEvent.change(nameInput, { target: { value: 'New Test Batch' } });
    
    const submitButton = screen.getByText('Start Processing');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(mockStartBatchProcessing).toHaveBeenCalledWith({
        name: 'New Test Batch',
        files: []
      });
    });
  });

  it('shows success message when batch is started', async () => {
    const mockStartBatchProcessing = require('../../../src/services/processingService').startBatchProcessing;
    mockStartBatchProcessing.mockResolvedValue({ success: true, job_id: 'new-batch' });
    
    renderWithRouter(<BatchProcessingPage />);
    
    const startButton = screen.getByText('Start New Batch');
    fireEvent.click(startButton);
    
    const nameInput = screen.getByLabelText('Batch Name');
    fireEvent.change(nameInput, { target: { value: 'New Test Batch' } });
    
    const submitButton = screen.getByText('Start Processing');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Batch job started successfully')).toBeInTheDocument();
    });
  });

  it('shows error message when batch start fails', async () => {
    const mockStartBatchProcessing = require('../../../src/services/processingService').startBatchProcessing;
    mockStartBatchProcessing.mockRejectedValue(new Error('Failed to start batch'));
    
    renderWithRouter(<BatchProcessingPage />);
    
    const startButton = screen.getByText('Start New Batch');
    fireEvent.click(startButton);
    
    const nameInput = screen.getByLabelText('Batch Name');
    fireEvent.change(nameInput, { target: { value: 'New Test Batch' } });
    
    const submitButton = screen.getByText('Start Processing');
    fireEvent.click(submitButton);
    
    await waitFor(() => {
      expect(screen.getByText('Failed to start batch job')).toBeInTheDocument();
    });
  });

  it('cancels batch job when cancel button is clicked', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    const mockCancelBatchJob = require('../../../src/services/processingService').cancelBatchJob;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    mockCancelBatchJob.mockResolvedValue({ success: true });
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      const cancelButtons = screen.getAllByText('Cancel');
      fireEvent.click(cancelButtons[0]);
    });
    
    await waitFor(() => {
      expect(mockCancelBatchJob).toHaveBeenCalledWith('batch-1');
    });
  });

  it('shows confirmation dialog before canceling batch job', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      const cancelButtons = screen.getAllByText('Cancel');
      fireEvent.click(cancelButtons[0]);
    });
    
    expect(screen.getByText('Are you sure you want to cancel this batch job?')).toBeInTheDocument();
    expect(screen.getByText('No, Keep Running')).toBeInTheDocument();
    expect(screen.getByText('Yes, Cancel Job')).toBeInTheDocument();
  });

  it('filters batch jobs by status', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      const statusFilter = screen.getByLabelText('Filter by Status');
      fireEvent.change(statusFilter, { target: { value: 'running' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Test Batch 1')).toBeInTheDocument();
      expect(screen.queryByText('Test Batch 2')).not.toBeInTheDocument();
    });
  });

  it('searches batch jobs by name', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      const searchInput = screen.getByPlaceholderText('Search batch jobs...');
      fireEvent.change(searchInput, { target: { value: 'Test Batch 1' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Test Batch 1')).toBeInTheDocument();
      expect(screen.queryByText('Test Batch 2')).not.toBeInTheDocument();
    });
  });

  it('shows empty state when no batch jobs are available', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue([]);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('No batch jobs found')).toBeInTheDocument();
      expect(screen.getByText('Start a new batch job to get started')).toBeInTheDocument();
    });
  });

  it('handles batch job loading errors gracefully', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockRejectedValue(new Error('Failed to fetch batch jobs'));
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Error loading batch jobs')).toBeInTheDocument();
      expect(screen.getByText('Please try again later')).toBeInTheDocument();
    });
  });

  it('refreshes batch jobs list when refresh button is clicked', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      const refreshButton = screen.getByText('Refresh');
      fireEvent.click(refreshButton);
    });
    
    expect(mockGetBatchJobs).toHaveBeenCalledTimes(2);
  });

  it('displays batch job count information', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Total Batch Jobs: 2')).toBeInTheDocument();
    });
  });

  it('updates batch job count when filters are applied', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      const statusFilter = screen.getByLabelText('Filter by Status');
      fireEvent.change(statusFilter, { target: { value: 'running' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Total Batch Jobs: 1')).toBeInTheDocument();
    });
  });

  it('shows estimated completion time for running jobs', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Estimated completion: Jan 1, 2024 10:30:00')).toBeInTheDocument();
    });
  });

  it('shows completion time for completed jobs', async () => {
    const mockGetBatchJobs = require('../../../src/services/processingService').getBatchJobs;
    mockGetBatchJobs.mockResolvedValue(mockBatchJobs);
    
    renderWithRouter(<BatchProcessingPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Completed: Jan 1, 2024 09:15:00')).toBeInTheDocument();
    });
  });
});
