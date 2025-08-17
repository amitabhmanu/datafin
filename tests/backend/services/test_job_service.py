"""
Tests for JobService in the DataFin application.
"""

import pytest
import uuid
from datetime import datetime, timezone
from unittest.mock import patch, MagicMock, Mock
from backend.services.job_service import JobService
from backend.models.job_models import ProcessingJob, JobStatus, JobResult


class TestJobService:
    """Test cases for JobService."""

    @pytest.fixture
    def job_service(self):
        """Create a JobService instance for testing."""
        service = JobService()
        
        # Mock the database service
        mock_db = Mock()
        mock_conn = Mock()
        mock_cursor = Mock()
        
        # Set up the mock database connection context manager
        mock_connection_context = Mock()
        mock_connection_context.__enter__ = Mock(return_value=mock_conn)
        mock_connection_context.__exit__ = Mock(return_value=None)
        mock_db._get_connection = Mock(return_value=mock_connection_context)
        
        # Set the database service
        service.set_database(mock_db)
        
        return service
    
    @pytest.fixture
    def job_service_with_jobs(self, job_service):
        """Create a JobService instance with some test jobs."""
        # Create some test jobs in memory
        job_service.create_job("/path/to/test1.pdf", "password1")
        job_service.create_job("/path/to/test2.pdf", "password2")
        
        return job_service

    @pytest.fixture
    def mock_db_connection(self):
        """Mock database connection."""
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.execute.return_value = mock_cursor
        return mock_conn, mock_cursor

    def test_job_service_initialization(self, job_service):
        """Test JobService initialization."""
        assert job_service.jobs == {}
        assert isinstance(job_service.jobs, dict)

    def test_create_job_success(self, job_service):
        """Test successful job creation."""
        file_path = "/path/to/test.pdf"
        password = "secret123"
        
        job_id = job_service.create_job(file_path, password)
        
        assert job_id is not None
        assert isinstance(job_id, str)
        assert job_id in job_service.jobs
        
        job = job_service.jobs[job_id]
        assert job["file_path"] == file_path
        assert job["password"] == password
        assert job["status"] == "pending"
        assert job["progress"] == 0
        assert job["current_step"] == "Job created"
        assert job["created_at"] is not None
        assert job["completed_at"] is None
        assert job["result"] is None
        assert job["error"] is None
        assert job["chunks"] == []
        assert job["metadata"] == {}

    def test_create_job_without_password(self, job_service):
        """Test job creation without password."""
        file_path = "/path/to/test.pdf"
        
        job_id = job_service.create_job(file_path)
        
        assert job_id is not None
        job = job_service.jobs[job_id]
        assert job["password"] is None

    def test_create_job_unique_ids(self, job_service):
        """Test that each job gets a unique ID."""
        file_path1 = "/path/to/file1.pdf"
        file_path2 = "/path/to/file2.pdf"
        
        job_id1 = job_service.create_job(file_path1)
        job_id2 = job_service.create_job(file_path2)
        
        assert job_id1 != job_id2
        assert len(job_service.jobs) == 2

    def test_create_job_timestamp_format(self, job_service):
        """Test that job creation timestamp is in ISO format."""
        file_path = "/path/to/test.pdf"
        
        job_id = job_service.create_job(file_path)
        job = job_service.jobs[job_id]
        
        # Should be able to parse the timestamp
        datetime.fromisoformat(job["created_at"])

    @patch('backend.services.job_service.logger')
    def test_create_job_logging(self, mock_logger, job_service):
        """Test that job creation is logged."""
        file_path = "/path/to/test.pdf"
        
        job_service.create_job(file_path)
        
        mock_logger.info.assert_called_once()
        log_message = mock_logger.info.call_args[0][0]
        assert "Created new job" in log_message

    def test_get_job_success(self, job_service, mock_db_connection):
        """Test successful job retrieval."""
        mock_conn, mock_cursor = mock_db_connection
        
        # Mock job data
        job_data = {
            "id": "job123",
            "file_path": "/path/to/test.pdf",
            "status": "processing",
            "progress": 50
        }
        mock_cursor.fetchone.return_value = job_data
        
        with patch.object(job_service, 'db') as mock_db:
            mock_db._get_connection.return_value.__enter__.return_value = mock_conn
            mock_db._get_connection.return_value.__exit__.return_value = None
            
            result = job_service.get_job("job123")
            
            assert result == job_data
            mock_conn.execute.assert_called_once()

    def test_get_job_not_found(self, job_service, mock_db_connection):
        """Test job retrieval when job doesn't exist."""
        mock_conn, mock_cursor = mock_db_connection
        mock_cursor.fetchone.return_value = None
        
        with patch.object(job_service, 'db') as mock_db:
            mock_db._get_connection.return_value.__enter__.return_value = mock_conn
            mock_db._get_connection.return_value.__exit__.return_value = None
            
            result = job_service.get_job("nonexistent")
            
            assert result is None

    def test_get_job_database_error(self, job_service):
        """Test job retrieval when database error occurs."""
        with patch.object(job_service, 'db') as mock_db:
            mock_db._get_connection.side_effect = Exception("Database error")
            
            result = job_service.get_job("job123")
            
            assert result is None

    @patch('backend.services.job_service.logger')
    def test_get_job_error_logging(self, mock_logger, job_service):
        """Test that database errors are logged."""
        with patch.object(job_service, 'db') as mock_db:
            mock_db._get_connection.side_effect = Exception("Database error")
            
            job_service.get_job("job123")
            
            mock_logger.error.assert_called_once()
            log_message = mock_logger.error.call_args[0][0]
            assert "Failed to get job" in log_message

    def test_get_current_job_for_file_success(self, job_service, mock_db_connection):
        """Test successful retrieval of current job for file."""
        mock_conn, mock_cursor = mock_db_connection
        
        # Mock job data
        job_data = {
            "id": "job123",
            "file_id": "file456",
            "status": "processing",
            "progress": 50
        }
        mock_cursor.fetchone.return_value = job_data
        
        with patch.object(job_service, 'db') as mock_db:
            mock_db._get_connection.return_value.__enter__.return_value = mock_conn
            mock_db._get_connection.return_value.__exit__.return_value = None
            
            result = job_service.get_current_job_for_file("file456")
            
            assert result == job_data
            mock_conn.execute.assert_called_once()

    def test_get_current_job_for_file_not_found(self, job_service, mock_db_connection):
        """Test retrieval when no current job exists for file."""
        mock_conn, mock_cursor = mock_db_connection
        mock_cursor.fetchone.return_value = None
        
        with patch.object(job_service, 'db') as mock_db:
            mock_db._get_connection.return_value.__enter__.return_value = mock_conn
            mock_db._get_connection.return_value.__exit__.return_value = None
            
            result = job_service.get_current_job_for_file("file456")
            
            assert result is None

    def test_update_job_status_success(self, job_service):
        """Test successful job status update."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Update status
        new_status = "processing"
        new_step = "Starting extraction"
        new_progress = 25
        
        job_service.update_job_status(job_id, new_status, new_step, new_progress)
        
        job = job_service.jobs[job_id]
        assert job["status"] == new_status
        assert job["current_step"] == new_step
        assert job["progress"] == new_progress

    def test_update_job_status_job_not_found(self, job_service):
        """Test status update for non-existent job."""
        # Try to update non-existent job
        result = job_service.update_job_status("nonexistent", "processing")
        
        # Should not raise error, just return
        assert result is None

    def test_update_job_status_progress_bounds(self, job_service):
        """Test that progress is bounded between 0 and 100."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Test progress below 0
        job_service.update_job_status(job_id, "processing", progress=-10)
        assert job_service.jobs[job_id]["progress"] == 0
        
        # Test progress above 100
        job_service.update_job_status(job_id, "processing", progress=150)
        assert job_service.jobs[job_id]["progress"] == 100
        
        # Test valid progress
        job_service.update_job_status(job_id, "processing", progress=50)
        assert job_service.jobs[job_id]["progress"] == 50

    def test_update_job_status_partial_update(self, job_service):
        """Test partial job status update."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Update only status
        job_service.update_job_status(job_id, "processing")
        
        job = job_service.jobs[job_id]
        assert job["status"] == "processing"
        assert job["current_step"] == "Job created"  # Should remain unchanged
        assert job["progress"] == 0  # Should remain unchanged

    @patch('backend.services.job_service.logger')
    def test_update_job_status_logging(self, mock_logger, job_service):
        """Test that status updates are logged."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Update status
        job_service.update_job_status(job_id, "processing", "Starting extraction")
        
        mock_logger.info.assert_called()
        log_message = mock_logger.info.call_args[0][0]
        assert "Updated job" in log_message
        assert "processing" in log_message

    def test_update_job_progress_success(self, job_service):
        """Test successful job progress update."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Update progress
        new_progress = 75
        new_step = "Processing page 7 of 10"
        
        job_service.update_job_progress(job_id, new_progress, new_step)
        
        job = job_service.jobs[job_id]
        assert job["progress"] == new_progress
        assert job["current_step"] == new_step

    def test_update_job_progress_job_not_found(self, job_service):
        """Test progress update for non-existent job."""
        # Try to update non-existent job
        result = job_service.update_job_progress("nonexistent", 50, "Processing")
        
        # Should not raise error, just return
        assert result is None

    def test_update_job_progress_bounds(self, job_service):
        """Test that progress is bounded between 0 and 100."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Test progress below 0
        job_service.update_job_progress(job_id, -10, "Processing")
        assert job_service.jobs[job_id]["progress"] == 0
        
        # Test progress above 100
        job_service.update_job_progress(job_id, 150, "Processing")
        assert job_service.jobs[job_id]["progress"] == 100

    def test_complete_job_success(self, job_service):
        """Test successful job completion."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Complete job
        result_data = {"extracted_data": "sample data"}
        job_service.complete_job(job_id, result_data)
        
        job = job_service.jobs[job_id]
        assert job["status"] == "completed"
        assert job["progress"] == 100
        assert job["current_step"] == "Job completed"
        assert job["result"] == result_data
        assert job["completed_at"] is not None

    def test_complete_job_job_not_found(self, job_service):
        """Test job completion for non-existent job."""
        # Try to complete non-existent job
        result = job_service.complete_job("nonexistent", {"data": "test"})
        
        # Should not raise error, just return
        assert result is None

    def test_fail_job_success(self, job_service):
        """Test successful job failure."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Fail job
        error_message = "Processing failed due to invalid file format"
        job_service.fail_job(job_id, error_message)
        
        job = job_service.jobs[job_id]
        assert job["status"] == "failed"
        assert job["progress"] == 0
        assert job["current_step"] == "Job failed"
        assert job["error"] == error_message
        assert job["completed_at"] is not None

    def test_fail_job_job_not_found(self, job_service):
        """Test job failure for non-existent job."""
        # Try to fail non-existent job
        result = job_service.fail_job("nonexistent", "Error message")
        
        # Should not raise error, just return
        assert result is None

    def test_get_job_status_success(self, job_service_with_jobs):
        """Test getting job status successfully."""
        # Get a job ID from the in-memory jobs
        job_ids = list(job_service_with_jobs.jobs.keys())
        assert len(job_ids) > 0, "No jobs available for testing"
        
        job_id = job_ids[0]
        status = job_service_with_jobs.get_job_status(job_id)
        
        assert status is not None
        assert status.job_id == job_id
        assert status.status == "pending"
        assert status.progress == 0
        assert status.current_step == "Job created"

    def test_get_job_status_job_not_found(self, job_service):
        """Test status retrieval for non-existent job."""
        # Try to get status for non-existent job
        status = job_service.get_job_status("nonexistent")
        
        assert status is None

    def test_get_job_result_success(self, job_service_with_jobs):
        """Test getting job result successfully."""
        # Get a job ID from the in-memory jobs
        job_ids = list(job_service_with_jobs.jobs.keys())
        assert len(job_ids) > 0, "No jobs available for testing"
        
        job_id = job_ids[0]
        result = job_service_with_jobs.get_job_result(job_id)
        
        assert result is not None
        assert result.job_id == job_id
        assert result.status == "pending"
        assert result.result is None
        assert result.error is None

    def test_get_job_result_job_not_found(self, job_service):
        """Test result retrieval for non-existent job."""
        # Try to get result for non-existent job
        result = job_service.get_job_result("nonexistent")
        
        assert result is None

    def test_get_job_result_pending_job(self, job_service):
        """Test result retrieval for pending job."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Try to get result for pending job
        result = job_service.get_job_result(job_id)
        
        # Should return a JobResult object even for pending jobs
        assert result is not None
        assert result.job_id == job_id
        assert result.status == "pending"
        assert result.result is None  # No result yet for pending job
        assert result.error is None   # No error yet for pending job

    def test_list_jobs_success(self, job_service_with_jobs):
        """Test listing jobs successfully."""
        # Create a job first to ensure we have at least one
        file_path = "/path/to/test.pdf"
        job_service_with_jobs.create_job(file_path)
        
        job_list = job_service_with_jobs.list_jobs()
        
        assert job_list is not None
        assert len(job_list.jobs) >= 2  # Should have at least the 2 from setup + 1 new
        assert job_list.total >= 2
        
        # Check that we can access job properties
        for job in job_list.jobs:
            assert hasattr(job, 'job_id')
            assert hasattr(job, 'status')
            assert hasattr(job, 'progress')

    def test_list_jobs_empty(self, job_service):
        """Test listing jobs when no jobs exist."""
        # Clear all jobs first
        job_service.jobs.clear()
        
        job_list = job_service.list_jobs()
        
        assert job_list is not None
        assert len(job_list.jobs) == 0
        assert job_list.total == 0

    def test_delete_job_success(self, job_service):
        """Test successful job deletion."""
        # Create a job first
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Verify job exists
        assert job_id in job_service.jobs
        
        # Delete job
        result = job_service.delete_job(job_id)
        
        assert result is True
        assert job_id not in job_service.jobs

    def test_delete_job_job_not_found(self, job_service):
        """Test job deletion for non-existent job."""
        # Try to delete non-existent job
        result = job_service.delete_job("nonexistent")
        
        assert result is False

    def test_cleanup_completed_jobs(self, job_service):
        """Test cleanup of completed jobs."""
        # Create some jobs and mark them as completed
        job_id1 = job_service.create_job("/path/to/file1.pdf")
        job_id2 = job_service.create_job("/path/to/file2.pdf")
        job_id3 = job_service.create_job("/path/to/file3.pdf")
        
        # Mark jobs as completed with old timestamps
        job_service.jobs[job_id1]["status"] = "completed"
        job_service.jobs[job_id1]["completed_at"] = "2020-01-01T00:00:00+00:00"
        
        job_service.jobs[job_id2]["status"] = "failed"
        job_service.jobs[job_id2]["completed_at"] = "2020-01-01T00:00:00+00:00"
        
        # Keep one job as pending
        job_service.jobs[job_id3]["status"] = "pending"
        
        # Clean up jobs older than 1 hour (should clean up the old completed/failed jobs)
        deleted_count = job_service.cleanup_completed_jobs(max_age_hours=1)
        
        assert deleted_count == 2  # Should delete completed and failed jobs
        assert job_id1 not in job_service.jobs
        assert job_id2 not in job_service.jobs
        assert job_id3 in job_service.jobs  # Pending job should remain

    def test_get_job_statistics(self, job_service):
        """Test job statistics calculation."""
        # Clear existing jobs and create new ones with specific statuses
        job_service.jobs.clear()
        
        # Create jobs with different statuses
        job_id1 = job_service.create_job("/path/to/file1.pdf")
        job_id2 = job_service.create_job("/path/to/file2.pdf")
        job_id3 = job_service.create_job("/path/to/file3.pdf")
        
        # Set specific statuses
        job_service.jobs[job_id1]["status"] = "completed"
        job_service.jobs[job_id2]["status"] = "failed"
        job_service.jobs[job_id3]["status"] = "pending"
        
        stats = job_service.get_job_statistics()
        
        assert stats["total_jobs"] == 3
        assert stats["pending_jobs"] == 1
        assert stats["processing_jobs"] == 0
        assert stats["completed_jobs"] == 1
        assert stats["failed_jobs"] == 1
        assert stats["success_rate"] == 50.0  # 1 completed out of 2 finished (completed + failed)

    def test_job_lifecycle(self, job_service):
        """Test complete job lifecycle from creation to completion."""
        # Create job
        file_path = "/path/to/test.pdf"
        job_id = job_service.create_job(file_path)
        
        # Verify initial state
        job = job_service.jobs[job_id]
        assert job["status"] == "pending"
        assert job["progress"] == 0
        
        # Update progress
        job_service.update_job_progress(job_id, 25, "Processing page 1")
        job = job_service.jobs[job_id]
        assert job["progress"] == 25
        assert job["current_step"] == "Processing page 1"
        
        # Update status
        job_service.update_job_status(job_id, "processing", "Extracting data", 50)
        job = job_service.jobs[job_id]
        assert job["status"] == "processing"
        assert job["progress"] == 50
        
        # Complete job
        result_data = {"extracted_data": "final result"}
        job_service.complete_job(job_id, result_data)
        job = job_service.jobs[job_id]
        assert job["status"] == "completed"
        assert job["progress"] == 100
        assert job["result"] == result_data
        assert job["completed_at"] is not None

    def test_job_error_handling(self, job_service):
        """Test job error handling."""
        # Create a job
        file_path = "/path/to/invalid.pdf"
        job_id = job_service.create_job(file_path)
        
        # Simulate job failure
        job_service.fail_job(job_id, "Processing failed due to invalid file format")
        
        # Get the job to verify error state
        job = job_service.get_job(job_id)
        
        assert job is not None
        assert job["status"] == "failed"
        assert job["error"] == "Processing failed due to invalid file format"
        assert job["current_step"] == "Job failed"
        
        # Test getting job result after failure
        result = job_service.get_job_result(job_id)
        assert result is not None
        assert result.status == "failed"
        assert result.error == "Processing failed due to invalid file format"
