"""
Job-related data models for the PDF Processing API.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class ProcessingJob(BaseModel):
    """Model for a PDF processing job."""
    id: str = Field(..., description="Unique job identifier")
    file_path: str = Field(..., description="Path to the uploaded PDF file")
    password: Optional[str] = Field(None, description="Password for encrypted PDFs")
    status: str = Field("pending", description="Current job status")
    progress: int = Field(0, description="Processing progress (0-100)")
    current_step: str = Field("", description="Current processing step")
    created_at: str = Field(..., description="Job creation timestamp")
    completed_at: Optional[str] = Field(None, description="Job completion timestamp")
    result: Optional[Dict[str, Any]] = Field(None, description="Processing result")
    error: Optional[str] = Field(None, description="Error message if failed")
    chunks: Optional[List[Dict[str, Any]]] = Field(None, description="Processing chunks")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class JobStatus(BaseModel):
    """Model for job status response."""
    job_id: str = Field(..., description="Job identifier")
    status: str = Field(..., description="Current job status")
    progress: int = Field(..., description="Processing progress (0-100)")
    current_step: str = Field(..., description="Current processing step")
    created_at: datetime = Field(..., description="Job creation timestamp")
    completed_at: Optional[datetime] = Field(None, description="Job completion timestamp")


class JobResult(BaseModel):
    """Model for job result response."""
    job_id: str = Field(..., description="Job identifier")
    status: str = Field(..., description="Job status")
    result: Optional[Dict[str, Any]] = Field(None, description="Processing result")
    error: Optional[str] = Field(None, description="Error message if failed")
    created_at: datetime = Field(..., description="Job creation timestamp")
    completed_at: Optional[datetime] = Field(None, description="Job completion timestamp")


class JobList(BaseModel):
    """Model for job list response."""
    jobs: List[JobStatus] = Field(..., description="List of job statuses")
    total: int = Field(..., description="Total number of jobs")


class HealthResponse(BaseModel):
    """Model for health check response."""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(..., description="Health check timestamp")
    version: str = Field(..., description="API version")
    agent_available: bool = Field(..., description="Whether DataFin financial statement processing agent is available")


class WebSocketMessage(BaseModel):
    """Model for WebSocket messages."""
    type: str = Field(..., description="Message type")
    job_id: str = Field(..., description="Job identifier")
    message: str = Field(..., description="Message content")
    data: Optional[Dict[str, Any]] = Field(None, description="Additional data")


class ProgressUpdate(BaseModel):
    """Model for progress updates."""
    job_id: str = Field(..., description="Job identifier")
    progress: int = Field(..., description="Progress percentage")
    step: str = Field(..., description="Current step")
    message: str = Field(..., description="Status message")
    data: Optional[Dict[str, Any]] = Field(None, description="Additional data")


class ChunkUpdate(BaseModel):
    """Model for chunk processing updates."""
    job_id: str = Field(..., description="Job identifier")
    chunk_number: int = Field(..., description="Chunk number")
    chunk_type: str = Field(..., description="Type of chunk (text/table)")
    status: str = Field(..., description="Processing status")
    extracted_data: Optional[Dict[str, Any]] = Field(None, description="Extracted data from chunk")
    progress: Optional[int] = Field(None, description="Chunk-specific progress")
