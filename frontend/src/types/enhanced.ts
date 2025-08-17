/**
 * TypeScript type definitions for Enhanced DataFin system
 */

// Base models
export interface Client {
  id: string;
  name: string;
  gstin?: string;
  pan?: string;
  address?: string;
  contact_info: Record<string, string>;
  created_at: string;
  updated_at: string;
  source_document_id?: string;
  extracted_metadata: Record<string, any>;
}

export interface Folder {
  id: string;
  name: string;
  client_id: string;
  description?: string;
  created_at: string;
  updated_at: string;
  status: string;
  total_files: number;
  processed_files: number;
}

export interface File {
  id: string;
  filename: string;
  folder_id: string;
  client_id: string;
  file_path: string;
  file_size: number;
  file_type: string;
  is_password_protected: boolean;
  password?: string;
  upload_timestamp: string;
  processing_status: string;
  extracted_data?: Record<string, any>;
  chunks: Record<string, any>[];
  metadata: Record<string, any>;
}

export interface BatchJob {
  id: string;
  folder_id: string;
  client_id: string;
  status: string;
  total_files: number;
  processed_files: number;
  failed_files: number;
  created_at: string;
  started_at?: string;
  completed_at?: string;
  agent_workflow: Record<string, any>;
  logs: Record<string, any>[];
  errors: string[];
}

export interface AgentWorkflow {
  id: string;
  batch_id: string;
  workflow_id: string;
  nodes: Record<string, any>[];
  edges: Record<string, any>[];
  current_node?: string;
  node_statuses: Record<string, Record<string, any>>;
  execution_log: Record<string, any>[];
}

// Request models
export interface ClientCreateRequest {
  name: string;
  gstin?: string;
  pan?: string;
  address?: string;
  contact_info?: Record<string, string>;
}

export interface FolderCreateRequest {
  name: string;
  client_id: string;
  description?: string;
}

export interface BatchCreateRequest {
  folder_id: string;
  client_id: string;
}

export interface FileUploadRequest {
  folder_id: string;
  client_id: string;
  password?: string;
}

// Response models
export interface ClientList {
  clients: Client[];
  total: number;
}

export interface FolderList {
  folders: Folder[];
  total: number;
}

export interface FileList {
  files: File[];
  total: number;
}

export interface BatchList {
  batches: BatchJob[];
  total: number;
}

// API response types
export interface ApiResponse<T> {
  data?: T;
  message?: string;
  error?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  limit: number;
  total_pages: number;
}

// Status types
export type ProcessingStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'skipped';
export type BatchStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'stopped';
export type FolderStatus = 'active' | 'archived';

// Filter and search types
export interface ClientFilters {
  search?: string;
  gstin?: string;
  pan?: string;
}

export interface FolderFilters {
  client_id?: string;
  status?: FolderStatus;
  search?: string;
}

export interface FileFilters {
  folder_id?: string;
  client_id?: string;
  status?: ProcessingStatus;
  file_type?: string;
}

export interface BatchFilters {
  status?: BatchStatus;
  client_id?: string;
  folder_id?: string;
}

// Sort types
export interface SortOptions {
  field: string;
  direction: 'asc' | 'desc';
}

// Pagination types
export interface PaginationOptions {
  page: number;
  limit: number;
  skip?: number;
}

// WebSocket message types
export interface WebSocketMessage {
  type: string;
  data: any;
  timestamp: string;
}

export interface BatchProgressMessage {
  batch_id: string;
  status: BatchStatus;
  processed_files: number;
  total_files: number;
  failed_files: number;
  current_file?: string;
  progress_percentage: number;
}

export interface FileProgressMessage {
  file_id: string;
  status: ProcessingStatus;
  progress: number;
  current_step: string;
  extracted_data?: Record<string, any>;
}

// Form validation types
export interface FormErrors {
  [key: string]: string;
}

export interface FormValidation {
  isValid: boolean;
  errors: FormErrors;
}

// UI state types
export interface UIState {
  loading: boolean;
  error: string | null;
  success: string | null;
}

export interface ModalState {
  isOpen: boolean;
  type: 'create' | 'edit' | 'delete' | 'view';
  data?: any;
}

// Navigation types
export interface NavigationItem {
  id: string;
  label: string;
  path: string;
  icon?: string;
  children?: NavigationItem[];
}

// Dashboard types
export interface DashboardStats {
  total_clients: number;
  total_folders: number;
  total_files: number;
  total_batches: number;
  active_batches: number;
  completed_batches: number;
  failed_batches: number;
}

export interface RecentActivity {
  id: string;
  type: 'client_created' | 'folder_created' | 'file_uploaded' | 'batch_started' | 'batch_completed';
  description: string;
  timestamp: string;
  entity_id: string;
  entity_name: string;
}

// Export types
export interface ExportOptions {
  format: 'json' | 'csv' | 'excel';
  include_metadata: boolean;
  date_range?: {
    start: string;
    end: string;
  };
}

export interface ExportResult {
  download_url: string;
  filename: string;
  size: number;
  expires_at: string;
}
