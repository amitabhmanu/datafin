"""
Logging service for handling both real-time and archival logging.
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime

from .database_service import DatabaseService
from ..utils.websocket_utils import send_log_update

logger = logging.getLogger(__name__)


class LoggingService:
    """Service for managing processing logs with real-time broadcasting."""
    
    def __init__(self):
        self.db_service = DatabaseService()
    
    async def log_and_broadcast(
        self, 
        job_id: str, 
        file_id: str, 
        level: str, 
        message: str, 
        step: str = None,
        chunk_index: int = None,
        metadata: dict = None
    ):
        """
        Log to database AND broadcast via WebSocket for real-time updates.
        
        Args:
            job_id: Unique job identifier
            file_id: Associated file identifier
            level: Log level (INFO, WARNING, ERROR, SUCCESS)
            message: Log message
            step: Processing step (chunking, extraction, consolidation, etc.)
            chunk_index: Chunk index for chunk-specific logs
            metadata: Additional structured data
        """
        try:
            # 1. Store in database
            log_id = self.db_service.store_processing_log(
                job_id, file_id, level, message, step, chunk_index, metadata
            )
            
            # 2. Broadcast via WebSocket for real-time updates
            await send_log_update(job_id, level, message, {
                "log_id": log_id,
                "file_id": file_id,
                "step": step,
                "chunk_index": chunk_index,
                "metadata": metadata,
                "timestamp": datetime.now().isoformat()
            })
            
            # 3. Also log to console for debugging
            log_func = getattr(logger, level.lower(), logger.info)
            log_func(f"Job {job_id} [{step or 'general'}]: {message}")
            
        except Exception as e:
            logger.error(f"Failed to log and broadcast: {e}")
            # Fallback to console logging only
            log_func = getattr(logger, level.lower(), logger.info)
            log_func(f"Job {job_id} [{step or 'general'}]: {message}")
    
    def get_file_logs(self, file_id: str, limit: int = 1000) -> list:
        """Retrieve archived logs for a file."""
        try:
            return self.db_service.get_file_processing_logs(file_id, limit)
        except Exception as e:
            logger.error(f"Failed to get file logs: {e}")
            return []
    
    def get_job_logs(self, job_id: str) -> list:
        """Retrieve logs for a specific job."""
        try:
            return self.db_service.get_job_processing_logs(job_id)
        except Exception as e:
            logger.error(f"Failed to get job logs: {e}")
            return []
    
    def cleanup_old_logs(self, days_to_keep: int = 90) -> int:
        """Clean up logs older than specified days."""
        try:
            return self.db_service.delete_old_logs(days_to_keep)
        except Exception as e:
            logger.error(f"Failed to cleanup old logs: {e}")
            return 0


# Global instance
logging_service = LoggingService()
