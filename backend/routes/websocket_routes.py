"""
WebSocket routes for real-time communication.
"""

import json
import logging
import asyncio
from typing import Optional

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from ..services.job_service import job_service
from ..utils.websocket_utils import websocket_manager, send_connection_confirmation
from ..services.pdf_processing_service import process_pdf_background

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    """WebSocket endpoint for real-time progress updates."""
    await websocket.accept()
    
    # Add connection to manager
    await websocket_manager.add_connection(job_id, websocket)
    
    try:
        # Send initial connection confirmation
        await send_connection_confirmation(job_id)
        
        # If this is a real job ID (not temp), start processing
        if not job_id.startswith('temp_') and job_service.get_job(job_id):
            logger.info(f"Starting PDF processing for real job {job_id}")
            
            # Update job status
            job_service.update_job_status(job_id, "processing", "Starting PDF processing...")
            
            # Ensure WebSocket connection is fully established before starting processing
            await asyncio.sleep(0.5)  # Small delay to ensure connection is ready
            
            # Start processing in background
            job = job_service.get_job(job_id)
            if job:
                asyncio.create_task(process_pdf_background(
                    job_id, 
                    job["file_path"], 
                    job.get("password", "")
                ))
        
        # Keep connection alive and handle incoming messages
        while True:
            try:
                # Wait for messages from client
                data = await websocket.receive_text()
                
                # Parse incoming message
                try:
                    message = json.loads(data)
                    message_type = message.get("type", "unknown")
                    
                    logger.info(f"Received WebSocket message from job {job_id}: {message_type}")
                    
                    # Handle different message types
                    if message_type == "ping":
                        # Respond to ping with pong
                        await websocket.send_text(json.dumps({
                            "type": "pong",
                            "job_id": job_id,
                            "timestamp": asyncio.get_event_loop().time()
                        }))
                    
                    elif message_type == "status_request":
                        # Send current job status
                        job = job_service.get_job(job_id)
                        if job:
                            await websocket.send_text(json.dumps({
                                "type": "status_response",
                                "job_id": job_id,
                                "status": job["status"],
                                "progress": job["progress"],
                                "current_step": job["current_step"],
                                "timestamp": asyncio.get_event_loop().time()
                            }))
                    
                    else:
                        logger.info(f"Unknown message type: {message_type}")
                
                except json.JSONDecodeError:
                    logger.warning(f"Invalid JSON received from job {job_id}: {data}")
                
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected for job {job_id}")
                break
            
            except Exception as e:
                logger.error(f"Error handling WebSocket message for job {job_id}: {e}")
                break
    
    except Exception as e:
        logger.error(f"WebSocket error for job {job_id}: {e}")
    
    finally:
        # Clean up connection
        await websocket_manager.remove_connection(job_id)
        logger.info(f"WebSocket connection closed for job {job_id}")
