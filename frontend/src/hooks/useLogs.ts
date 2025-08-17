/**
 * Custom hook for managing logs state and functionality
 */

import { useState, useRef, useCallback, useEffect } from 'react';
import { LogEntry, LogLevel } from '../types';

interface UseLogsReturn {
  logs: LogEntry[];
  autoScrollLogs: boolean;
  logsEndRef: React.RefObject<HTMLDivElement>;
  addLog: (level: LogLevel, message: string, data?: any) => void;
  clearLogs: () => void;
  setAutoScrollLogs: (enabled: boolean) => void;
  scrollToBottom: () => void;
}

export const useLogs = (): UseLogsReturn => {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [autoScrollLogs, setAutoScrollLogs] = useState(true);
  const logsEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll logs to bottom when new logs arrive
  useEffect(() => {
    if (autoScrollLogs && logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [logs, autoScrollLogs]);

  const addLog = useCallback((level: LogLevel, message: string, data?: any) => {
    const newLog: LogEntry = {
      level,
      message,
      data,
      timestamp: Math.floor(Date.now() / 1000),
    };

    setLogs(prevLogs => [...prevLogs, newLog]);
  }, []);

  const clearLogs = useCallback(() => {
    setLogs([]);
  }, []);

  const scrollToBottom = useCallback(() => {
    if (logsEndRef.current) {
      logsEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, []);

  return {
    logs,
    autoScrollLogs,
    logsEndRef,
    addLog,
    clearLogs,
    setAutoScrollLogs,
    scrollToBottom,
  };
};
