/**
 * Tests for useFileUpload hook
 */

import { renderHook, act } from '@testing-library/react';
import { useFileUpload } from '../../../frontend/src/hooks/useFileUpload';

// Mock utility functions
jest.mock('../../../frontend/src/utils', () => ({
  isValidFileType: jest.fn(),
  isValidFileSize: jest.fn(),
}));

import { isValidFileType, isValidFileSize } from '../../../frontend/src/utils';

describe('useFileUpload Hook', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    (isValidFileType as jest.Mock).mockReturnValue(true);
    (isValidFileSize as jest.Mock).mockReturnValue(true);
  });

  describe('Initial State', () => {
    it('should initialize with default values', () => {
      const { result } = renderHook(() => useFileUpload());

      expect(result.current.file).toBeNull();
      expect(result.current.password).toBe('');
      expect(result.current.error).toBeNull();
      expect(result.current.isProcessing).toBe(false);
    });
  });

  describe('State Setters', () => {
    it('should set file correctly', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      act(() => {
        result.current.setFile(testFile);
      });

      expect(result.current.file).toBe(testFile);
    });

    it('should set password correctly', () => {
      const { result } = renderHook(() => useFileUpload());
      const testPassword = 'test123';

      act(() => {
        result.current.setPassword(testPassword);
      });

      expect(result.current.password).toBe(testPassword);
    });

    it('should set error correctly', () => {
      const { result } = renderHook(() => useFileUpload());
      const testError = 'Test error message';

      act(() => {
        result.current.setError(testError);
      });

      expect(result.current.error).toBe(testError);
    });

    it('should set isProcessing correctly', () => {
      const { result } = renderHook(() => useFileUpload());

      act(() => {
        result.current.setIsProcessing(true);
      });

      expect(result.current.isProcessing).toBe(true);
    });
  });

  describe('File Validation', () => {
    it('should validate file type correctly', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(false);

      act(() => {
        const isValid = result.current.validateFile(testFile);
        expect(isValid).toBe(false);
      });

      expect(result.current.error).toBe('Please select a valid PDF file.');
    });

    it('should validate file size correctly', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(false);

      act(() => {
        const isValid = result.current.validateFile(testFile);
        expect(isValid).toBe(false);
      });

      expect(result.current.error).toBe('File size exceeds 50MB limit.');
    });

    it('should pass validation for valid files', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(true);

      act(() => {
        const isValid = result.current.validateFile(testFile);
        expect(isValid).toBe(true);
      });

      expect(result.current.error).toBeNull();
    });

    it('should clear error when validation passes', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      // Set initial error
      act(() => {
        result.current.setError('Previous error');
      });

      expect(result.current.error).toBe('Previous error');

      // Validate valid file
      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(true);

      act(() => {
        result.current.validateFile(testFile);
      });

      expect(result.current.error).toBeNull();
    });
  });

  describe('File Input Handling', () => {
    it('should handle file input change with valid file', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(true);

      const mockEvent = {
        target: {
          files: [testFile]
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handleFileChange(mockEvent);
      });

      expect(result.current.file).toBe(testFile);
      expect(result.current.error).toBeNull();
    });

    it('should handle file input change with invalid file', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(false);

      const mockEvent = {
        target: {
          files: [testFile]
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handleFileChange(mockEvent);
      });

      expect(result.current.file).toBeNull();
      expect(result.current.error).toBe('Please select a valid PDF file.');
    });

    it('should handle file input change with no files', () => {
      const { result } = renderHook(() => useFileUpload());

      const mockEvent = {
        target: {
          files: undefined
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handleFileChange(mockEvent);
      });

      expect(result.current.file).toBeNull();
    });

    it('should handle file input change with empty files array', () => {
      const { result } = renderHook(() => useFileUpload());

      const mockEvent = {
        target: {
          files: []
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handleFileChange(mockEvent);
      });

      expect(result.current.file).toBeNull();
    });
  });

  describe('Password Handling', () => {
    it('should handle password input change', () => {
      const { result } = renderHook(() => useFileUpload());
      const testPassword = 'newpassword123';

      const mockEvent = {
        target: {
          value: testPassword
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handlePasswordChange(mockEvent);
      });

      expect(result.current.password).toBe(testPassword);
    });

    it('should handle empty password input', () => {
      const { result } = renderHook(() => useFileUpload());

      const mockEvent = {
        target: {
          value: ''
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handlePasswordChange(mockEvent);
      });

      expect(result.current.password).toBe('');
    });
  });

  describe('Drag and Drop Handling', () => {
    it('should handle drag over event', () => {
      const { result } = renderHook(() => useFileUpload());
      const mockEvent = {
        preventDefault: jest.fn(),
        stopPropagation: jest.fn()
      } as unknown as React.DragEvent;

      act(() => {
        result.current.handleDragOver(mockEvent);
      });

      expect(mockEvent.preventDefault).toHaveBeenCalled();
      expect(mockEvent.stopPropagation).toHaveBeenCalled();
    });

    it('should handle drop event with valid file', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(true);

      const mockEvent = {
        preventDefault: jest.fn(),
        stopPropagation: jest.fn(),
        dataTransfer: {
          files: [testFile]
        }
      } as unknown as React.DragEvent;

      act(() => {
        result.current.handleDrop(mockEvent);
      });

      expect(mockEvent.preventDefault).toHaveBeenCalled();
      expect(mockEvent.stopPropagation).toHaveBeenCalled();
      expect(result.current.file).toBe(testFile);
      expect(result.current.error).toBeNull();
    });

    it('should handle drop event with invalid file', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(false);

      const mockEvent = {
        preventDefault: jest.fn(),
        stopPropagation: jest.fn(),
        dataTransfer: {
          files: [testFile]
        }
      } as unknown as React.DragEvent;

      act(() => {
        result.current.handleDrop(mockEvent);
      });

      expect(mockEvent.preventDefault).toHaveBeenCalled();
      expect(mockEvent.stopPropagation).toHaveBeenCalled();
      expect(result.current.file).toBeNull();
      expect(result.current.error).toBe('Please select a valid PDF file.');
    });

    it('should handle drop event with no files', () => {
      const { result } = renderHook(() => useFileUpload());

      const mockEvent = {
        preventDefault: jest.fn(),
        stopPropagation: jest.fn(),
        dataTransfer: {
          files: []
        }
      } as unknown as React.DragEvent;

      act(() => {
        result.current.handleDrop(mockEvent);
      });

      expect(mockEvent.preventDefault).toHaveBeenCalled();
      expect(mockEvent.stopPropagation).toHaveBeenCalled();
      expect(result.current.file).toBeNull();
    });

    it('should handle drop event with multiple files (takes first)', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile1 = new File(['test content 1'], 'test1.pdf', { type: 'application/pdf' });
      const testFile2 = new File(['test content 2'], 'test2.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(true);

      const mockEvent = {
        preventDefault: jest.fn(),
        stopPropagation: jest.fn(),
        dataTransfer: {
          files: [testFile1, testFile2]
        }
      } as unknown as React.DragEvent;

      act(() => {
        result.current.handleDrop(mockEvent);
      });

      expect(result.current.file).toBe(testFile1);
    });
  });

  describe('Reset Functionality', () => {
    it('should reset all state values', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      // Set some state values
      act(() => {
        result.current.setFile(testFile);
        result.current.setPassword('test123');
        result.current.setError('Test error');
        result.current.setIsProcessing(true);
      });

      // Verify state is set
      expect(result.current.file).toBe(testFile);
      expect(result.current.password).toBe('test123');
      expect(result.current.error).toBe('Test error');
      expect(result.current.isProcessing).toBe(true);

      // Reset
      act(() => {
        result.current.resetFileUpload();
      });

      // Verify state is reset
      expect(result.current.file).toBeNull();
      expect(result.current.password).toBe('');
      expect(result.current.error).toBeNull();
      expect(result.current.isProcessing).toBe(false);
    });
  });

  describe('Console Logging', () => {
    let consoleSpy: jest.SpyInstance;

    beforeEach(() => {
      consoleSpy = jest.spyOn(console, 'log').mockImplementation();
    });

    afterEach(() => {
      consoleSpy.mockRestore();
    });

    it('should log file input change events', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(true);

      const mockEvent = {
        target: {
          files: [testFile]
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handleFileChange(mockEvent);
      });

      expect(consoleSpy).toHaveBeenCalledWith('File input change:', testFile);
      expect(consoleSpy).toHaveBeenCalledWith('File set successfully:', testFile.name);
    });

    it('should log invalid file events', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(false);

      const mockEvent = {
        target: {
          files: [testFile]
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handleFileChange(mockEvent);
      });

      expect(consoleSpy).toHaveBeenCalledWith('File input change:', testFile);
      expect(consoleSpy).toHaveBeenCalledWith('Invalid file:', testFile.name);
    });

    it('should log drag and drop events', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      (isValidFileType as jest.Mock).mockReturnValue(true);
      (isValidFileSize as jest.Mock).mockReturnValue(true);

      const mockEvent = {
        preventDefault: jest.fn(),
        stopPropagation: jest.fn(),
        dataTransfer: {
          files: [testFile]
        }
      } as unknown as React.DragEvent;

      act(() => {
        result.current.handleDrop(mockEvent);
      });

      expect(consoleSpy).toHaveBeenCalledWith('Files dropped:', [testFile]);
      expect(consoleSpy).toHaveBeenCalledWith('Dropped file:', testFile);
      expect(consoleSpy).toHaveBeenCalledWith('File set from drop:', testFile.name);
    });
  });

  describe('Hook Stability', () => {
    it('should maintain stable function references between renders', () => {
      const { result, rerender } = renderHook(() => useFileUpload());

      const initialFunctions = {
        setFile: result.current.setFile,
        setPassword: result.current.setPassword,
        setError: result.current.setError,
        setIsProcessing: result.current.setIsProcessing,
        handleFileChange: result.current.handleFileChange,
        handlePasswordChange: result.current.handlePasswordChange,
        handleDragOver: result.current.handleDragOver,
        handleDrop: result.current.handleDrop,
        resetFileUpload: result.current.resetFileUpload,
        validateFile: result.current.validateFile
      };

      rerender();

      expect(result.current.setFile).toBe(initialFunctions.setFile);
      expect(result.current.setPassword).toBe(initialFunctions.setPassword);
      expect(result.current.setError).toBe(initialFunctions.setError);
      expect(result.current.setIsProcessing).toBe(initialFunctions.setIsProcessing);
      expect(result.current.handleFileChange).toBe(initialFunctions.handleFileChange);
      expect(result.current.handlePasswordChange).toBe(initialFunctions.handlePasswordChange);
      expect(result.current.handleDragOver).toBe(initialFunctions.handleDragOver);
      expect(result.current.handleDrop).toBe(initialFunctions.handleDrop);
      expect(result.current.resetFileUpload).toBe(initialFunctions.resetFileUpload);
      expect(result.current.validateFile).toBe(initialFunctions.validateFile);
    });
  });

  describe('Edge Cases', () => {
    it('should handle null file input', () => {
      const { result } = renderHook(() => useFileUpload());

      const mockEvent = {
        target: {
          files: null
        }
      } as React.ChangeEvent<HTMLInputElement>;

      act(() => {
        result.current.handleFileChange(mockEvent);
      });

      expect(result.current.file).toBeNull();
    });

    it('should handle undefined dataTransfer in drop event', () => {
      const { result } = renderHook(() => useFileUpload());

      const mockEvent = {
        preventDefault: jest.fn(),
        stopPropagation: jest.fn(),
        dataTransfer: undefined
      } as unknown as React.DragEvent;

      act(() => {
        result.current.handleDrop(mockEvent);
      });

      expect(result.current.file).toBeNull();
    });

    it('should handle validation errors gracefully', () => {
      const { result } = renderHook(() => useFileUpload());
      const testFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });

      // Mock validation to throw error
      (isValidFileType as jest.Mock).mockImplementation(() => {
        throw new Error('Validation error');
      });

      act(() => {
        expect(() => result.current.validateFile(testFile)).toThrow('Validation error');
      });
    });
  });
});
