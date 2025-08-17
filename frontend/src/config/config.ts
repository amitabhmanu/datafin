/**
 * Frontend configuration for DataFin
 * 
 * This file centralizes all configuration values that were previously hardcoded
 * throughout the frontend codebase. Environment variables can override these defaults.
 */

interface Config {
  // API Configuration
  api: {
    baseUrl: string;
    wsUrl: string;
    timeout: number;
  };
  
  // Server Configuration
  server: {
    backendPort: number;
    frontendPort: number;
  };
  
  // File Configuration
  file: {
    maxSize: number;
    allowedTypes: string[];
    uploadTimeout: number;
  };
  
  // UI Configuration
  ui: {
    defaultTimeout: number;
    retryAttempts: number;
    refreshInterval: number;
  };
  
  // Feature Flags
  features: {
    enableWebSocket: boolean;
    enableRealTimeUpdates: boolean;
    enableBatchProcessing: boolean;
  };
}

// Get configuration from environment variables or use defaults
const getConfig = (): Config => {
  const backendPort = parseInt(process.env.REACT_APP_BACKEND_PORT || '5001', 10);
  const frontendPort = parseInt(process.env.REACT_APP_FRONTEND_PORT || '3000', 10);
  
  return {
    api: {
      baseUrl: process.env.REACT_APP_API_BASE_URL || `http://localhost:${backendPort}`,
      wsUrl: process.env.REACT_APP_WS_BASE_URL || `ws://localhost:${backendPort}`,
      timeout: parseInt(process.env.REACT_APP_API_TIMEOUT || '30000', 10),
    },
    
    server: {
      backendPort,
      frontendPort,
    },
    
    file: {
      maxSize: parseInt(process.env.REACT_APP_MAX_FILE_SIZE || '52428800', 10), // 50MB default
      allowedTypes: (process.env.REACT_APP_ALLOWED_FILE_TYPES || '.pdf').split(','),
      uploadTimeout: parseInt(process.env.REACT_APP_UPLOAD_TIMEOUT || '300000', 10), // 5 minutes
    },
    
    ui: {
      defaultTimeout: parseInt(process.env.REACT_APP_DEFAULT_TIMEOUT || '30000', 10),
      retryAttempts: parseInt(process.env.REACT_APP_RETRY_ATTEMPTS || '3', 10),
      refreshInterval: parseInt(process.env.REACT_APP_REFRESH_INTERVAL || '5000', 10),
    },
    
    features: {
      enableWebSocket: process.env.REACT_APP_ENABLE_WEBSOCKET !== 'false',
      enableRealTimeUpdates: process.env.REACT_APP_ENABLE_REALTIME !== 'false',
      enableBatchProcessing: process.env.REACT_APP_ENABLE_BATCH !== 'false',
    },
  };
};

// Export the configuration
export const config = getConfig();

// Export commonly used values for convenience
export const {
  api: { baseUrl: API_BASE_URL, wsUrl: WS_BASE_URL, timeout: API_TIMEOUT },
  server: { backendPort: BACKEND_PORT, frontendPort: FRONTEND_PORT },
  file: { maxSize: MAX_FILE_SIZE, allowedTypes: ALLOWED_FILE_TYPES, uploadTimeout: UPLOAD_TIMEOUT },
  ui: { defaultTimeout: DEFAULT_TIMEOUT, retryAttempts: RETRY_ATTEMPTS, refreshInterval: REFRESH_INTERVAL },
  features: { enableWebSocket: ENABLE_WEBSOCKET, enableRealTimeUpdates: ENABLE_REALTIME, enableBatchProcessing: ENABLE_BATCH },
} = config;

// Export the full config object
export default config;
