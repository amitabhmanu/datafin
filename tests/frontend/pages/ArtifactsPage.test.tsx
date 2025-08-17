import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import ArtifactsPage from '../../../src/pages/ArtifactsPage';

// Mock the services
jest.mock('../../../src/services/fileService', () => ({
  getArtifacts: jest.fn(),
  downloadArtifact: jest.fn(),
  deleteArtifact: jest.fn(),
}));

const mockArtifacts = [
  {
    id: 'artifact-1',
    name: 'consolidated_data.json',
    type: 'json',
    size: 51200,
    created_at: '2024-01-01T10:00:00',
    job_id: 'job-1',
    file_path: '/storage/consolidated/artifact-1.json'
  },
  {
    id: 'artifact-2',
    name: 'extracted_data.json',
    type: 'json',
    size: 25600,
    created_at: '2024-01-01T10:01:00',
    job_id: 'job-1',
    file_path: '/storage/extracted/artifact-2.json'
  }
];

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('ArtifactsPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders artifacts page with title', () => {
    renderWithRouter(<ArtifactsPage />);
    expect(screen.getByText('Processing Artifacts')).toBeInTheDocument();
  });

  it('displays artifacts list when available', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      expect(screen.getByText('consolidated_data.json')).toBeInTheDocument();
      expect(screen.getByText('extracted_data.json')).toBeInTheDocument();
    });
  });

  it('shows artifact details correctly', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      expect(screen.getByText('50.0 KB')).toBeInTheDocument();
      expect(screen.getByText('25.0 KB')).toBeInTheDocument();
      expect(screen.getByText('job-1')).toBeInTheDocument();
    });
  });

  it('displays artifact creation date', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Jan 1, 2024 10:00:00')).toBeInTheDocument();
      expect(screen.getByText('Jan 1, 2024 10:01:00')).toBeInTheDocument();
    });
  });

  it('shows artifact actions for each artifact', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const downloadButtons = screen.getAllByText('Download');
      const deleteButtons = screen.getAllByText('Delete');
      
      expect(downloadButtons).toHaveLength(2);
      expect(deleteButtons).toHaveLength(2);
    });
  });

  it('downloads artifact when download button is clicked', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    const mockDownloadArtifact = require('../../../src/services/fileService').downloadArtifact;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    mockDownloadArtifact.mockResolvedValue({ success: true });
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const downloadButtons = screen.getAllByText('Download');
      fireEvent.click(downloadButtons[0]);
    });
    
    await waitFor(() => {
      expect(mockDownloadArtifact).toHaveBeenCalledWith('artifact-1');
    });
  });

  it('deletes artifact when delete button is clicked', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    const mockDeleteArtifact = require('../../../src/services/fileService').deleteArtifact;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    mockDeleteArtifact.mockResolvedValue({ success: true });
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const deleteButtons = screen.getAllByText('Delete');
      fireEvent.click(deleteButtons[0]);
    });
    
    await waitFor(() => {
      expect(mockDeleteArtifact).toHaveBeenCalledWith('artifact-1');
    });
  });

  it('shows confirmation dialog before deleting artifact', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const deleteButtons = screen.getAllByText('Delete');
      fireEvent.click(deleteButtons[0]);
    });
    
    expect(screen.getByText('Are you sure you want to delete this artifact?')).toBeInTheDocument();
    expect(screen.getByText('Cancel')).toBeInTheDocument();
    expect(screen.getByText('Delete')).toBeInTheDocument();
  });

  it('filters artifacts by type', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const typeFilter = screen.getByLabelText('Filter by Type');
      fireEvent.change(typeFilter, { target: { value: 'json' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('consolidated_data.json')).toBeInTheDocument();
      expect(screen.getByText('extracted_data.json')).toBeInTheDocument();
    });
  });

  it('filters artifacts by job ID', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const jobFilter = screen.getByLabelText('Filter by Job ID');
      fireEvent.change(jobFilter, { target: { value: 'job-1' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('consolidated_data.json')).toBeInTheDocument();
      expect(screen.getByText('extracted_data.json')).toBeInTheDocument();
    });
  });

  it('searches artifacts by name', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const searchInput = screen.getByPlaceholderText('Search artifacts...');
      fireEvent.change(searchInput, { target: { value: 'consolidated' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('consolidated_data.json')).toBeInTheDocument();
      expect(screen.queryByText('extracted_data.json')).not.toBeInTheDocument();
    });
  });

  it('shows empty state when no artifacts are available', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue([]);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      expect(screen.getByText('No artifacts found')).toBeInTheDocument();
      expect(screen.getByText('Processing artifacts will appear here')).toBeInTheDocument();
    });
  });

  it('handles artifact loading errors gracefully', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockRejectedValue(new Error('Failed to fetch artifacts'));
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Error loading artifacts')).toBeInTheDocument();
      expect(screen.getByText('Please try again later')).toBeInTheDocument();
    });
  });

  it('refreshes artifact list when refresh button is clicked', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const refreshButton = screen.getByText('Refresh');
      fireEvent.click(refreshButton);
    });
    
    expect(mockGetArtifacts).toHaveBeenCalledTimes(2);
  });

  it('displays artifact count information', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      expect(screen.getByText('Total Artifacts: 2')).toBeInTheDocument();
    });
  });

  it('updates artifact count when filters are applied', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const searchInput = screen.getByPlaceholderText('Search artifacts...');
      fireEvent.change(searchInput, { target: { value: 'consolidated' } });
    });
    
    await waitFor(() => {
      expect(screen.getByText('Total Artifacts: 1')).toBeInTheDocument();
    });
  });

  it('shows artifact type badges', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const typeBadges = screen.getAllByText('JSON');
      expect(typeBadges).toHaveLength(2);
    });
  });

  it('displays file size in appropriate units', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      expect(screen.getByText('50.0 KB')).toBeInTheDocument();
      expect(screen.getByText('25.0 KB')).toBeInTheDocument();
    });
  });

  it('shows job ID links for navigation', async () => {
    const mockGetArtifacts = require('../../../src/services/fileService').getArtifacts;
    mockGetArtifacts.mockResolvedValue(mockArtifacts);
    
    renderWithRouter(<ArtifactsPage />);
    
    await waitFor(() => {
      const jobLinks = screen.getAllByText('job-1');
      expect(jobLinks).toHaveLength(2);
    });
  });
});
