/**
 * Custom hook for managing processing job state and functionality
 */

import { useState, useRef, useCallback, useEffect } from 'react';
import { ProcessingJob } from '../types';

interface UseProcessingJobReturn {
  currentJob: ProcessingJob | null;
  isProcessing: boolean;
  currentJobRef: React.MutableRefObject<ProcessingJob | null>;
  setCurrentJob: (job: ProcessingJob | null) => void;
  setIsProcessing: (processing: boolean) => void;
  createJob: (tempJobId: string) => void;
  updateJobStatus: (status: string, step: string, progress?: number) => void;
  updateJobProgress: (progress: number, step?: string) => void;
  completeJob: (result: any) => void;
  failJob: (error: string) => void;
  resetJob: () => void;
}

export const useProcessingJob = (): UseProcessingJobReturn => {
  const [currentJob, setCurrentJob] = useState<ProcessingJob | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const currentJobRef = useRef<ProcessingJob | null>(null);

  // Update refs to ensure WebSocket handlers have latest state
  useEffect(() => {
    currentJobRef.current = currentJob;
  }, [currentJob]);

  const createJob = useCallback((tempJobId: string) => {
    const newJob: ProcessingJob = {
      id: tempJobId,
      status: 'pending',
      progress: 0,
      current_step: 'Establishing WebSocket connection...',
      chunks_processed: 0,
      total_chunks: 0,
      chunk_results: [],
    };

    setCurrentJob(newJob);
    setIsProcessing(true);
  }, []);

  const updateJobStatus = useCallback((status: string, step: string, progress?: number) => {
    setCurrentJob(prev => {
      if (!prev) return prev;
      
      return {
        ...prev,
        status: status as any,
        current_step: step,
        ...(progress !== undefined && { progress }),
      };
    });
  }, []);

  const updateJobProgress = useCallback((progress: number, step?: string) => {
    setCurrentJob(prev => {
      if (!prev) return prev;
      
      return {
        ...prev,
        progress,
        ...(step && { current_step: step }),
      };
    });
  }, []);

  const completeJob = useCallback((result: any) => {
    setCurrentJob(prev => {
      if (!prev) return prev;
      
      return {
        ...prev,
        status: 'completed',
        progress: 100,
        current_step: 'Processing completed',
        result,
      };
    });
    
    setIsProcessing(false);
  }, []);

  const failJob = useCallback((error: string) => {
    setCurrentJob(prev => {
      if (!prev) return prev;
      
      return {
        ...prev,
        status: 'failed',
        current_step: `Processing failed: ${error}`,
      };
    });
    
    setIsProcessing(false);
  }, []);

  const resetJob = useCallback(() => {
    setCurrentJob(null);
    setIsProcessing(false);
  }, []);

  return {
    currentJob,
    isProcessing,
    currentJobRef,
    setCurrentJob,
    setIsProcessing,
    createJob,
    updateJobStatus,
    updateJobProgress,
    completeJob,
    failJob,
    resetJob,
  };
};
