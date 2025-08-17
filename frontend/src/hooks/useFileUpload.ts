/**
 * Custom hook for managing file upload state and logic
 */

import { useState, useCallback } from 'react';
import { isValidFileType, isValidFileSize } from '../utils';

interface UseFileUploadReturn {
  file: File | null;
  password: string;
  error: string | null;
  isProcessing: boolean;
  setFile: (file: File | null) => void;
  setPassword: (password: string) => void;
  setError: (error: string | null) => void;
  setIsProcessing: (isProcessing: boolean) => void;
  handleFileChange: (event: React.ChangeEvent<HTMLInputElement>) => void;
  handlePasswordChange: (event: React.ChangeEvent<HTMLInputElement>) => void;
  handleDragOver: (event: React.DragEvent) => void;
  handleDrop: (event: React.DragEvent) => void;
  resetFileUpload: () => void;
  validateFile: (file: File) => boolean;
}

export const useFileUpload = (): UseFileUploadReturn => {
  const [file, setFile] = useState<File | null>(null);
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);

  const validateFile = useCallback((file: File): boolean => {
    if (!isValidFileType(file)) {
      setError('Please select a valid PDF file.');
      return false;
    }

    if (!isValidFileSize(file)) {
      setError('File size exceeds 50MB limit.');
      return false;
    }

    setError(null);
    return true;
  }, []);

  const handleFileChange = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];
    console.log('File input change:', selectedFile);
    
    if (selectedFile && validateFile(selectedFile)) {
      setFile(selectedFile);
      console.log('File set successfully:', selectedFile.name);
    } else if (selectedFile) {
      setFile(null);
      console.log('Invalid file:', selectedFile.name);
    }
  }, [validateFile]);

  const handlePasswordChange = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    setPassword(event.target.value);
  }, []);

  const handleDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.stopPropagation();
  }, []);

  const handleDrop = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.stopPropagation();
    
    const droppedFiles = event.dataTransfer.files;
    console.log('Files dropped:', droppedFiles);
    
    if (droppedFiles.length > 0) {
      const selectedFile = droppedFiles[0];
      console.log('Dropped file:', selectedFile);
      
      if (validateFile(selectedFile)) {
        setFile(selectedFile);
        console.log('File set from drop:', selectedFile.name);
      }
    }
  }, [validateFile]);

  const resetFileUpload = useCallback(() => {
    setFile(null);
    setPassword('');
    setError(null);
    setIsProcessing(false);
  }, []);

  return {
    file,
    password,
    error,
    isProcessing,
    setFile,
    setPassword,
    setError,
    setIsProcessing,
    handleFileChange,
    handlePasswordChange,
    handleDragOver,
    handleDrop,
    resetFileUpload,
    validateFile,
  };
};
