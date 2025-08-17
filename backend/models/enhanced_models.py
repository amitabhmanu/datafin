"""
Enhanced DataFin data models for client management, folder management, and batch processing.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from uuid import uuid4


class Client(BaseModel):
    """Model for client management."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique client identifier")
    name: str = Field(..., description="Client name")
    gstin: Optional[str] = Field(None, description="GSTIN number")
    pan: Optional[str] = Field(None, description="PAN number")
    address: Optional[str] = Field(None, description="Client address")
    contact_info: Optional[Dict[str, str]] = Field(default_factory=dict, description="Contact information")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Client creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    source_document_id: Optional[str] = Field(None, description="Document used to create client")
    extracted_metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional extracted metadata")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Folder(BaseModel):
    """Model for folder management."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique folder identifier")
    name: str = Field(..., description="Folder name")
    client_id: str = Field(..., description="Associated client ID")
    description: Optional[str] = Field(None, description="Folder description")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Folder creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    status: str = Field("active", description="Folder status (active/archived)")
    total_files: int = Field(0, description="Total number of files in folder")
    processed_files: int = Field(0, description="Number of processed files")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class File(BaseModel):
    """Model for file management."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique file identifier")
    filename: str = Field(..., description="Original filename")
    folder_id: str = Field(..., description="Associated folder ID")
    client_id: str = Field(..., description="Associated client ID")
    file_path: str = Field(..., description="Storage path")
    file_size: int = Field(..., description="File size in bytes")
    file_type: str = Field(..., description="File MIME type")
    is_password_protected: bool = Field(False, description="Password protection flag")
    password: Optional[str] = Field(None, description="File password if protected")
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow, description="Upload timestamp")
    processing_status: str = Field("pending", description="Processing status")
    extracted_data: Optional[Dict[str, Any]] = Field(None, description="Extracted data")
    chunks: List[Dict[str, Any]] = Field(default_factory=list, description="Document chunks")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    # Processing artifacts storage paths
    chunks_directory: Optional[str] = Field(None, description="Directory containing PDF chunks")
    extracted_data_directory: Optional[str] = Field(None, description="Directory containing extracted JSONs")
    consolidated_data_path: Optional[str] = Field(None, description="Path to final consolidated JSON")
    processing_logs: List[Dict[str, Any]] = Field(default_factory=list, description="Processing step logs")
    chunk_count: int = Field(0, description="Total number of chunks created")
    processing_started_at: Optional[datetime] = Field(None, description="Processing start timestamp")
    processing_completed_at: Optional[datetime] = Field(None, description="Processing completion timestamp")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class BatchJob(BaseModel):
    """Model for batch processing jobs."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique batch job identifier")
    folder_id: str = Field(..., description="Associated folder ID")
    client_id: str = Field(..., description="Associated client ID")
    status: str = Field("pending", description="Batch status")
    total_files: int = Field(..., description="Total files in batch")
    processed_files: int = Field(0, description="Processed files count")
    failed_files: int = Field(0, description="Failed files count")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Batch creation timestamp")
    started_at: Optional[datetime] = Field(None, description="Processing start timestamp")
    completed_at: Optional[datetime] = Field(None, description="Completion timestamp")
    agent_workflow: Dict[str, Any] = Field(default_factory=dict, description="LangGraph workflow data")
    logs: List[Dict[str, Any]] = Field(default_factory=list, description="Processing logs")
    errors: List[str] = Field(default_factory=list, description="Error messages")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ProcessingArtifact(BaseModel):
    """Model for processing artifacts (chunks, extracted data, etc.)."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique artifact identifier")
    file_id: str = Field(..., description="Associated file ID")
    artifact_type: str = Field(..., description="Type: chunk, extracted_data, consolidated")
    file_path: str = Field(..., description="Storage path to the artifact")
    file_size: int = Field(..., description="Artifact file size in bytes")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Artifact metadata")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    processing_step: str = Field(..., description="Processing step that created this artifact")
    chunk_index: Optional[int] = Field(None, description="Chunk index if this is a chunk artifact")
    extraction_confidence: Optional[float] = Field(None, description="Data extraction confidence score")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ProcessingStep(BaseModel):
    """Model for tracking individual processing steps."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique step identifier")
    file_id: str = Field(..., description="Associated file ID")
    step_name: str = Field(..., description="Processing step name")
    step_order: int = Field(..., description="Step execution order")
    status: str = Field("pending", description="Step status: pending, running, completed, failed")
    started_at: Optional[datetime] = Field(None, description="Step start timestamp")
    completed_at: Optional[datetime] = Field(None, description="Step completion timestamp")
    duration_seconds: Optional[float] = Field(None, description="Step execution duration")
    input_artifacts: List[str] = Field(default_factory=list, description="Input artifact IDs")
    output_artifacts: List[str] = Field(default_factory=list, description="Output artifact IDs")
    logs: List[str] = Field(default_factory=list, description="Step execution logs")
    error_message: Optional[str] = Field(None, description="Error message if step failed")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AgentWorkflow(BaseModel):
    """Model for DataFin agent workflow tracking."""
    id: str = Field(default_factory=lambda: str(uuid4()), description="Unique workflow identifier")
    batch_id: str = Field(..., description="Associated batch ID")
    workflow_id: str = Field(..., description="LangGraph workflow identifier")
    nodes: List[Dict[str, Any]] = Field(..., description="Workflow nodes")
    edges: List[Dict[str, Any]] = Field(None, description="Workflow edges")
    current_node: Optional[str] = Field(None, description="Current processing node")
    node_statuses: Dict[str, Dict[str, Any]] = Field(default_factory=dict, description="Node statuses")
    execution_log: List[Dict[str, Any]] = Field(default_factory=list, description="Execution log")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Response models
class ClientList(BaseModel):
    """Response model for client list."""
    clients: List[Client] = Field(..., description="List of clients")
    total: int = Field(..., description="Total number of clients")


class FolderList(BaseModel):
    """Response model for folder list."""
    folders: List[Folder] = Field(..., description="List of folders")
    total: int = Field(..., description="Total number of folders")


class FileList(BaseModel):
    """Response model for file list."""
    files: List[File] = Field(..., description="List of files")
    total: int = Field(..., description="Total number of files")


class BatchList(BaseModel):
    """Response model for batch job list."""
    batches: List[BatchJob] = Field(..., description="List of batch jobs")
    total: int = Field(..., description="Total number of batch jobs")


class ClientCreateRequest(BaseModel):
    """Request model for creating a client."""
    name: str = Field(..., min_length=1, description="Client name")
    gstin: Optional[str] = Field(None, description="GSTIN number")
    pan: Optional[str] = Field(None, description="PAN number")
    address: Optional[str] = Field(None, description="Client address")
    contact_info: Optional[Dict[str, str]] = Field(default_factory=dict, description="Contact information")


class FolderCreateRequest(BaseModel):
    """Request model for creating a folder."""
    name: str = Field(..., description="Folder name")
    client_id: str = Field(..., description="Associated client ID")
    description: Optional[str] = Field(None, description="Folder description")


class BatchCreateRequest(BaseModel):
    """Request model for creating a batch job."""
    folder_id: str = Field(..., description="Associated folder ID")
    client_id: str = Field(..., description="Associated client ID")


class FileUploadRequest(BaseModel):
    """Request model for file upload."""
    folder_id: str = Field(..., description="Target folder ID")
    client_id: str = Field(..., description="Associated client ID")
    password: Optional[str] = Field(None, description="File password if protected")
