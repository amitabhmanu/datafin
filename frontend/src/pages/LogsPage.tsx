import React, { useState, useEffect } from 'react';
import { FaFile, FaPlay, FaStop, FaEye, FaDownload, FaTrash, FaSearch, FaFilter } from 'react-icons/fa';
import { websocketService } from '../services/websocketService';
import { FileService } from '../services/fileService';

interface LogEntry {
  id: string;
  job_id: string;
  file_id: string;
  level: 'INFO' | 'WARNING' | 'ERROR' | 'SUCCESS';
  message: string;
  step?: string;
  chunk_index?: number;
  metadata?: any;
  timestamp: string;
}

interface File {
  id: string;
  filename: string;
  processing_status: string;
  upload_timestamp: string;
  folder_id: string;
  client_id: string;
}

const LogsPage: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [files, setFiles] = useState<File[]>([]);
  const [realTimeLogs, setRealTimeLogs] = useState<LogEntry[]>([]);
  const [archivedLogs, setArchivedLogs] = useState<LogEntry[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [logLevelFilter, setLogLevelFilter] = useState<string>('all');
  const [stepFilter, setStepFilter] = useState<string>('all');

  // Load files on component mount
  useEffect(() => {
    loadFiles();
  }, []);

  // Load archived logs when file is selected
  useEffect(() => {
    if (selectedFile) {
      loadArchivedLogs(selectedFile);
      checkProcessingStatus(selectedFile);
    }
  }, [selectedFile]);

  // WebSocket connection for real-time logs
  useEffect(() => {
    if (selectedFile && isProcessing && currentJobId) {
      setupWebSocketConnection(currentJobId);
    }
  }, [selectedFile, isProcessing, currentJobId]);

  const loadFiles = async () => {
    try {
      setLoading(true);
      // This would need to be implemented in the backend
      const response = await fetch('/api/files');
      if (response.ok) {
        const data = await response.json();
        setFiles(data.files || []);
      }
    } catch (error) {
      console.error('Failed to load files:', error);
      setError('Failed to load files');
    } finally {
      setLoading(false);
    }
  };

  const loadArchivedLogs = async (fileId: string) => {
    try {
      const response = await fetch(`/api/files/${fileId}/logs`);
      if (response.ok) {
        const data = await response.json();
        setArchivedLogs(data.logs || []);
      }
    } catch (error) {
      console.error('Failed to load archived logs:', error);
      setError('Failed to load archived logs');
    }
  };

  const checkProcessingStatus = async (fileId: string) => {
    try {
      const response = await fetch(`/api/files/${fileId}`);
      if (response.ok) {
        const file = await response.json();
        const isCurrentlyProcessing = file.processing_status === 'processing';
        setIsProcessing(isCurrentlyProcessing);
        
        if (isCurrentlyProcessing) {
          // Get the current job ID for this file
          const jobResponse = await fetch(`/api/files/${fileId}/current-job`);
          if (jobResponse.ok) {
            const jobData = await jobResponse.json();
            setCurrentJobId(jobData.job_id);
          }
        }
      }
    } catch (error) {
      console.error('Failed to check processing status:', error);
    }
  };

  const setupWebSocketConnection = (jobId: string) => {
    // Connect to WebSocket
    websocketService.connect(jobId);

    // Set up message handlers
    websocketService.onMessage('log', (message) => {
      if (message.data) {
        const logEntry: LogEntry = {
          id: message.data.log_id || Date.now().toString(),
          job_id: message.data.job_id || jobId,
          file_id: message.data.file_id || selectedFile!,
          level: message.data.level || 'INFO',
          message: message.data.message || '',
          step: message.data.step,
          chunk_index: message.data.chunk_index,
          metadata: message.data.metadata,
          timestamp: message.data.timestamp || new Date().toISOString()
        };
        
        setRealTimeLogs(prev => [logEntry, ...prev]);
      }
    });

    websocketService.onMessage('completion', () => {
      setIsProcessing(false);
      setCurrentJobId(null);
      if (selectedFile) {
        loadArchivedLogs(selectedFile);
      }
    });

    websocketService.onMessage('error', (message) => {
      if (message.data) {
        const errorLog: LogEntry = {
          id: Date.now().toString(),
          job_id: jobId,
          file_id: selectedFile!,
          level: 'ERROR',
          message: message.data.error || 'Unknown error occurred',
          timestamp: new Date().toISOString()
        };
        setRealTimeLogs(prev => [errorLog, ...prev]);
      }
    });
  };

  const getFilteredLogs = (logs: LogEntry[]) => {
    return logs.filter(log => {
      const matchesSearch = log.message.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           (log.step && log.step.toLowerCase().includes(searchTerm.toLowerCase()));
      const matchesLevel = logLevelFilter === 'all' || log.level === logLevelFilter;
      const matchesStep = stepFilter === 'all' || log.step === stepFilter;
      
      return matchesSearch && matchesLevel && matchesStep;
    });
  };

  const getLogLevelColor = (level: string) => {
    switch (level) {
      case 'SUCCESS': return 'text-green-600 bg-green-50';
      case 'ERROR': return 'text-red-600 bg-red-50';
      case 'WARNING': return 'text-yellow-600 bg-yellow-50';
      case 'INFO': return 'text-blue-600 bg-blue-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const getLogLevelIcon = (level: string) => {
    switch (level) {
      case 'SUCCESS': return '✅';
      case 'ERROR': return '❌';
      case 'WARNING': return '⚠️';
      case 'INFO': return 'ℹ️';
      default: return '📝';
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleString();
  };

  const clearRealTimeLogs = () => {
    setRealTimeLogs([]);
  };

  const exportLogs = () => {
    if (!selectedFile) return;
    
    const allLogs = [...realTimeLogs, ...archivedLogs];
    const logText = allLogs.map(log => 
      `[${log.timestamp}] ${log.level}: ${log.message}${log.step ? ` (${log.step})` : ''}`
    ).join('\n');
    
    const blob = new Blob([logText], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `logs_${selectedFile}_${new Date().toISOString().split('T')[0]}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const filteredRealTimeLogs = getFilteredLogs(realTimeLogs);
  const filteredArchivedLogs = getFilteredLogs(archivedLogs);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Processing Logs</h1>
          <p className="text-sm text-gray-600">
            Monitor real-time processing and view archived logs
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <button
            onClick={loadFiles}
            className="p-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors"
            title="Refresh files"
          >
            🔄
          </button>
          {selectedFile && (
            <button
              onClick={exportLogs}
              className="p-2 text-green-600 hover:text-green-800 hover:bg-green-50 rounded-lg transition-colors"
              title="Export logs"
            >
              {FaDownload({ size: 16 })}
            </button>
          )}
        </div>
      </div>

      {/* File Selection */}
      <div className="bg-white border border-gray-200 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">Select File</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {files.map((file) => (
            <div
              key={file.id}
              onClick={() => setSelectedFile(file.id)}
              className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                selectedFile === file.id
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
              }`}
            >
              <div className="flex items-center space-x-2">
                {FaFile({ className: "text-gray-400", size: 16 })}
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-gray-900 truncate">
                    {file.filename}
                  </p>
                  <p className="text-xs text-gray-500">
                    {file.processing_status} • {new Date(file.upload_timestamp).toLocaleDateString()}
                  </p>
                </div>
                {file.processing_status === 'processing' && (
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                )}
              </div>
            </div>
          ))}
        </div>
        {files.length === 0 && (
          <div className="text-center py-8 text-gray-500">
            No files found. Upload some files to see their logs.
          </div>
        )}
      </div>

      {selectedFile && (
        <>
          {/* Real-time Processing Logs */}
          {isProcessing && (
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-lg font-semibold text-blue-900 flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                  🔴 Live Processing Logs
                </h3>
                <button
                  onClick={clearRealTimeLogs}
                  className="text-sm text-blue-600 hover:text-blue-800"
                >
                  Clear
                </button>
              </div>
              <LogStream logs={filteredRealTimeLogs} />
            </div>
          )}

          {/* Archived Logs */}
          <div className="bg-white border border-gray-200 rounded-lg">
            <div className="p-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900 mb-3">📚 Processing History</h3>
              
              {/* Filters */}
              <div className="flex flex-wrap gap-3 mb-4">
                <div className="flex-1 min-w-0">
                  <div className="relative">
                    {FaSearch({ className: "absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400", size: 14 })}
                    <input
                      type="text"
                      placeholder="Search logs..."
                      value={searchTerm}
                      onChange={(e) => setSearchTerm(e.target.value)}
                      className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                    />
                  </div>
                </div>
                
                <select
                  value={logLevelFilter}
                  onChange={(e) => setLogLevelFilter(e.target.value)}
                  className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="all">All Levels</option>
                  <option value="INFO">Info</option>
                  <option value="SUCCESS">Success</option>
                  <option value="WARNING">Warning</option>
                  <option value="ERROR">Error</option>
                </select>
                
                <select
                  value={stepFilter}
                  onChange={(e) => setStepFilter(e.target.value)}
                  className="px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="all">All Steps</option>
                  <option value="document_analysis">Document Analysis</option>
                  <option value="strategy_determination">Strategy Determination</option>
                  <option value="data_extraction">Data Extraction</option>
                  <option value="chunk_processing">Chunk Processing</option>
                  <option value="validation_refinement">Validation & Refinement</option>
                  <option value="response_formatting">Response Formatting</option>
                </select>
              </div>
              
              <div className="text-sm text-gray-600">
                Showing {filteredArchivedLogs.length} of {archivedLogs.length} archived logs
              </div>
            </div>
            
            <LogArchive logs={filteredArchivedLogs} />
          </div>
        </>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">{error}</p>
        </div>
      )}
    </div>
  );
};

// Log Stream Component for Real-time Logs
const LogStream: React.FC<{ logs: LogEntry[] }> = ({ logs }) => {
  return (
    <div className="space-y-2 max-h-96 overflow-y-auto">
      {logs.length === 0 ? (
        <div className="text-center py-4 text-blue-600">
          Waiting for processing logs...
        </div>
      ) : (
        logs.map((log) => (
          <LogEntryComponent key={log.id} log={log} isRealTime={true} />
        ))
      )}
    </div>
  );
};

// Log Archive Component for Archived Logs
const LogArchive: React.FC<{ logs: LogEntry[] }> = ({ logs }) => {
  return (
    <div className="divide-y divide-gray-200">
      {logs.length === 0 ? (
        <div className="text-center py-8 text-gray-500">
          No archived logs found for this file.
        </div>
      ) : (
        logs.map((log) => (
          <LogEntryComponent key={log.id} log={log} isRealTime={false} />
        ))
      )}
    </div>
  );
};

// Individual Log Entry Component
const LogEntryComponent: React.FC<{ log: LogEntry; isRealTime: boolean }> = ({ log, isRealTime }) => {
  return (
    <div className={`p-3 ${isRealTime ? 'bg-white rounded border' : ''}`}>
      <div className="flex items-start space-x-3">
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${getLogLevelColor(log.level)}`}>
          {getLogLevelIcon(log.level)}
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center space-x-2 mb-1">
            <span className="text-sm font-medium text-gray-900">{log.message}</span>
            {log.step && (
              <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800">
                {log.step.replace('_', ' ')}
              </span>
            )}
            {log.chunk_index !== undefined && (
              <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                Chunk {log.chunk_index + 1}
              </span>
            )}
          </div>
          
          <div className="flex items-center space-x-4 text-xs text-gray-500">
            <span>{formatTimestamp(log.timestamp)}</span>
            <span className="uppercase">{log.level}</span>
            {isRealTime && (
              <span className="text-green-600 font-medium">LIVE</span>
            )}
          </div>
          
          {log.metadata && (
            <div className="mt-2 p-2 bg-gray-50 rounded text-xs">
              <pre className="text-gray-700 overflow-x-auto">
                {JSON.stringify(log.metadata, null, 2)}
              </pre>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

// Helper functions
const getLogLevelColor = (level: string) => {
  switch (level) {
    case 'SUCCESS': return 'text-green-600 bg-green-50';
    case 'ERROR': return 'text-red-600 bg-red-50';
    case 'WARNING': return 'text-yellow-600 bg-yellow-50';
    case 'INFO': return 'text-blue-600 bg-blue-50';
    default: return 'text-gray-600 bg-gray-50';
  }
};

const getLogLevelIcon = (level: string) => {
  switch (level) {
    case 'SUCCESS': return '✅';
    case 'ERROR': return '❌';
    case 'WARNING': return '⚠️';
    case 'INFO': return 'ℹ️';
    default: return '📝';
  }
};

const formatTimestamp = (timestamp: string) => {
  return new Date(timestamp).toLocaleString();
};

export default LogsPage;
