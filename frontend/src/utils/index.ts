/**
 * Frontend Utility Functions
 * 
 * This file contains helper functions and utilities used throughout the frontend application.
 */

import { JobStatus, ChunkStatus } from '../types';

/**
 * Get the appropriate icon for a job status
 */
export const getStatusIcon = (status: JobStatus): string => {
  switch (status) {
    case 'completed': return '✅';
    case 'processing': return '🔄';
    case 'failed': return '❌';
    default: return '⏳';
  }
};

/**
 * Get the appropriate icon for a chunk type
 */
export const getChunkTypeIcon = (type: string): string => {
  switch (type) {
    case 'overview': return '📋';
    case 'table': return '📊';
    case 'text': return '📄';
    default: return '📝';
  }
};

/**
 * Get the appropriate CSS classes for a chunk status
 */
export const getChunkStatusColor = (status: ChunkStatus): string => {
  switch (status) {
    case 'completed': return 'bg-green-100 border-green-300 text-green-800';
    case 'processing': return 'bg-blue-100 border-blue-300 text-blue-800';
    case 'failed': return 'bg-red-100 border-red-300 text-red-800';
    default: return 'bg-gray-100 border-gray-300 text-gray-600';
  }
};

/**
 * Format file size in human-readable format
 */
export const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

/**
 * Validate file type
 */
export const isValidFileType = (file: File, allowedTypes: string[] = ['application/pdf']): boolean => {
  return allowedTypes.includes(file.type);
};

/**
 * Validate file size
 */
export const isValidFileSize = (file: File, maxSizeMB: number = 50): boolean => {
  const maxSizeBytes = maxSizeMB * 1024 * 1024;
  return file.size <= maxSizeBytes;
};

/**
 * Format timestamp to readable time
 */
export const formatTimestamp = (timestamp: number): string => {
  return new Date(timestamp * 1000).toLocaleTimeString();
};

/**
 * Get progress percentage
 */
export const getProgressPercentage = (current: number, total: number): number => {
  if (total === 0) return 0;
  return Math.round((current / total) * 100);
};

/**
 * Debounce function for performance optimization
 */
export const debounce = <T extends (...args: any[]) => any>(
  func: T,
  wait: number
): ((...args: Parameters<T>) => void) => {
  let timeout: NodeJS.Timeout;
  
  return (...args: Parameters<T>) => {
    clearTimeout(timeout);
    timeout = setTimeout(() => func(...args), wait);
  };
};

/**
 * Generate a unique ID
 */
export const generateId = (): string => {
  return `id_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
};

/**
 * Check if a value is empty or null
 */
export const isEmpty = (value: any): boolean => {
  if (value === null || value === undefined) return true;
  if (typeof value === 'string') return value.trim().length === 0;
  if (Array.isArray(value)) return value.length === 0;
  if (typeof value === 'object') return Object.keys(value).length === 0;
  return false;
};

/**
 * Deep clone an object
 */
export const deepClone = <T>(obj: T): T => {
  if (obj === null || typeof obj !== 'object') return obj;
  if (obj instanceof Date) return new Date(obj.getTime()) as T;
  if (obj instanceof Array) return obj.map(item => deepClone(item)) as T;
  if (typeof obj === 'object') {
    const clonedObj = {} as T;
    for (const key in obj) {
      if (obj.hasOwnProperty(key)) {
        clonedObj[key] = deepClone(obj[key]);
      }
    }
    return clonedObj;
  }
  return obj;
};
