/**
 * WebSocket service for handling real-time communication
 */

import { WebSocketMessage, ProcessingJob, ChunkResult } from '../types';
import { WS_BASE_URL } from '../config/config';

const WS_BASE_URL_CONFIG = WS_BASE_URL;

export class WebSocketService {
  private websocket: WebSocket | null = null;
  private messageHandlers: Map<string, (message: WebSocketMessage) => void> = new Map();
  private errorHandlers: Map<string, (error: Event) => void> = new Map();
  private closeHandlers: Map<string, () => void> = new Map();

  /**
   * Connect to WebSocket with a specific job ID
   */
  connect(jobId: string): Promise<WebSocket> {
    return new Promise((resolve, reject) => {
      try {
        const ws = new WebSocket(`${WS_BASE_URL_CONFIG}/ws/${jobId}`);
        
        ws.onopen = () => {
          console.log('✅ WebSocket connected with job ID:', jobId);
          this.websocket = ws;
          resolve(ws);
        };

        ws.onerror = (error) => {
          console.error('❌ WebSocket connection failed:', error);
          reject(error);
        };

        ws.onclose = () => {
          console.log('🔌 WebSocket connection closed');
          this.websocket = null;
          
          // Call all close handlers
          this.closeHandlers.forEach(handler => handler());
        };

        ws.onmessage = (event) => {
          this.handleMessage(event);
        };

      } catch (error) {
        console.error('❌ Failed to create WebSocket:', error);
        reject(error);
      }
    });
  }

  /**
   * Disconnect from WebSocket
   */
  disconnect(): void {
    if (this.websocket) {
      this.websocket.close();
      this.websocket = null;
    }
  }

  /**
   * Send a message through WebSocket
   */
  sendMessage(message: WebSocketMessage): void {
    if (this.websocket && this.websocket.readyState === WebSocket.OPEN) {
      this.websocket.send(JSON.stringify(message));
    } else {
      console.warn('⚠️ WebSocket not connected, cannot send message');
    }
  }

  /**
   * Send a ping message
   */
  sendPing(jobId: string): void {
    this.sendMessage({
      type: 'ping',
      job_id: jobId,
      timestamp: Date.now(),
    });
  }

  /**
   * Request job status
   */
  requestJobStatus(jobId: string): void {
    this.sendMessage({
      type: 'status_request',
      job_id: jobId,
      timestamp: Date.now(),
    });
  }

  /**
   * Register a message handler
   */
  onMessage(type: string, handler: (message: WebSocketMessage) => void): void {
    this.messageHandlers.set(type, handler);
  }

  /**
   * Register an error handler
   */
  onError(id: string, handler: (error: Event) => void): void {
    this.errorHandlers.set(id, handler);
  }

  /**
   * Register a close handler
   */
  onClose(id: string, handler: () => void): void {
    this.closeHandlers.set(id, handler);
  }

  /**
   * Remove a message handler
   */
  removeMessageHandler(type: string): void {
    this.messageHandlers.delete(type);
  }

  /**
   * Remove an error handler
   */
  removeErrorHandler(id: string): void {
    this.errorHandlers.delete(id);
  }

  /**
   * Remove a close handler
   */
  removeCloseHandler(id: string): void {
    this.closeHandlers.delete(id);
  }

  /**
   * Handle incoming WebSocket messages
   */
  private handleMessage(event: MessageEvent): void {
    try {
      const message: WebSocketMessage = JSON.parse(event.data);
      console.log('📨 WebSocket message received:', message);
      
      const handler = this.messageHandlers.get(message.type);
      if (handler) {
        handler(message);
      } else {
        console.log('⚠️ No handler registered for message type:', message.type);
      }
    } catch (error) {
      console.error('❌ Failed to parse WebSocket message:', error);
    }
  }

  /**
   * Check if WebSocket is connected
   */
  isConnected(): boolean {
    return this.websocket !== null && this.websocket.readyState === WebSocket.OPEN;
  }

  /**
   * Get WebSocket ready state
   */
  getReadyState(): number {
    return this.websocket ? this.websocket.readyState : WebSocket.CLOSED;
  }

  /**
   * Get ready state as string
   */
  getReadyStateString(): string {
    const state = this.getReadyState();
    switch (state) {
      case WebSocket.CONNECTING: return 'CONNECTING';
      case WebSocket.OPEN: return 'OPEN';
      case WebSocket.CLOSING: return 'CLOSING';
      case WebSocket.CLOSED: return 'CLOSED';
      default: return 'UNKNOWN';
    }
  }
}

// Export a singleton instance
export const websocketService = new WebSocketService();
