import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import FoldersPage from '../../pages/FoldersPage';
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

describe('FoldersPage', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    
    // Mock fetch to return empty clients array initially
    (global.fetch as jest.Mock).mockResolvedValue({
      ok: true,
      json: async () => []
    });
  });

  it('renders folders page without crashing', () => {
    renderWithRouter(<FoldersPage />);
    // The page should render without errors
    expect(screen.getByTestId('browser-router')).toBeInTheDocument();
  });

  it('renders with AppProvider context', async () => {
    renderWithRouter(<FoldersPage />);
    
    // Wait for the component to finish loading
    await waitFor(() => {
      expect(screen.getByTestId('browser-router')).toBeInTheDocument();
    });
  });
});
