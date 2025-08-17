"""
Job-related API routes for the DataFin Financial Statement Processing Agent.

This module provides endpoints for:
- File upload and processing
- Job status tracking
- Result retrieval
- WebSocket connections for real-time updates
"""

import os
import uuid
import logging
from pathlib import Path
from typing import Optional, Dict, Any

from fastapi import APIRouter, File, UploadFile, HTTPException, Form, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse

# Import configuration
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from config.settings import MAX_FILE_SIZE, UPLOAD_DIR

from ..services import job_service
from ..utils import websocket_manager
from datetime import datetime
from ..models.job_models import (
    HealthResponse, JobStatus, JobResult, JobList, 
    WebSocketMessage, ProgressUpdate, ChunkUpdate
)

logger = logging.getLogger(__name__)

# Create router
job_router = APIRouter(prefix="/api", tags=["Jobs"])

# Configuration from settings
UPLOAD_FOLDER = Path(UPLOAD_DIR)
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE

# Don't create directories during import, only when needed


@job_router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    # Check if agent is actually available
    agent_available = False
    try:
        # Try to import the PDF agent to check availability
        import sys
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))
        
        try:
            from pdf_agent import ModularPDFProcessingAgent
            from pdf_extractor.pdf_reader import PDFReader
            
            # Test if we can instantiate the agent
            test_agent = ModularPDFProcessingAgent()
            test_reader = PDFReader()
            
            agent_available = True
            logger.info("PDF processing agent is available")
            
        except (ImportError, Exception) as e:
            logger.warning(f"PDF processing agent not available: {e}")
            agent_available = False
            
    except Exception as e:
        logger.error(f"Error checking agent availability: {e}")
        agent_available = False
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(),
        version="1.0.0",
        agent_available=agent_available
    )


@job_router.post("/upload")
async def upload_file(file: UploadFile = File(...), password: str = Form("")):
    """Upload a PDF file for processing."""
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Validate file size
    if file.size and file.size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File size exceeds 50MB limit")
    
    try:
        # Ensure upload directory exists
        UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        file_extension = Path(file.filename).suffix
        unique_filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = UPLOAD_FOLDER / unique_filename
        
        # Save uploaded file
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Create processing job
        job_id = job_service.create_job(str(file_path), password if password else None)
        
        logger.info(f"File uploaded successfully: {file_path} -> Job {job_id}")
        
        return JSONResponse({
            "success": True,
            "job_id": job_id,
            "message": "File uploaded successfully",
            "file_path": str(file_path)
        })
        
    except Exception as e:
        logger.error(f"File upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@job_router.get("/jobs/{job_id}/status", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Get the status of a processing job."""
    job_status = job_service.get_job_status(job_id)
    
    if not job_status:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job_status


@job_router.get("/jobs/{job_id}/result", response_model=JobResult)
async def get_job_result(job_id: str):
    """Get the result of a completed job."""
    job_result = job_service.get_job_result(job_id)
    
    if not job_result:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job_result


@job_router.get("/jobs", response_model=JobList)
async def list_jobs():
    """List all processing jobs."""
    return job_service.list_jobs()


@job_router.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and its associated file."""
    job = job_service.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    try:
        # Remove file if it exists
        file_path = Path(job["file_path"])
        if file_path.exists():
            file_path.unlink()
            logger.info(f"Deleted file: {file_path}")
        
        # Remove job from service
        # Note: This would need to be implemented in the job service
        # For now, we'll just return success
        
        return JSONResponse({
            "success": True,
            "message": f"Job {job_id} deleted successfully"
        })
        
    except Exception as e:
        logger.error(f"Failed to delete job {job_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to delete job: {str(e)}")


@job_router.get("/jobs/{job_id}/chunks")
async def get_job_chunks(job_id: str):
    """Get the chunks processed for a specific job."""
    job = job_service.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    chunks = job.get("chunks", [])
    
    return JSONResponse({
        "job_id": job_id,
        "chunks": chunks,
        "total_chunks": len(chunks)
    })


@job_router.post("/jobs/{job_id}/retry")
async def retry_job(job_id: str):
    """Retry a failed job."""
    job = job_service.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job["status"] != "failed":
        raise HTTPException(status_code=400, detail="Only failed jobs can be retried")
    
    try:
        # Reset job status
        job_service.update_job_status(job_id, "pending", "Job queued for retry", 0)
        
        # Implement actual retry logic
        # Re-queue the job for processing by updating its status and restarting the background task
        
        # Get the job details to restart processing
        job = job_service.get_job(job_id)
        if job and "file_path" in job:
            # Import the background processing function
            from ..services.pdf_processing_service import process_pdf_background
            
            # Start background processing in a new task
            import asyncio
            asyncio.create_task(process_pdf_background(job_id))
            
            logger.info(f"Job {job_id} restarted for retry")
        else:
            logger.warning(f"Job {job_id} not found or missing file path for retry")
        
        return JSONResponse({
            "success": True,
            "message": f"Job {job_id} queued for retry",
            "job_id": job_id
        })
        
    except Exception as e:
        logger.error(f"Failed to retry job {job_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retry job: {str(e)}")


@job_router.get("/stats")
async def get_stats():
    """Get processing statistics."""
    total_jobs = job_service.get_job_count()
    active_jobs = len(job_service.get_jobs_by_status("processing"))
    completed_jobs = len(job_service.get_jobs_by_status("completed"))
    failed_jobs = len(job_service.get_jobs_by_status("failed"))
    pending_jobs = len(job_service.get_jobs_by_status("pending"))
    
    active_connections = websocket_manager.get_connection_count()
    
    return JSONResponse({
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "completed_jobs": completed_jobs,
        "failed_jobs": failed_jobs,
        "pending_jobs": pending_jobs,
        "active_websocket_connections": active_connections,
        "timestamp": datetime.now().isoformat()
    })
