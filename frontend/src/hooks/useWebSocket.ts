/**
 * Custom hook for managing WebSocket connections and communication
 */

import { useState, useRef, useCallback, useEffect } from 'react';
import { WebSocketMessage } from '../types';
import { WS_BASE_URL } from '../config/config';

const WS_BASE_URL_CONFIG = WS_BASE_URL;

interface UseWebSocketReturn {
  websocket: WebSocket | null;
  wsRef: React.MutableRefObject<WebSocket | null>;
  isConnected: boolean;
  connect: (jobId: string) => Promise<WebSocket>;
  disconnect: () => void;
  sendMessage: (message: WebSocketMessage) => void;
  onMessage: (callback: (message: WebSocketMessage) => void) => void;
  onError: (callback: (error: Event) => void) => void;
  onClose: (callback: () => void) => void;
}

export const useWebSocket = (): UseWebSocketReturn => {
  const [websocket, setWebsocket] = useState<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const messageCallbackRef = useRef<((message: WebSocketMessage) => void) | null>(null);
  const errorCallbackRef = useRef<((error: Event) => void) | null>(null);
  const closeCallbackRef = useRef<(() => void) | null>(null);

  const connect = useCallback((jobId: string): Promise<WebSocket> => {
    return new Promise((resolve, reject) => {
      try {
        const ws = new WebSocket(`${WS_BASE_URL_CONFIG}/ws/${jobId}`);
        
        ws.onopen = () => {
          console.log('✅ WebSocket connected with job ID:', jobId);
          setWebsocket(ws);
          wsRef.current = ws;
          setIsConnected(true);
          resolve(ws);
        };

        ws.onerror = (error) => {
          console.error('❌ WebSocket connection failed:', error);
          setIsConnected(false);
          reject(error);
        };

        ws.onclose = () => {
          console.log('🔌 WebSocket connection closed');
          setWebsocket(null);
          wsRef.current = null;
          setIsConnected(false);
          
          if (closeCallbackRef.current) {
            closeCallbackRef.current();
          }
        };

        ws.onmessage = (event) => {
          try {
            const message: WebSocketMessage = JSON.parse(event.data);
            console.log('📨 WebSocket message received:', message);
            
            if (messageCallbackRef.current) {
              messageCallbackRef.current(message);
            }
          } catch (error) {
            console.error('❌ Failed to parse WebSocket message:', error);
          }
        };

      } catch (error) {
        console.error('❌ Failed to create WebSocket:', error);
        reject(error);
      }
    });
  }, []);

  const disconnect = useCallback(() => {
    if (websocket) {
      websocket.close();
      setWebsocket(null);
      wsRef.current = null;
      setIsConnected(false);
    }
  }, [websocket]);

  const sendMessage = useCallback((message: WebSocketMessage) => {
    if (websocket && websocket.readyState === WebSocket.OPEN) {
      websocket.send(JSON.stringify(message));
    } else {
      console.warn('⚠️ WebSocket not connected, cannot send message');
    }
  }, [websocket]);

  const onMessage = useCallback((callback: (message: WebSocketMessage) => void) => {
    messageCallbackRef.current = callback;
  }, []);

  const onError = useCallback((callback: (error: Event) => void) => {
    errorCallbackRef.current = callback;
  }, []);

  const onClose = useCallback((callback: () => void) => {
    closeCallbackRef.current = callback;
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (websocket) {
        websocket.close();
      }
    };
  }, [websocket]);

  return {
    websocket,
    wsRef,
    isConnected,
    connect,
    disconnect,
    sendMessage,
    onMessage,
    onError,
    onClose,
  };
};
