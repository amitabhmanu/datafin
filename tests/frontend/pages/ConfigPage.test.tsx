import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import ConfigPage from '../../../src/pages/ConfigPage';

// Mock the services
jest.mock('../../../src/services/configService', () => ({
  getConfig: jest.fn(),
  updateConfig: jest.fn(),
  resetConfig: jest.fn(),
}));

jest.mock('../../../src/services/websocketService', () => ({
  connect: jest.fn(),
  disconnect: jest.fn(),
  sendMessage: jest.fn(),
}));

const mockConfig = {
  api_base_url: 'http://localhost:5001',
  max_file_size: 10485760,
  allowed_file_types: ['.pdf', '.docx'],
  processing_timeout: 300,
  enable_logging: true,
  log_level: 'INFO'
};

const renderWithRouter = (component: React.ReactElement) => {
  return render(
    <BrowserRouter>
      {component}
    </BrowserRouter>
  );
};

describe('ConfigPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('renders config page with title', () => {
    renderWithRouter(<ConfigPage />);
    expect(screen.getByText('Configuration Management')).toBeInTheDocument();
  });

  it('displays configuration form fields', () => {
    renderWithRouter(<ConfigPage />);
    
    expect(screen.getByLabelText('API Base URL')).toBeInTheDocument();
    expect(screen.getByLabelText('Max File Size (bytes)')).toBeInTheDocument();
    expect(screen.getByLabelText('Allowed File Types')).toBeInTheDocument();
    expect(screen.getByLabelText('Processing Timeout (seconds)')).toBeInTheDocument();
    expect(screen.getByLabelText('Enable Logging')).toBeInTheDocument();
    expect(screen.getByLabelText('Log Level')).toBeInTheDocument();
  });

  it('shows save and reset buttons', () => {
    renderWithRouter(<ConfigPage />);
    
    expect(screen.getByText('Save Configuration')).toBeInTheDocument();
    expect(screen.getByText('Reset to Defaults')).toBeInTheDocument();
  });

  it('handles form input changes', () => {
    renderWithRouter(<ConfigPage />);
    
    const apiUrlInput = screen.getByLabelText('API Base URL');
    fireEvent.change(apiUrlInput, { target: { value: 'https://new-api.com' } });
    
    expect(apiUrlInput).toHaveValue('https://new-api.com');
  });

  it('validates required fields', async () => {
    renderWithRouter(<ConfigPage />);
    
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    await waitFor(() => {
      expect(screen.getByText('Please fill in all required fields')).toBeInTheDocument();
    });
  });

  it('shows success message on save', async () => {
    const mockUpdateConfig = require('../../../src/services/configService').updateConfig;
    mockUpdateConfig.mockResolvedValue({ success: true });
    
    renderWithRouter(<ConfigPage />);
    
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    await waitFor(() => {
      expect(screen.getByText('Configuration saved successfully')).toBeInTheDocument();
    });
  });

  it('shows error message on save failure', async () => {
    const mockUpdateConfig = require('../../../src/services/configService').updateConfig;
    mockUpdateConfig.mockRejectedValue(new Error('Save failed'));
    
    renderWithRouter(<ConfigPage />);
    
    const saveButton = screen.getByText('Save Configuration');
    fireEvent.click(saveButton);
    
    await waitFor(() => {
      expect(screen.getByText('Failed to save configuration')).toBeInTheDocument();
    });
  });

  it('resets form to default values', async () => {
    const mockResetConfig = require('../../../src/services/configService').resetConfig;
    mockResetConfig.mockResolvedValue({ success: true });
    
    renderWithRouter(<ConfigPage />);
    
    const resetButton = screen.getByText('Reset to Defaults');
    fireEvent.click(resetButton);
    
    await waitFor(() => {
      expect(mockResetConfig).toHaveBeenCalled();
    });
  });

  it('displays current configuration values', () => {
    renderWithRouter(<ConfigPage />);
    
    // Check if form fields have default values
    const apiUrlInput = screen.getByLabelText('API Base URL');
    expect(apiUrlInput).toHaveValue('http://localhost:5001');
  });

  it('handles file type input correctly', () => {
    renderWithRouter(<ConfigPage />);
    
    const fileTypesInput = screen.getByLabelText('Allowed File Types');
    fireEvent.change(fileTypesInput, { target: { value: '.pdf,.docx,.txt' } });
    
    expect(fileTypesInput).toHaveValue('.pdf,.docx,.txt');
  });

  it('handles numeric input validation', () => {
    renderWithRouter(<ConfigPage />);
    
    const maxFileSizeInput = screen.getByLabelText('Max File Size (bytes)');
    fireEvent.change(maxFileSizeInput, { target: { value: 'abc' } });
    
    // Should only accept numeric values
    expect(maxFileSizeInput).toHaveValue('');
  });

  it('toggles logging checkbox', () => {
    renderWithRouter(<ConfigPage />);
    
    const loggingCheckbox = screen.getByLabelText('Enable Logging');
    expect(loggingCheckbox).toBeChecked();
    
    fireEvent.click(loggingCheckbox);
    expect(loggingCheckbox).not.toBeChecked();
  });

  it('changes log level selection', () => {
    renderWithRouter(<ConfigPage />);
    
    const logLevelSelect = screen.getByLabelText('Log Level');
    fireEvent.change(logLevelSelect, { target: { value: 'DEBUG' } });
    
    expect(logLevelSelect).toHaveValue('DEBUG');
  });
});
