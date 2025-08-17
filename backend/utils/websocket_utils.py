"""
WebSocket utility functions for real-time communication.
"""

import json
import logging
from typing import Dict, Any, Optional
from fastapi import WebSocket
from datetime import datetime

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages WebSocket connections and message broadcasting."""
    
    def __init__(self):
        self.connections: Dict[str, WebSocket] = {}
    
    async def add_connection(self, job_id: str, websocket: WebSocket):
        """Add a new WebSocket connection."""
        # Clean up any existing connection for this job_id
        if job_id in self.connections:
            try:
                old_websocket = self.connections[job_id]
                await old_websocket.close()
                logger.info(f"Closed existing WebSocket connection for job {job_id}")
            except Exception as e:
                logger.warning(f"Failed to close existing connection for job {job_id}: {e}")
        
        # Store the new connection
        self.connections[job_id] = websocket
        logger.info(f"WebSocket connection established for job {job_id}")
    
    async def remove_connection(self, job_id: str):
        """Remove a WebSocket connection."""
        if job_id in self.connections:
            try:
                await self.connections[job_id].close()
                del self.connections[job_id]
                logger.info(f"WebSocket connection removed for job {job_id}")
            except Exception as e:
                logger.warning(f"Failed to remove WebSocket connection for job {job_id}: {e}")
    
    async def send_message(self, job_id: str, message: Dict[str, Any]):
        """Send a message to a specific job's WebSocket connection."""
        if job_id in self.connections:
            try:
                websocket = self.connections[job_id]
                await websocket.send_text(json.dumps(message))
                return True
            except Exception as e:
                logger.error(f"Failed to send message to job {job_id}: {e}")
                await self.remove_connection(job_id)
                return False
        return False
    
    async def broadcast_message(self, message: Dict[str, Any]):
        """Broadcast a message to all connected WebSockets."""
        disconnected_jobs = []
        
        for job_id, websocket in self.connections.items():
            try:
                await websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Failed to broadcast message to job {job_id}: {e}")
                disconnected_jobs.append(job_id)
        
        # Remove disconnected connections
        for job_id in disconnected_jobs:
            await self.remove_connection(job_id)
    
    def get_connection_count(self) -> int:
        """Get the total number of active connections."""
        return len(self.connections)
    
    def get_active_jobs(self) -> list:
        """Get list of job IDs with active connections."""
        return list(self.connections.keys())


# Global WebSocket manager instance
websocket_manager = WebSocketManager()


async def send_log_update(job_id: str, log_level: str, message: str, data: Optional[Dict] = None):
    """Send a log update via WebSocket."""
    log_message = {
        "type": "log",
        "job_id": job_id,
        "level": log_level,
        "message": message,
        "timestamp": datetime.now().isoformat()
    }
    
    if data:
        log_message["data"] = data
    
    await websocket_manager.send_message(job_id, log_message)
    
    # Also log to console
    log_func = getattr(logger, log_level.lower(), logger.info)
    log_func(f"Job {job_id}: {message}")


async def send_progress_update(job_id: str, update_data: Dict[str, Any]):
    """Send a progress update via WebSocket."""
    progress_message = {
        "type": "progress",
        "job_id": job_id,
        "timestamp": datetime.now().isoformat(),
        **update_data
    }
    
    await websocket_manager.send_message(job_id, progress_message)
    
    # Log progress update
    logger.info(f"Progress update for job {job_id}: {update_data.get('progress', 0)}% - {update_data.get('step', 'Unknown step')}")


async def send_chunk_update(job_id: str, chunk_number: int, chunk_type: str, status: str, extracted_data: Optional[Dict] = None):
    """Send a chunk processing update via WebSocket."""
    chunk_message = {
        "type": "chunk_update",
        "job_id": job_id,
        "chunk_number": chunk_number,
        "chunk_type": chunk_type,
        "status": status,
        "timestamp": datetime.now().isoformat()
    }
    
    if extracted_data:
        chunk_message["extracted_data"] = extracted_data
    
    await websocket_manager.send_message(job_id, chunk_message)
    
    # Log chunk update
    logger.info(f"Chunk update for job {job_id}: Chunk {chunk_number} ({chunk_type}) - {status}")


async def send_error_update(job_id: str, error_message: str, error_details: Optional[Dict] = None):
    """Send an error update via WebSocket."""
    error_message_data = {
        "type": "error",
        "job_id": job_id,
        "error": error_message,
        "timestamp": datetime.now().isoformat()
    }
    
    if error_details:
        error_message_data["details"] = error_details
    
    await websocket_manager.send_message(job_id, error_message_data)
    
    # Log error
    logger.error(f"Error for job {job_id}: {error_message}")


async def send_completion_update(job_id: str, result: Dict[str, Any]):
    """Send a completion update via WebSocket."""
    completion_message = {
        "type": "completion",
        "job_id": job_id,
        "result": result,
        "timestamp": datetime.now().isoformat()
    }
    
    await websocket_manager.send_message(job_id, completion_message)
    
    # Log completion
    logger.info(f"Job {job_id} completed successfully")


async def send_connection_confirmation(job_id: str):
    """Send initial connection confirmation."""
    confirmation_message = {
        "type": "connected",
        "job_id": job_id,
        "message": "WebSocket connection established",
        "timestamp": datetime.now().isoformat()
    }
    
    await websocket_manager.send_message(job_id, confirmation_message)
