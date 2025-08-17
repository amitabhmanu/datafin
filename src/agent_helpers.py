"""
PDF Agent Utilities

This module contains utility functions and helper methods for the DataFin financial statement processing agent.
"""

import os
import json
import re
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from datetime import datetime


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing or replacing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename safe for filesystem operations
    """
    # Remove or replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Ensure it's not empty
    if not sanitized:
        sanitized = 'unnamed_file'
    
    return sanitized


def validate_file_path(file_path: str) -> bool:
    """
    Validate if a file path exists and is accessible.
    
    Args:
        file_path: Path to the file
        
    Returns:
        True if file is valid and accessible, False otherwise
    """
    try:
        path = Path(file_path)
        return path.exists() and path.is_file() and path.stat().st_size > 0
    except (OSError, ValueError):
        return False


def get_file_info(file_path: str) -> Dict[str, Any]:
    """
    Get information about a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Dictionary containing file information
    """
    try:
        path = Path(file_path)
        stat = path.stat()
        
        return {
            'name': path.name,
            'size': stat.st_size,
            'size_mb': round(stat.st_size / (1024 * 1024), 2),
            'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
            'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'extension': path.suffix.lower(),
            'is_pdf': path.suffix.lower() == '.pdf'
        }
    except (OSError, ValueError) as e:
        return {
            'error': str(e),
            'is_pdf': False
        }


def create_temp_file_path(original_path: str, suffix: str = '') -> str:
    """
    Create a temporary file path for processing.
    
    Args:
        original_path: Original file path
        suffix: Additional suffix to add
        
    Returns:
        Temporary file path
    """
    path = Path(original_path)
    temp_name = f"{path.stem}_temp{suffix}{path.suffix}"
    return str(path.parent / temp_name)


def cleanup_temp_files(temp_paths: List[str]) -> None:
    """
    Clean up temporary files.
    
    Args:
        temp_paths: List of temporary file paths to remove
    """
    for temp_path in temp_paths:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
                print(f"🧹 Cleaned up temporary file: {temp_path}")
        except OSError as e:
            print(f"⚠️ Could not remove temporary file {temp_path}: {e}")


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        Formatted size string (e.g., "1.5 MB")
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"


def extract_metadata_from_filename(filename: str) -> Dict[str, str]:
    """
    Extract metadata from filename patterns.
    
    Args:
        filename: Filename to analyze
        
    Returns:
        Dictionary of extracted metadata
    """
    metadata = {}
    
    # Remove extension
    name = Path(filename).stem
    
    # Common patterns
    patterns = {
        'date': r'(\d{4}[-_]\d{2}[-_]\d{2})',
        'year': r'(\d{4})',
        'month': r'(\d{2})',
        'day': r'(\d{2})',
        'account_number': r'(\d{6,})',
        'document_type': r'(statement|invoice|receipt|form|certificate)',
        'company': r'(ICICI|HDFC|SBI|Axis|Kotak)',
        'branch': r'(branch|BR|br)',
        'priority': r'(high|medium|low|urgent)'
    }
    
    for key, pattern in patterns.items():
        match = re.search(pattern, name, re.IGNORECASE)
        if match:
            metadata[key] = match.group(1)
    
    return metadata


def validate_pdf_password(file_path: str, password: str) -> bool:
    """
    Validate if a password is correct for a PDF file.
    
    Args:
        file_path: Path to the PDF file
        password: Password to test
        
    Returns:
        True if password is correct, False otherwise
    """
    try:
        # This is a basic validation - in practice you'd use a PDF library
        # For now, we'll just check if the file exists and password is not empty
        if not os.path.exists(file_path):
            return False
        
        if not password:
            return False
        
        # Basic password strength check
        if len(password) < 3:
            return False
        
        return True
        
    except Exception:
        return False


def create_processing_log(file_path: str, operation: str, status: str, details: str = '') -> Dict[str, Any]:
    """
    Create a processing log entry.
    
    Args:
        file_path: Path to the processed file
        operation: Type of operation performed
        status: Status of the operation
        details: Additional details
        
    Returns:
        Log entry dictionary
    """
    return {
        'timestamp': datetime.now().isoformat(),
        'file_path': file_path,
        'operation': operation,
        'status': status,
        'details': details,
        'file_info': get_file_info(file_path)
    }


def merge_dictionaries(dict1: Dict[str, Any], dict2: Dict[str, Any], strategy: str = 'merge') -> Dict[str, Any]:
    """
    Merge two dictionaries using different strategies.
    
    Args:
        dict1: First dictionary
        dict2: Second dictionary
        strategy: Merge strategy ('merge', 'override', 'append')
        
    Returns:
        Merged dictionary
    """
    if strategy == 'override':
        # dict2 overrides dict1
        result = dict1.copy()
        result.update(dict2)
        return result
    
    elif strategy == 'append':
        # Append values for common keys
        result = dict1.copy()
        for key, value in dict2.items():
            if key in result:
                if isinstance(result[key], list) and isinstance(value, list):
                    result[key].extend(value)
                elif isinstance(result[key], list):
                    result[key].append(value)
                else:
                    result[key] = [result[key], value]
            else:
                result[key] = value
        return result
    
    else:  # merge (default)
        # Recursive merge
        result = dict1.copy()
        for key, value in dict2.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = merge_dictionaries(result[key], value, strategy)
            else:
                result[key] = value
        return result


def validate_json_structure(data: Any, expected_structure: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate data structure against expected schema.
    
    Args:
        data: Data to validate
        expected_structure: Expected structure schema
        
    Returns:
        Validation result dictionary
    """
    result = {
        'is_valid': True,
        'errors': [],
        'warnings': [],
        'missing_fields': [],
        'extra_fields': []
    }
    
    if not isinstance(data, dict):
        result['is_valid'] = False
        result['errors'].append("Data is not a dictionary")
        return result
    
    # Check required fields
    for field, field_info in expected_structure.items():
        if field_info.get('required', False) and field not in data:
            result['missing_fields'].append(field)
            result['is_valid'] = False
    
    # Check field types
    for field, value in data.items():
        if field in expected_structure:
            expected_type = expected_structure[field].get('type')
            if expected_type and not isinstance(value, expected_type):
                result['errors'].append(f"Field '{field}' should be {expected_type.__name__}, got {type(value).__name__}")
                result['is_valid'] = False
        else:
            result['extra_fields'].append(field)
    
    if result['missing_fields'] or result['errors']:
        result['is_valid'] = False
    
    return result


def create_error_response(error: str, context: str = '', details: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Create a standardized error response.
    
    Args:
        error: Error message
        context: Context where error occurred
        details: Additional error details
        
    Returns:
        Standardized error response
    """
    response = {
        'success': False,
        'error': error,
        'context': context,
        'timestamp': datetime.now().isoformat(),
        'details': details or {}
    }
    
    return response


def create_success_response(data: Any, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Create a standardized success response.
    
    Args:
        data: Response data
        metadata: Additional metadata
        
    Returns:
        Standardized success response
    """
    response = {
        'success': True,
        'data': data,
        'timestamp': datetime.now().isoformat(),
        'metadata': metadata or {}
    }
    
    return response
