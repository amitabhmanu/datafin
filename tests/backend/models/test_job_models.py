"""
Tests for job models in the DataFin application.
"""

import pytest
from datetime import datetime
from pydantic import ValidationError
from backend.models.job_models import (
    ProcessingJob, JobStatus, JobResult, JobList, 
    HealthResponse, WebSocketMessage, ProgressUpdate, ChunkUpdate
)


class TestProcessingJob:
    """Test cases for ProcessingJob model."""

    def test_processing_job_creation_with_minimal_data(self):
        """Test processing job creation with only required fields."""
        job = ProcessingJob(
            id="job123",
            file_path="/path/to/file.pdf",
            created_at="2024-01-01T00:00:00"
        )
        
        assert job.id == "job123"
        assert job.file_path == "/path/to/file.pdf"
        assert job.created_at == "2024-01-01T00:00:00"
        assert job.status == "pending"
        assert job.progress == 0
        assert job.current_step == ""

    def test_processing_job_creation_with_all_fields(self):
        """Test processing job creation with all fields populated."""
        job_data = {
            "id": "job123",
            "file_path": "/path/to/file.pdf",
            "password": "secret123",
            "status": "completed",
            "progress": 100,
            "current_step": "finalization",
            "created_at": "2024-01-01T00:00:00",
            "completed_at": "2024-01-01T01:00:00",
            "result": {"extracted_data": "sample data"},
            "error": None,
            "chunks": [{"chunk_id": "chunk1", "data": "sample"}],
            "metadata": {"file_size": 1024, "pages": 5}
        }
        job = ProcessingJob(**job_data)
        
        assert job.id == "job123"
        assert job.password == "secret123"
        assert job.status == "completed"
        assert job.progress == 100
        assert job.current_step == "finalization"
        assert job.completed_at == "2024-01-01T01:00:00"
        assert job.result["extracted_data"] == "sample data"
        assert job.chunks[0]["chunk_id"] == "chunk1"
        assert job.metadata["file_size"] == 1024

    def test_processing_job_default_values(self):
        """Test processing job default values."""
        job = ProcessingJob(
            id="job123",
            file_path="/path/to/file.pdf",
            created_at="2024-01-01T00:00:00"
        )
        
        assert job.status == "pending"
        assert job.progress == 0
        assert job.current_step == ""
        assert job.password is None
        assert job.completed_at is None
        assert job.result is None
        assert job.error is None
        assert job.chunks is None
        assert job.metadata is None

    def test_processing_job_validation(self):
        """Test processing job validation rules."""
        # Should not raise validation error
        job = ProcessingJob(
            id="job123",
            file_path="/path/to/file.pdf",
            created_at="2024-01-01T00:00:00"
        )
        assert job is not None

    def test_processing_job_serialization(self):
        """Test processing job serialization."""
        job = ProcessingJob(
            id="job123",
            file_path="/path/to/file.pdf",
            created_at="2024-01-01T00:00:00",
            password="secret123",
            status="processing"
        )
        
        job_dict = job.dict()
        assert job_dict["id"] == "job123"
        assert job_dict["file_path"] == "/path/to/file.pdf"
        assert job_dict["password"] == "secret123"
        assert job_dict["status"] == "processing"


class TestJobStatus:
    """Test cases for JobStatus model."""

    def test_job_status_creation_with_minimal_data(self):
        """Test job status creation with only required fields."""
        status = JobStatus(
            job_id="job123",
            status="processing",
            progress=50,
            current_step="extraction",
            created_at=datetime(2024, 1, 1)
        )
        
        assert status.job_id == "job123"
        assert status.status == "processing"
        assert status.progress == 50
        assert status.current_step == "extraction"
        assert status.created_at == datetime(2024, 1, 1)

    def test_job_status_creation_with_all_fields(self):
        """Test job status creation with all fields populated."""
        status_data = {
            "job_id": "job123",
            "status": "completed",
            "progress": 100,
            "current_step": "finalization",
            "created_at": datetime(2024, 1, 1),
            "completed_at": datetime(2024, 1, 1, 1, 0)
        }
        status = JobStatus(**status_data)
        
        assert status.job_id == "job123"
        assert status.status == "completed"
        assert status.progress == 100
        assert status.current_step == "finalization"
        assert status.completed_at == datetime(2024, 1, 1, 1, 0)

    def test_job_status_optional_fields(self):
        """Test job status optional fields."""
        status = JobStatus(
            job_id="job123",
            status="processing",
            progress=50,
            current_step="extraction",
            created_at=datetime(2024, 1, 1)
        )
        
        assert status.completed_at is None

    def test_job_status_serialization(self):
        """Test job status serialization."""
        status = JobStatus(
            job_id="job123",
            status="processing",
            progress=50,
            current_step="extraction",
            created_at=datetime(2024, 1, 1)
        )
        
        status_dict = status.dict()
        assert status_dict["job_id"] == "job123"
        assert status_dict["status"] == "processing"
        assert status_dict["progress"] == 50


class TestJobResult:
    """Test cases for JobResult model."""

    def test_job_result_creation_with_minimal_data(self):
        """Test job result creation with only required fields."""
        result = JobResult(
            job_id="job123",
            status="completed",
            created_at=datetime(2024, 1, 1)
        )
        
        assert result.job_id == "job123"
        assert result.status == "completed"
        assert result.created_at == datetime(2024, 1, 1)
        assert result.result is None
        assert result.error is None

    def test_job_result_creation_with_all_fields(self):
        """Test job result creation with all fields populated."""
        result_data = {
            "job_id": "job123",
            "status": "completed",
            "result": {"extracted_data": "sample data", "confidence": 0.95},
            "error": None,
            "created_at": datetime(2024, 1, 1),
            "completed_at": datetime(2024, 1, 1, 1, 0)
        }
        result = JobResult(**result_data)
        
        assert result.job_id == "job123"
        assert result.status == "completed"
        assert result.result["extracted_data"] == "sample data"
        assert result.result["confidence"] == 0.95
        assert result.error is None
        assert result.completed_at == datetime(2024, 1, 1, 1, 0)

    def test_job_result_with_error(self):
        """Test job result creation with error."""
        result = JobResult(
            job_id="job123",
            status="failed",
            error="Processing failed due to invalid file format",
            created_at=datetime(2024, 1, 1)
        )
        
        assert result.job_id == "job123"
        assert result.status == "failed"
        assert result.error == "Processing failed due to invalid file format"
        assert result.result is None

    def test_job_result_serialization(self):
        """Test job result serialization."""
        result = JobResult(
            job_id="job123",
            status="completed",
            result={"data": "sample"},
            created_at=datetime(2024, 1, 1)
        )
        
        result_dict = result.dict()
        assert result_dict["job_id"] == "job123"
        assert result_dict["status"] == "completed"
        assert result_dict["result"]["data"] == "sample"


class TestJobList:
    """Test cases for JobList model."""

    def test_job_list_creation(self):
        """Test job list creation."""
        job_statuses = [
            JobStatus(
                job_id="job1",
                status="completed",
                progress=100,
                current_step="finalization",
                created_at=datetime(2024, 1, 1)
            ),
            JobStatus(
                job_id="job2",
                status="processing",
                progress=50,
                current_step="extraction",
                created_at=datetime(2024, 1, 1)
            )
        ]
        
        job_list = JobList(jobs=job_statuses, total=2)
        
        assert len(job_list.jobs) == 2
        assert job_list.total == 2
        assert job_list.jobs[0].job_id == "job1"
        assert job_list.jobs[1].job_id == "job2"

    def test_job_list_empty(self):
        """Test job list creation with empty jobs."""
        job_list = JobList(jobs=[], total=0)
        
        assert len(job_list.jobs) == 0
        assert job_list.total == 0

    def test_job_list_serialization(self):
        """Test job list serialization."""
        job_statuses = [
            JobStatus(
                job_id="job1",
                status="completed",
                progress=100,
                current_step="finalization",
                created_at=datetime(2024, 1, 1)
            )
        ]
        
        job_list = JobList(jobs=job_statuses, total=1)
        job_list_dict = job_list.dict()
        
        assert job_list_dict["total"] == 1
        assert len(job_list_dict["jobs"]) == 1
        assert job_list_dict["jobs"][0]["job_id"] == "job1"


class TestHealthResponse:
    """Test cases for HealthResponse model."""

    def test_health_response_creation(self):
        """Test health response creation."""
        health = HealthResponse(
            status="healthy",
            timestamp=datetime(2024, 1, 1),
            version="1.0.0",
            agent_available=True
        )
        
        assert health.status == "healthy"
        assert health.timestamp == datetime(2024, 1, 1)
        assert health.version == "1.0.0"
        assert health.agent_available is True

    def test_health_response_unhealthy(self):
        """Test health response for unhealthy status."""
        health = HealthResponse(
            status="unhealthy",
            timestamp=datetime(2024, 1, 1),
            version="1.0.0",
            agent_available=False
        )
        
        assert health.status == "unhealthy"
        assert health.agent_available is False

    def test_health_response_serialization(self):
        """Test health response serialization."""
        health = HealthResponse(
            status="healthy",
            timestamp=datetime(2024, 1, 1),
            version="1.0.0",
            agent_available=True
        )
        
        health_dict = health.dict()
        assert health_dict["status"] == "healthy"
        assert health_dict["version"] == "1.0.0"
        assert health_dict["agent_available"] is True


class TestWebSocketMessage:
    """Test cases for WebSocketMessage model."""

    def test_websocket_message_creation_with_minimal_data(self):
        """Test WebSocket message creation with only required fields."""
        message = WebSocketMessage(
            type="progress",
            job_id="job123",
            message="Processing started"
        )
        
        assert message.type == "progress"
        assert message.job_id == "job123"
        assert message.message == "Processing started"
        assert message.data is None

    def test_websocket_message_creation_with_all_fields(self):
        """Test WebSocket message creation with all fields populated."""
        message_data = {
            "type": "progress",
            "job_id": "job123",
            "message": "Processing completed",
            "data": {"progress": 100, "step": "finalization"}
        }
        message = WebSocketMessage(**message_data)
        
        assert message.type == "progress"
        assert message.job_id == "job123"
        assert message.message == "Processing completed"
        assert message.data["progress"] == 100
        assert message.data["step"] == "finalization"

    def test_websocket_message_types(self):
        """Test different WebSocket message types."""
        message_types = ["progress", "error", "complete", "status"]
        
        for msg_type in message_types:
            message = WebSocketMessage(
                type=msg_type,
                job_id="job123",
                message=f"Message of type {msg_type}"
            )
            assert message.type == msg_type

    def test_websocket_message_serialization(self):
        """Test WebSocket message serialization."""
        message = WebSocketMessage(
            type="progress",
            job_id="job123",
            message="Processing started",
            data={"step": "initialization"}
        )
        
        message_dict = message.dict()
        assert message_dict["type"] == "progress"
        assert message_dict["job_id"] == "job123"
        assert message_dict["data"]["step"] == "initialization"


class TestProgressUpdate:
    """Test cases for ProgressUpdate model."""

    def test_progress_update_creation_with_minimal_data(self):
        """Test progress update creation with only required fields."""
        update = ProgressUpdate(
            job_id="job123",
            progress=50,
            step="extraction",
            message="Processing page 5 of 10"
        )
        
        assert update.job_id == "job123"
        assert update.progress == 50
        assert update.step == "extraction"
        assert update.message == "Processing page 5 of 10"
        assert update.data is None

    def test_progress_update_creation_with_all_fields(self):
        """Test progress update creation with all fields populated."""
        update_data = {
            "job_id": "job123",
            "progress": 75,
            "step": "validation",
            "message": "Validating extracted data",
            "data": {"pages_processed": 7, "total_pages": 10}
        }
        update = ProgressUpdate(**update_data)
        
        assert update.job_id == "job123"
        assert update.progress == 75
        assert update.step == "validation"
        assert update.message == "Validating extracted data"
        assert update.data["pages_processed"] == 7
        assert update.data["total_pages"] == 10

    def test_progress_update_progress_range(self):
        """Test progress update with different progress values."""
        progress_values = [0, 25, 50, 75, 100]
        
        for progress in progress_values:
            update = ProgressUpdate(
                job_id="job123",
                progress=progress,
                step="processing",
                message=f"Progress: {progress}%"
            )
            assert update.progress == progress

    def test_progress_update_serialization(self):
        """Test progress update serialization."""
        update = ProgressUpdate(
            job_id="job123",
            progress=50,
            step="extraction",
            message="Processing page 5 of 10",
            data={"current_page": 5}
        )
        
        update_dict = update.dict()
        assert update_dict["job_id"] == "job123"
        assert update_dict["progress"] == 50
        assert update_dict["data"]["current_page"] == 5


class TestChunkUpdate:
    """Test cases for ChunkUpdate model."""

    def test_chunk_update_creation_with_minimal_data(self):
        """Test chunk update creation with only required fields."""
        update = ChunkUpdate(
            job_id="job123",
            chunk_number=1,
            chunk_type="text",
            status="processing"
        )
        
        assert update.job_id == "job123"
        assert update.chunk_number == 1
        assert update.chunk_type == "text"
        assert update.status == "processing"
        assert update.extracted_data is None
        assert update.progress is None

    def test_chunk_update_creation_with_all_fields(self):
        """Test chunk update creation with all fields populated."""
        update_data = {
            "job_id": "job123",
            "chunk_number": 2,
            "chunk_type": "table",
            "status": "completed",
            "extracted_data": {"table_data": "sample table", "rows": 5},
            "progress": 100
        }
        update = ChunkUpdate(**update_data)
        
        assert update.job_id == "job123"
        assert update.chunk_number == 2
        assert update.chunk_type == "table"
        assert update.status == "completed"
        assert update.extracted_data["table_data"] == "sample table"
        assert update.extracted_data["rows"] == 5
        assert update.progress == 100

    def test_chunk_update_chunk_types(self):
        """Test chunk update with different chunk types."""
        chunk_types = ["text", "table", "image", "chart"]
        
        for chunk_type in chunk_types:
            update = ChunkUpdate(
                job_id="job123",
                chunk_number=1,
                chunk_type=chunk_type,
                status="processing"
            )
            assert update.chunk_type == chunk_type

    def test_chunk_update_statuses(self):
        """Test chunk update with different statuses."""
        statuses = ["pending", "processing", "completed", "failed"]
        
        for status in statuses:
            update = ChunkUpdate(
                job_id="job123",
                chunk_number=1,
                chunk_type="text",
                status=status
            )
            assert update.status == status

    def test_chunk_update_serialization(self):
        """Test chunk update serialization."""
        update = ChunkUpdate(
            job_id="job123",
            chunk_number=1,
            chunk_type="text",
            status="completed",
            extracted_data={"text": "sample text"},
            progress=100
        )
        
        update_dict = update.dict()
        assert update_dict["job_id"] == "job123"
        assert update_dict["chunk_number"] == 1
        assert update_dict["chunk_type"] == "text"
        assert update_dict["status"] == "completed"
        assert update_dict["extracted_data"]["text"] == "sample text"
        assert update_dict["progress"] == 100


class TestModelIntegration:
    """Test cases for model integration and relationships."""

    def test_job_status_result_relationship(self):
        """Test that job status and result can be related via job_id."""
        status = JobStatus(
            job_id="job123",
            status="completed",
            progress=100,
            current_step="finalization",
            created_at=datetime(2024, 1, 1)
        )
        
        result = JobResult(
            job_id="job123",
            status="completed",
            result={"data": "sample"},
            created_at=datetime(2024, 1, 1)
        )
        
        assert status.job_id == result.job_id

    def test_progress_chunk_update_relationship(self):
        """Test that progress and chunk updates can be related via job_id."""
        progress = ProgressUpdate(
            job_id="job123",
            progress=50,
            step="chunk_processing",
            message="Processing chunks"
        )
        
        chunk_update = ChunkUpdate(
            job_id="job123",
            chunk_number=1,
            chunk_type="text",
            status="processing"
        )
        
        assert progress.job_id == chunk_update.job_id

    def test_model_validation_errors(self):
        """Test that validation errors are raised for invalid data."""
        with pytest.raises(ValidationError):
            # Missing required field
            ProcessingJob()
        
        with pytest.raises(ValidationError):
            # Missing required field
            JobStatus()
        
        with pytest.raises(ValidationError):
            # Missing required field
            WebSocketMessage()

    def test_model_field_types(self):
        """Test that field types are correctly enforced."""
        job = ProcessingJob(
            id="job123",
            file_path="/path/to/file.pdf",
            created_at="2024-01-01T00:00:00"
        )
        assert isinstance(job.id, str)
        assert isinstance(job.file_path, str)
        assert isinstance(job.status, str)
        assert isinstance(job.progress, int)

        status = JobStatus(
            job_id="job123",
            status="processing",
            progress=50,
            current_step="extraction",
            created_at=datetime(2024, 1, 1)
        )
        assert isinstance(status.job_id, str)
        assert isinstance(status.progress, int)
        assert isinstance(status.created_at, datetime)

        message = WebSocketMessage(
            type="progress",
            job_id="job123",
            message="Processing started"
        )
        assert isinstance(message.type, str)
        assert isinstance(message.job_id, str)
        assert isinstance(message.message, str)
