import React, { createContext, useContext, useReducer, useEffect, ReactNode } from 'react';

// Define the application state interface
interface AppState {
  selectedClient: any | null;
  selectedFolder: any | null;
  clients: any[];
  folders: any[];
  files: any[];
  isLoading: boolean;
  error: string | null;
}

// Define action types
type AppAction =
  | { type: 'SET_SELECTED_CLIENT'; payload: any }
  | { type: 'SET_SELECTED_FOLDER'; payload: any }
  | { type: 'SET_CLIENTS'; payload: any[] }
  | { type: 'SET_FOLDERS'; payload: any[] }
  | { type: 'SET_FILES'; payload: any[] }
  | { type: 'SET_LOADING'; payload: boolean }
  | { type: 'SET_ERROR'; payload: string | null }
  | { type: 'CLEAR_SELECTIONS' }
  | { type: 'LOAD_FROM_STORAGE' };

// Initial state
const initialState: AppState = {
  selectedClient: null,
  selectedFolder: null,
  clients: [],
  folders: [],
  files: [],
  isLoading: false,
  error: null,
};

// Reducer function
function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case 'SET_SELECTED_CLIENT':
      return {
        ...state,
        selectedClient: action.payload,
        // Clear folder selection when client changes
        selectedFolder: null,
      };
    case 'SET_SELECTED_FOLDER':
      return {
        ...state,
        selectedFolder: action.payload,
      };
    case 'SET_CLIENTS':
      return {
        ...state,
        clients: action.payload,
      };
    case 'SET_FOLDERS':
      return {
        ...state,
        folders: action.payload,
      };
    case 'SET_FILES':
      return {
        ...state,
        files: action.payload,
      };
    case 'SET_LOADING':
      return {
        ...state,
        isLoading: action.payload,
      };
    case 'SET_ERROR':
      return {
        ...state,
        error: action.payload,
      };
    case 'CLEAR_SELECTIONS':
      return {
        ...state,
        selectedClient: null,
        selectedFolder: null,
      };
    case 'LOAD_FROM_STORAGE':
      try {
        const stored = localStorage.getItem('datafin-app-state');
        if (stored) {
          const parsed = JSON.parse(stored);
          return {
            ...state,
            selectedClient: parsed.selectedClient || null,
            selectedFolder: parsed.selectedFolder || null,
          };
        }
      } catch (error) {
        console.error('Failed to load state from storage:', error);
      }
      return state;
    default:
      return state;
  }
}

// Create context
interface AppContextType {
  state: AppState;
  dispatch: React.Dispatch<AppAction>;
  setSelectedClient: (client: any) => void;
  setSelectedFolder: (folder: any) => void;
  setClients: (clients: any[]) => void;
  setFolders: (folders: any[]) => void;
  setFiles: (files: any[]) => void;
  clearSelections: () => void;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

// Provider component
interface AppProviderProps {
  children: ReactNode;
}

export const AppProvider: React.FC<AppProviderProps> = ({ children }) => {
  const [state, dispatch] = useReducer(appReducer, initialState);

  // Load state from localStorage on mount
  useEffect(() => {
    dispatch({ type: 'LOAD_FROM_STORAGE' });
  }, []);

  // Save state to localStorage whenever it changes
  useEffect(() => {
    const stateToSave = {
      selectedClient: state.selectedClient,
      selectedFolder: state.selectedFolder,
    };
    localStorage.setItem('datafin-app-state', JSON.stringify(stateToSave));
  }, [state.selectedClient, state.selectedFolder]);

  // Helper functions
  const setSelectedClient = (client: any) => {
    dispatch({ type: 'SET_SELECTED_CLIENT', payload: client });
  };

  const setSelectedFolder = (folder: any) => {
    dispatch({ type: 'SET_SELECTED_FOLDER', payload: folder });
  };

  const setClients = (clients: any[]) => {
    dispatch({ type: 'SET_CLIENTS', payload: clients });
  };

  const setFolders = (folders: any[]) => {
    dispatch({ type: 'SET_FOLDERS', payload: folders });
  };

  const setFiles = (files: any[]) => {
    dispatch({ type: 'SET_FILES', payload: files });
  };

  const clearSelections = () => {
    dispatch({ type: 'CLEAR_SELECTIONS' });
  };

  const value: AppContextType = {
    state,
    dispatch,
    setSelectedClient,
    setSelectedFolder,
    setClients,
    setFolders,
    setFiles,
    clearSelections,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
};

// Custom hook to use the context
export const useAppContext = (): AppContextType => {
  const context = useContext(AppContext);
  if (context === undefined) {
    throw new Error('useAppContext must be used within an AppProvider');
  }
  return context;
};
