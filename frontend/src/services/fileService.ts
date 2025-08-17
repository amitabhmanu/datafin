/**
 * File service for handling file uploads and validation
 */

import { UploadResponse, ApiResponse } from '../types';
import { API_BASE_URL } from '../config/config';

const API_BASE_URL_CONFIG = API_BASE_URL;

export class FileService {
  /**
   * Upload a file to the backend
   */
  static async uploadFile(file: File, password: string): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    if (password) {
      formData.append('password', password);
    }

    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Upload failed: ${response.status} ${response.statusText}`);
      }

      const result: UploadResponse = await response.json();
      return result;
    } catch (error) {
      console.error('File upload error:', error);
      throw new Error(`Upload failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Process a file synchronously
   */
  static async processFileSync(file: File, password: string): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);
    if (password) {
      formData.append('password', password);
    }

    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/process-sync`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Processing failed: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      return result;
    } catch (error) {
      console.error('File processing error:', error);
      throw new Error(`Processing failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Get job status
   */
  static async getJobStatus(jobId: string): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/jobs/${jobId}/status`);
      
      if (!response.ok) {
        throw new Error(`Failed to get job status: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      return result;
    } catch (error) {
      console.error('Get job status error:', error);
      throw new Error(`Failed to get job status: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Get job result
   */
  static async getJobResult(jobId: string): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/jobs/${jobId}/result`);
      
      if (!response.ok) {
        throw new Error(`Failed to get job result: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      return result;
    } catch (error) {
      console.error('Get job result error:', error);
      throw new Error(`Failed to get job result: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Delete a job
   */
  static async deleteJob(jobId: string): Promise<ApiResponse> {
    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/jobs/${jobId}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error(`Failed to delete job: ${response.status} ${response.statusText}`);
      }

      const result: ApiResponse = await response.json();
      return result;
    } catch (error) {
      console.error('Delete job error:', error);
      throw new Error(`Failed to delete job: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Retry a failed job
   */
  static async retryJob(jobId: string): Promise<ApiResponse> {
    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/jobs/${jobId}/retry`, {
        method: 'POST',
      });

      if (!response.ok) {
        throw new Error(`Failed to retry job: ${response.status} ${response.statusText}`);
      }

      const result: ApiResponse = await response.json();
      return result;
    } catch (error) {
      console.error('Retry job error:', error);
      throw new Error(`Failed to retry job: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Get processing statistics
   */
  static async getStats(): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/stats`);
      
      if (!response.ok) {
        throw new Error(`Failed to get stats: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      return result;
    } catch (error) {
      console.error('Get stats error:', error);
      throw new Error(`Failed to get stats: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }

  /**
   * Check backend health
   */
  static async checkHealth(): Promise<any> {
    try {
      const response = await fetch(`${API_BASE_URL_CONFIG}/api/health`);
      
      if (!response.ok) {
        throw new Error(`Health check failed: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      return result;
    } catch (error) {
      console.error('Health check error:', error);
      throw new Error(`Health check failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  }
}
