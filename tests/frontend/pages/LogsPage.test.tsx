import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import LogsPage from '../../../src/pages/LogsPage';

// Mock the services
jest.mock('../../../src/services/websocketService', () => ({
  connect: jest.fn(),
  disconnect: jest.fn(),
  sendMessage: jest.fn(),
}));

jest.mock('../../../src/hooks/useLogs', () => ({
  __esModule: true,
  default: () => ({
    logs: [
      {
        id: 'log-1',
        timestamp: '2024-01-01T10:00:00',
        level: 'INFO',
        message: 'File uploaded successfully',
        source: 'file-service',
        details: { file_id: 'file-1', file_name: 'test.pdf' }
      },
      {
        id: 'log-2',
        timestamp: '2024-01-01T10:01:00',
        level: 'ERROR',
        message: 'Processing failed',
        source: 'processing-service',
        details: { file_id: 'file-1', error: 'Invalid format' }
      }
    ],
    isLoading: false,
    error: null,
    clearLogs: jest.fn(),
    exportLogs: jest.fn()
  })
}));

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('LogsPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders logs page with title', () => {
    renderWithRouter(<LogsPage />);
    expect(screen.getByText('System Logs')).toBeInTheDocument();
  });

  it('displays log entries correctly', () => {
    renderWithRouter(<LogsPage />);
    
    expect(screen.getByText('File uploaded successfully')).toBeInTheDocument();
    expect(screen.getByText('Processing failed')).toBeInTheDocument();
  });

  it('shows log timestamps', () => {
    renderWithRouter(<LogsPage />);
    
    expect(screen.getByText('Jan 1, 2024 10:00:00')).toBeInTheDocument();
    expect(screen.getByText('Jan 1, 2024 10:01:00')).toBeInTheDocument();
  });

  it('displays log levels with appropriate styling', () => {
    renderWithRouter(<LogsPage />);
    
    const infoLog = screen.getByText('INFO');
    const errorLog = screen.getByText('ERROR');
    
    expect(infoLog).toBeInTheDocument();
    expect(errorLog).toBeInTheDocument();
  });

  it('shows log sources', () => {
    renderWithRouter(<LogsPage />);
    
    expect(screen.getByText('file-service')).toBeInTheDocument();
    expect(screen.getByText('processing-service')).toBeInTheDocument();
  });

  it('displays log details when expanded', async () => {
    renderWithRouter(<LogsPage />);
    
    const expandButtons = screen.getAllByText('▶');
    fireEvent.click(expandButtons[0]);
    
    await waitFor(() => {
      expect(screen.getByText('file_id: file-1')).toBeInTheDocument();
      expect(screen.getByText('file_name: test.pdf')).toBeInTheDocument();
    });
  });

  it('collapses log details when collapse button is clicked', async () => {
    renderWithRouter(<LogsPage />);
    
    const expandButtons = screen.getAllByText('▶');
    fireEvent.click(expandButtons[0]);
    
    await waitFor(() => {
      expect(screen.getByText('file_id: file-1')).toBeInTheDocument();
    });
    
    const collapseButtons = screen.getAllByText('▼');
    fireEvent.click(collapseButtons[0]);
    
    await waitFor(() => {
      expect(screen.queryByText('file_id: file-1')).not.toBeInTheDocument();
    });
  });

  it('filters logs by level', () => {
    renderWithRouter(<LogsPage />);
    
    const levelFilter = screen.getByLabelText('Filter by Level');
    fireEvent.change(levelFilter, { target: { value: 'ERROR' } });
    
    expect(screen.getByText('Processing failed')).toBeInTheDocument();
    expect(screen.queryByText('File uploaded successfully')).not.toBeInTheDocument();
  });

  it('filters logs by source', () => {
    renderWithRouter(<LogsPage />);
    
    const sourceFilter = screen.getByLabelText('Filter by Source');
    fireEvent.change(sourceFilter, { target: { value: 'file-service' } });
    
    expect(screen.getByText('File uploaded successfully')).toBeInTheDocument();
    expect(screen.queryByText('Processing failed')).not.toBeInTheDocument();
  });

  it('searches logs by message content', () => {
    renderWithRouter(<LogsPage />);
    
    const searchInput = screen.getByPlaceholderText('Search logs...');
    fireEvent.change(searchInput, { target: { value: 'uploaded' } });
    
    expect(screen.getByText('File uploaded successfully')).toBeInTheDocument();
    expect(screen.queryByText('Processing failed')).not.toBeInTheDocument();
  });

  it('filters logs by date range', () => {
    renderWithRouter(<LogsPage />);
    
    const startDateInput = screen.getByLabelText('Start Date');
    const endDateInput = screen.getByLabelText('End Date');
    
    fireEvent.change(startDateInput, { target: { value: '2024-01-01' } });
    fireEvent.change(endDateInput, { target: { value: '2024-01-01' } });
    
    // Both logs should be visible as they're from the same date
    expect(screen.getByText('File uploaded successfully')).toBeInTheDocument();
    expect(screen.getByText('Processing failed')).toBeInTheDocument();
  });

  it('shows clear logs button', () => {
    renderWithRouter(<LogsPage />);
    expect(screen.getByText('Clear Logs')).toBeInTheDocument();
  });

  it('shows export logs button', () => {
    renderWithRouter(<LogsPage />);
    expect(screen.getByText('Export Logs')).toBeInTheDocument();
  });

  it('clears logs when clear button is clicked', async () => {
    const mockUseLogs = require('../../../src/hooks/useLogs').default;
    const mockClearLogs = jest.fn();
    
    // Override the mock to include clearLogs function
    jest.doMock('../../../src/hooks/useLogs', () => ({
      __esModule: true,
      default: () => ({
        logs: [],
        isLoading: false,
        error: null,
        clearLogs: mockClearLogs,
        exportLogs: jest.fn()
      })
    }));
    
    renderWithRouter(<LogsPage />);
    
    const clearButton = screen.getByText('Clear Logs');
    fireEvent.click(clearButton);
    
    expect(mockClearLogs).toHaveBeenCalled();
  });

  it('exports logs when export button is clicked', async () => {
    const mockUseLogs = require('../../../src/hooks/useLogs').default;
    const mockExportLogs = jest.fn();
    
    // Override the mock to include exportLogs function
    jest.doMock('../../../src/hooks/useLogs', () => ({
      __esModule: true,
      default: () => ({
        logs: [],
        isLoading: false,
        error: null,
        clearLogs: jest.fn(),
        exportLogs: mockExportLogs
      })
    }));
    
    renderWithRouter(<LogsPage />);
    
    const exportButton = screen.getByText('Export Logs');
    fireEvent.click(exportButton);
    
    expect(mockExportLogs).toHaveBeenCalled();
  });

  it('shows loading state when logs are being fetched', () => {
    jest.doMock('../../../src/hooks/useLogs', () => ({
      __esModule: true,
      default: () => ({
        logs: [],
        isLoading: true,
        error: null,
        clearLogs: jest.fn(),
        exportLogs: jest.fn()
      })
    }));
    
    renderWithRouter(<LogsPage />);
    
    expect(screen.getByText('Loading logs...')).toBeInTheDocument();
  });

  it('shows error state when logs fail to load', () => {
    jest.doMock('../../../src/hooks/useLogs', () => ({
      __esModule: true,
      default: () => ({
        logs: [],
        isLoading: false,
        error: 'Failed to load logs',
        clearLogs: jest.fn(),
        exportLogs: jest.fn()
      })
    }));
    
    renderWithRouter(<LogsPage />);
    
    expect(screen.getByText('Error loading logs')).toBeInTheDocument();
    expect(screen.getByText('Failed to load logs')).toBeInTheDocument();
  });

  it('shows empty state when no logs are available', () => {
    jest.doMock('../../../src/hooks/useLogs', () => ({
      __esModule: true,
      default: () => ({
        logs: [],
        isLoading: false,
        error: null,
        clearLogs: jest.fn(),
        exportLogs: jest.fn()
      })
    }));
    
    renderWithRouter(<LogsPage />);
    
    expect(screen.getByText('No logs found')).toBeInTheDocument();
    expect(screen.getByText('Logs will appear here as they are generated')).toBeInTheDocument();
  });

  it('displays log count information', () => {
    renderWithRouter(<LogsPage />);
    
    expect(screen.getByText('Total Logs: 2')).toBeInTheDocument();
  });

  it('updates log count when filters are applied', () => {
    renderWithRouter(<LogsPage />);
    
    const levelFilter = screen.getByLabelText('Filter by Level');
    fireEvent.change(levelFilter, { target: { value: 'ERROR' } });
    
    expect(screen.getByText('Total Logs: 1')).toBeInTheDocument();
  });

  it('resets filters when reset button is clicked', () => {
    renderWithRouter(<LogsPage />);
    
    const levelFilter = screen.getByLabelText('Filter by Level');
    fireEvent.change(levelFilter, { target: { value: 'ERROR' } });
    
    expect(screen.getByText('Total Logs: 1')).toBeInTheDocument();
    
    const resetButton = screen.getByText('Reset Filters');
    fireEvent.click(resetButton);
    
    expect(screen.getByText('Total Logs: 2')).toBeInTheDocument();
  });
});
