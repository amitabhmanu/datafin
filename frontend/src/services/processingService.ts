/**
 * Processing service for orchestrating PDF processing workflow
 */

import { FileService } from './fileService';
import { websocketService } from './websocketService';
import { ProcessingJob, ChunkResult, LogEntry, LogLevel } from '../types';
import { API_BASE_URL } from '../config/config';

const API_BASE_URL_CONFIG = API_BASE_URL;

export class ProcessingService {
  private currentJob: ProcessingJob | null = null;
  private onProgressUpdate?: (job: ProcessingJob) => void;
  private onLogUpdate?: (log: LogEntry) => void;
  private onJobComplete?: (job: ProcessingJob) => void;
  private onJobError?: (error: string) => void;

  /**
   * Set progress update callback
   */
  onProgress(callback: (job: ProcessingJob) => void): void {
    this.onProgressUpdate = callback;
  }

  /**
   * Set log update callback
   */
  onLog(callback: (log: LogEntry) => void): void {
    this.onLogUpdate = callback;
  }

  /**
   * Set job complete callback
   */
  onComplete(callback: (job: ProcessingJob) => void): void {
    this.onJobComplete = callback;
  }

  /**
   * Set job error callback
   */
  onError(callback: (error: string) => void): void {
    this.onJobError = callback;
  }

  /**
   * Start processing a PDF file
   */
  async startProcessing(file: File, password: string): Promise<string> {
    try {
      // Create a temporary job ID for WebSocket connection
      const tempJobId = `temp_${Date.now()}`;
      
      // Create initial job
      this.currentJob = {
        id: tempJobId,
        status: 'pending',
        progress: 0,
        current_step: 'Establishing WebSocket connection...',
        chunks_processed: 0,
        total_chunks: 0,
        chunk_results: [],
      };

      this.notifyProgressUpdate();

      // Establish WebSocket connection first
      await this.establishWebSocketConnection(tempJobId);

      // Process file directly (no separate upload step)
      await this.processFileDirectly(file, password, tempJobId);

      return tempJobId;

    } catch (error) {
      const errorMessage = `Failed to start processing: ${error instanceof Error ? error.message : 'Unknown error'}`;
      console.error(errorMessage, error);
      this.notifyError(errorMessage);
      throw new Error(errorMessage);
    }
  }

  /**
   * Establish WebSocket connection
   */
  private async establishWebSocketConnection(jobId: string): Promise<void> {
    try {
      // Set up WebSocket message handlers
      this.setupWebSocketHandlers(jobId);

      // Connect to WebSocket
      await websocketService.connect(jobId);

      // Update job status
      this.updateJobStatus('pending', 'WebSocket connected, uploading file...', 10);
      this.notifyLog('INFO', 'WebSocket connection established successfully');

    } catch (error) {
      const errorMessage = `WebSocket connection failed: ${error instanceof Error ? error.message : 'Unknown error'}`;
      console.error(errorMessage, error);
      this.notifyError(errorMessage);
      throw new Error(errorMessage);
    }
  }

  /**
   * Process file directly using the synchronous endpoint
   */
  private async processFileDirectly(file: File, password: string, jobId: string): Promise<void> {
    try {
      // Update job status
      this.updateJobStatus('processing', 'Processing file on backend...', 50);
      this.notifyLog('INFO', 'Starting file processing');

      // Call the synchronous processing endpoint
      const formData = new FormData();
      formData.append('file', file);
      if (password) {
        formData.append('password', password);
      }

      const response = await fetch(`${API_BASE_URL_CONFIG}/api/process-sync`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Processing failed: ${response.status} ${response.statusText}`);
      }

      const result = await response.json();
      
      // Check if processing actually succeeded by examining the result
      if (result && result.success === true) {
        // Processing succeeded
        this.updateJobStatus('completed', 'Processing completed successfully', 100);
        this.notifyLog('SUCCESS', 'Processing completed successfully');
        this.completeJob(result);
      } else {
        // Processing failed - check for errors
        const errorDetails = result?.metadata?.errors || result?.errors || ['Processing failed with unknown error'];
        const errorMessage = `Processing failed: ${errorDetails.join(', ')}`;
        
        this.updateJobStatus('failed', errorMessage, 0);
        this.notifyLog('ERROR', errorMessage);
        this.failJob(errorMessage);
        
        throw new Error(errorMessage);
      }

    } catch (error) {
      const errorMessage = `File processing failed: ${error instanceof Error ? error.message : 'Unknown error'}`;
      console.error(errorMessage, error);
      this.failJob(errorMessage);
      throw new Error(errorMessage);
    }
  }



  /**
   * Get API base URL
   */
  private getApiBaseUrl(): string {
    // Use configuration from config module
    return API_BASE_URL_CONFIG;
  }

  /**
   * Set up WebSocket message handlers
   */
  private setupWebSocketHandlers(jobId: string): void {
    // Handle progress updates
    websocketService.onMessage('progress_update', (message) => {
      if (message.data) {
        const { progress, step } = message.data;
        this.updateJobProgress(progress, step);
        this.notifyLog('INFO', `Progress: ${step} (${progress}%)`);
      }
    });

    // Handle chunk updates
    websocketService.onMessage('chunk_update', (message) => {
      if (message.data) {
        this.updateChunkResult(message.data);
        this.notifyLog('INFO', `Chunk ${message.data.chunk_number} ${message.data.status}`);
      }
    });

    // Handle log updates
    websocketService.onMessage('log_update', (message) => {
      if (message.data) {
        const { level, message: logMessage, data } = message.data;
        this.notifyLog(level, logMessage, data);
      }
    });

    // Handle completion
    websocketService.onMessage('completion', (message) => {
      if (message.data) {
        this.completeJob(message.data);
        this.notifyLog('SUCCESS', 'Processing completed successfully');
      }
    });

    // Handle errors
    websocketService.onMessage('error', (message) => {
      if (message.data) {
        const errorMessage = message.data.error || 'Unknown error occurred';
        this.failJob(errorMessage);
        this.notifyLog('ERROR', errorMessage);
      }
    });

    // Handle connection confirmation
    websocketService.onMessage('connection_confirmation', (message) => {
      this.notifyLog('INFO', 'WebSocket connection confirmed');
    });

    // Handle pong responses
    websocketService.onMessage('pong', (message) => {
      // Keep connection alive
      console.log('Pong received from server');
    });

    // Handle status responses
    websocketService.onMessage('status_response', (message) => {
      if (message.data) {
        this.updateJobFromStatus(message.data);
      }
    });
  }

  /**
   * Update job status
   */
  private updateJobStatus(status: string, step: string, progress?: number): void {
    if (this.currentJob) {
      this.currentJob.status = status as any;
      this.currentJob.current_step = step;
      if (progress !== undefined) {
        this.currentJob.progress = progress;
      }
      this.notifyProgressUpdate();
    }
  }

  /**
   * Update job progress
   */
  private updateJobProgress(progress: number, step?: string): void {
    if (this.currentJob) {
      this.currentJob.progress = progress;
      if (step) {
        this.currentJob.current_step = step;
      }
      this.notifyProgressUpdate();
    }
  }

  /**
   * Update chunk result
   */
  private updateChunkResult(chunkData: any): void {
    if (this.currentJob) {
      const chunkResult: ChunkResult = {
        number: chunkData.chunk_number || 0,
        type: chunkData.chunk_type || 'unknown',
        priority: chunkData.priority || 'normal',
        status: chunkData.status || 'pending',
        extracted_data: chunkData.extracted_data,
        error: chunkData.error,
        processing_time: chunkData.processing_time,
      };

      // Update or add chunk result
      const existingIndex = this.currentJob.chunk_results.findIndex(
        c => c.number === chunkResult.number
      );

      if (existingIndex >= 0) {
        this.currentJob.chunk_results[existingIndex] = chunkResult;
      } else {
        this.currentJob.chunk_results.push(chunkResult);
      }

      // Update chunks processed count
      this.currentJob.chunks_processed = this.currentJob.chunk_results.filter(
        c => c.status === 'completed'
      ).length;

      this.notifyProgressUpdate();
    }
  }

  /**
   * Update job from status response
   */
  private updateJobFromStatus(statusData: any): void {
    if (this.currentJob && statusData) {
      this.currentJob.status = statusData.status || this.currentJob.status;
      this.currentJob.progress = statusData.progress || this.currentJob.progress;
      this.currentJob.current_step = statusData.current_step || this.currentJob.current_step;
      this.notifyProgressUpdate();
    }
  }

  /**
   * Complete job
   */
  private completeJob(result: any): void {
    if (this.currentJob) {
      this.currentJob.status = 'completed';
      this.currentJob.progress = 100;
      this.currentJob.current_step = 'Processing completed';
      this.currentJob.result = result;
      this.notifyProgressUpdate();
      
      if (this.onJobComplete) {
        this.onJobComplete(this.currentJob);
      }
    }
  }

  /**
   * Fail job
   */
  private failJob(error: string): void {
    if (this.currentJob) {
      this.currentJob.status = 'failed';
      this.currentJob.current_step = `Processing failed: ${error}`;
      this.notifyProgressUpdate();
      
      if (this.onJobError) {
        this.onJobError(error);
      }
    }
  }

  /**
   * Notify progress update
   */
  private notifyProgressUpdate(): void {
    if (this.onProgressUpdate && this.currentJob) {
      this.onProgressUpdate(this.currentJob);
    }
  }

  /**
   * Notify log update
   */
  private notifyLog(level: LogLevel, message: string, data?: any): void {
    if (this.onLogUpdate) {
      const log: LogEntry = {
        level,
        message,
        data,
        timestamp: Math.floor(Date.now() / 1000),
      };
      this.onLogUpdate(log);
    }
  }

  /**
   * Notify error
   */
  private notifyError(error: string): void {
    if (this.onJobError) {
      this.onJobError(error);
    }
  }

  /**
   * Get current job
   */
  getCurrentJob(): ProcessingJob | null {
    return this.currentJob;
  }

  /**
   * Stop processing
   */
  stopProcessing(): void {
    if (this.currentJob) {
      this.currentJob.status = 'failed';
      this.currentJob.current_step = 'Processing stopped by user';
      this.notifyProgressUpdate();
    }
    
    websocketService.disconnect();
  }

  /**
   * Reset processing state
   */
  reset(): void {
    this.currentJob = null;
    websocketService.disconnect();
  }
}

// Export a singleton instance
export const processingService = new ProcessingService();
