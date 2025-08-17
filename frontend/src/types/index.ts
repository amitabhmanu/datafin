/**
 * Frontend Type Definitions
 * 
 * This file contains all TypeScript interfaces and types used throughout the frontend application.
 */

// Chunk processing result interface
export interface ChunkResult {
  number: number;
  type: string;
  priority: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  extracted_data?: any;
  error?: string;
  processing_time?: number;
}

// Processing job interface
export interface ProcessingJob {
  id: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  progress: number;
  current_step: string;
  chunks_processed: number;
  total_chunks: number;
  chunk_results: ChunkResult[];
  current_chunk?: ChunkResult;
  result?: any;
}

// Log entry interface
export interface LogEntry {
  level: LogLevel;
  message: string;
  data?: any;
  timestamp: number;
}

// WebSocket message interface
export interface WebSocketMessage {
  type: string;
  job_id: string;
  data?: any;
  timestamp?: number;
}

// File upload state interface
export interface FileUploadState {
  file: File | null;
  password: string;
  isProcessing: boolean;
  error: string | null;
}

// Notification interface
export interface NotificationData {
  type: string;
  count: number;
}

// Status types
export type JobStatus = 'pending' | 'processing' | 'completed' | 'failed';
export type ChunkStatus = 'pending' | 'processing' | 'completed' | 'failed';
export type LogLevel = 'INFO' | 'SUCCESS' | 'ERROR' | 'WARNING' | 'ALL';

// API response interfaces
export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface UploadResponse {
  success: boolean;
  job_id: string;
  message: string;
  file_path: string;
}

// Component props interfaces
export interface FileUploadProps {
  onFileSelect: (file: File) => void;
  onPasswordChange: (password: string) => void;
  onDragOver: (event: React.DragEvent) => void;
  onDrop: (event: React.DragEvent) => void;
  file: File | null;
  password: string;
  error: string | null;
  isProcessing: boolean;
}

export interface ProcessingStatusProps {
  currentJob: ProcessingJob | null;
  isProcessing: boolean;
}

export interface ResultsDisplayProps {
  currentJob: ProcessingJob | null;
}

export interface LogsDisplayProps {
  logs: LogEntry[];
  autoScrollLogs: boolean;
  onAutoScrollToggle: (enabled: boolean) => void;
}

export interface JobProgressProps {
  currentJob: ProcessingJob | null;
}

export interface ChunkProgressProps {
  chunkResults: ChunkResult[];
}

export interface StatusIndicatorsProps {
  status: JobStatus;
  size?: 'sm' | 'md' | 'lg';
}
