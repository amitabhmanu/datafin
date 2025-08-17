"""
Tests for enhanced API routes.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
from fastapi import FastAPI
import json

from backend.routes.enhanced_routes import enhanced_router
from backend.models.enhanced_models import Client, Folder, File, BatchJob


class TestEnhancedRoutes:
    """Test cases for enhanced API routes."""
    
    @pytest.fixture
    def app(self):
        """Create a FastAPI app for testing."""
        app = FastAPI()
        app.include_router(enhanced_router)  # Remove the prefix since router already has /api
        return app
    
    @pytest.fixture
    def client(self, app):
        """Create a test client."""
        return TestClient(app)
    
    @pytest.fixture
    def sample_client_data(self, sample_client_data):
        """Sample client data for testing."""
        return sample_client_data
    
    @pytest.fixture
    def sample_folder_data(self, sample_folder_data):
        """Sample folder data for testing."""
        return sample_folder_data
    
    @pytest.fixture
    def sample_file_data(self, sample_file_data):
        """Sample file data for testing."""
        return sample_file_data
    
    @pytest.fixture
    def sample_batch_job_data(self, sample_batch_job_data):
        """Sample batch job data for testing."""
        return sample_batch_job_data
    
    def test_create_client(self, client, sample_client_data):
        """Test client creation endpoint."""
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_client = Mock()
            mock_client.dict.return_value = sample_client_data
            mock_service.create_client.return_value = mock_client
            
            response = client.post("/api/clients", json=sample_client_data)
            
            assert response.status_code == 201
            assert response.json() == sample_client_data
            mock_service.create_client.assert_called_once()
    
    def test_create_client_validation_error(self, client):
        """Test client creation with validation error."""
        invalid_data = {"name": ""}  # Missing required fields
        
        response = client.post("/api/clients", json=invalid_data)
        
        assert response.status_code == 422  # Validation error
    
    def test_get_client(self, client):
        """Test client retrieval endpoint."""
        client_id = "test-client-123"
        mock_client = Mock()
        mock_client.dict.return_value = {"id": client_id, "name": "Test Client"}
        
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_service.get_client.return_value = mock_client
            
            response = client.get(f"/api/clients/{client_id}")
            
            assert response.status_code == 200
            assert response.json()["id"] == client_id
            mock_service.get_client.assert_called_once_with(client_id)
    
    def test_get_client_not_found(self, client):
        """Test client retrieval when not found."""
        client_id = "non-existent-client"
        
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_service.get_client.return_value = None
            
            response = client.get(f"/api/clients/{client_id}")
            
            assert response.status_code == 404
            mock_service.get_client.assert_called_once_with(client_id)
    
    def test_get_clients(self, client):
        """Test clients list retrieval endpoint."""
        mock_clients_response = Mock()
        mock_clients_response.dict.return_value = {
            "total": 2,
            "clients": [
                {"id": "client1", "name": "Client 1"},
                {"id": "client2", "name": "Client 2"}
            ]
        }
        
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_service.get_clients.return_value = mock_clients_response
            
            response = client.get("/api/clients")
            
            assert response.status_code == 200
            data = response.json()
            assert data["total"] == 2
            assert len(data["clients"]) == 2
            mock_service.get_clients.assert_called_once()
    
    def test_update_client(self, client, sample_client_data):
        """Test client update endpoint."""
        client_id = "test-client-123"
        update_data = {"name": "Updated Client Name"}
        
        mock_updated_client = Mock()
        mock_updated_client.dict.return_value = {**sample_client_data, **update_data}
        
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_service.update_client.return_value = mock_updated_client
            
            response = client.put(f"/api/clients/{client_id}", json=update_data)
            
            assert response.status_code == 200
            assert response.json()["name"] == "Updated Client Name"
            mock_service.update_client.assert_called_once_with(client_id, **update_data)
    
    def test_delete_client(self, client):
        """Test client deletion endpoint."""
        client_id = "test-client-123"
        
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            response = client.delete(f"/api/clients/{client_id}")
            
            assert response.status_code == 204
            mock_service.delete_client.assert_called_once_with(client_id)
    
    def test_create_folder(self, client, sample_folder_data):
        """Test folder creation endpoint."""
        with patch('backend.routes.enhanced_routes.folder_service') as mock_service:
            mock_folder = Mock()
            mock_folder.dict.return_value = sample_folder_data
            mock_service.create_folder.return_value = mock_folder
            
            response = client.post("/api/folders", json=sample_folder_data)
            
            assert response.status_code == 201
            assert response.json() == sample_folder_data
            mock_service.create_folder.assert_called_once()
    
    def test_get_folder(self, client):
        """Test folder retrieval endpoint."""
        folder_id = "test-folder-123"
        mock_folder = Mock()
        mock_folder.dict.return_value = {"id": folder_id, "name": "Test Folder"}
        
        with patch('backend.routes.enhanced_routes.folder_service') as mock_service:
            mock_service.get_folder.return_value = mock_folder
            
            response = client.get(f"/api/folders/{folder_id}")
            
            assert response.status_code == 200
            assert response.json()["id"] == folder_id
            mock_service.get_folder.assert_called_once_with(folder_id)
    
    def test_get_folders(self, client):
        """Test folders list retrieval endpoint."""
        mock_folders_response = Mock()
        mock_folders_response.dict.return_value = {
            "total": 1,
            "folders": [
                {"id": "folder1", "name": "Test Folder"}
            ]
        }
        
        with patch('backend.routes.enhanced_routes.folder_service') as mock_service:
            mock_service.get_folders.return_value = mock_folders_response
            
            response = client.get("/api/folders")
            
            assert response.status_code == 200
            data = response.json()
            assert data["total"] == 1
            assert len(data["folders"]) == 1
            mock_service.get_folders.assert_called_once()
    
    def test_update_folder(self, client, sample_folder_data):
        """Test folder update endpoint."""
        folder_id = "test-folder-123"
        update_data = {"name": "Updated Folder Name"}
        
        mock_updated_folder = Mock()
        mock_updated_folder.dict.return_value = {**sample_folder_data, **update_data}
        
        with patch('backend.routes.enhanced_routes.folder_service') as mock_service:
            mock_service.update_folder.return_value = mock_updated_folder
            
            response = client.put(f"/api/folders/{folder_id}", json=update_data)
            
            assert response.status_code == 200
            assert response.json()["name"] == "Updated Folder Name"
            mock_service.update_folder.assert_called_once_with(folder_id, **update_data)
    
    def test_delete_folder(self, client):
        """Test folder deletion endpoint."""
        folder_id = "test-folder-123"
        
        with patch('backend.routes.enhanced_routes.folder_service') as mock_service:
            response = client.delete(f"/api/folders/{folder_id}")
            
            assert response.status_code == 204
            mock_service.delete_folder.assert_called_once_with(folder_id)
    
    def test_get_folder_stats(self, client):
        """Test folder statistics endpoint."""
        folder_id = "test-folder-123"
        expected_stats = {
            "total_files": 10,
            "processed_files": 5,
            "pending_files": 5,
            "completion_percentage": 50.0
        }
        
        with patch('backend.routes.enhanced_routes.folder_service') as mock_service:
            mock_service.get_folder_stats.return_value = expected_stats
            
            response = client.get(f"/api/folders/{folder_id}/stats")
            
            assert response.status_code == 200
            assert response.json() == expected_stats
            mock_service.get_folder_stats.assert_called_once_with(folder_id)
    
    def test_upload_file(self, client, sample_file_data):
        """Test file upload endpoint."""
        file_content = b"test file content"
        file_data = {
            "file": ("test.pdf", file_content, "application/pdf"),
            "folder_id": sample_file_data["folder_id"],
            "client_id": sample_file_data["client_id"]
        }
        
        mock_file = Mock()
        mock_file.dict.return_value = sample_file_data
        
        with patch('backend.routes.enhanced_routes.file_service') as mock_service:
            mock_service.upload_file.return_value = mock_file
            
            response = client.post(
                "/api/files/upload",
                files={"file": ("test.pdf", file_content, "application/pdf")},
                data={
                    "folder_id": sample_file_data["folder_id"],
                    "client_id": sample_file_data["client_id"]
                }
            )
            
            assert response.status_code == 201
            assert response.json() == sample_file_data
            mock_service.upload_file.assert_called_once()
    
    def test_upload_file_missing_file(self, client, sample_file_data):
        """Test file upload without file."""
        response = client.post(
            "/api/files/upload",
            data={
                "folder_id": sample_file_data["folder_id"],
                "client_id": sample_file_data["client_id"]
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_get_file(self, client):
        """Test file retrieval endpoint."""
        file_id = "test-file-123"
        mock_file = Mock()
        mock_file.dict.return_value = {"id": file_id, "filename": "test.pdf"}
        
        with patch('backend.routes.enhanced_routes.file_service') as mock_service:
            mock_service.get_file.return_value = mock_file
            
            response = client.get(f"/api/files/{file_id}")
            
            assert response.status_code == 200
            assert response.json()["id"] == file_id
            mock_service.get_file.assert_called_once_with(file_id)
    
    def test_get_files(self, client):
        """Test files list retrieval endpoint."""
        folder_id = "test-folder-123"
        expected_files = [
            {"id": "file1", "filename": "test1.pdf"},
            {"id": "file2", "filename": "test2.pdf"}
        ]
        
        with patch('backend.routes.enhanced_routes.file_service') as mock_service:
            mock_service.get_files.return_value = expected_files
            
            response = client.get(f"/api/folders/{folder_id}/files")
            
            assert response.status_code == 200
            assert response.json() == expected_files
            mock_service.get_files.assert_called_once_with(folder_id)
    
    def test_delete_file(self, client):
        """Test file deletion endpoint."""
        file_id = "test-file-123"
        
        with patch('backend.routes.enhanced_routes.file_service') as mock_service:
            mock_service.delete_file.return_value = True
            
            response = client.delete(f"/api/files/{file_id}")
            
            assert response.status_code == 204
            mock_service.delete_file.assert_called_once_with(file_id)
    
    def test_delete_file_not_found(self, client):
        """Test file deletion when file not found."""
        file_id = "non-existent-file"
        
        with patch('backend.routes.enhanced_routes.file_service') as mock_service:
            mock_service.delete_file.return_value = False
            
            response = client.delete(f"/api/files/{file_id}")
            
            assert response.status_code == 404
            mock_service.delete_file.assert_called_once_with(file_id)
    
    def test_create_batch_job(self, client, sample_batch_job_data):
        """Test batch job creation endpoint."""
        with patch('backend.routes.enhanced_routes.batch_service') as mock_service:
            mock_job = Mock()
            mock_job.dict.return_value = sample_batch_job_data
            mock_service.create_batch_job.return_value = mock_job
            
            response = client.post("/api/batch-jobs", json=sample_batch_job_data)
            
            assert response.status_code == 201
            assert response.json() == sample_batch_job_data
            mock_service.create_batch_job.assert_called_once()
    
    def test_get_batch_job(self, client):
        """Test batch job retrieval endpoint."""
        job_id = "test-batch-123"
        mock_job = Mock()
        mock_job.dict.return_value = {"id": job_id, "status": "pending"}
        
        with patch('backend.routes.enhanced_routes.batch_service') as mock_service:
            mock_service.get_batch_job.return_value = mock_job
            
            response = client.get(f"/api/batch-jobs/{job_id}")
            
            assert response.status_code == 200
            assert response.json()["id"] == job_id
            mock_service.get_batch_job.assert_called_once_with(job_id)
    
    def test_get_batch_jobs(self, client):
        """Test batch jobs list retrieval endpoint."""
        expected_jobs = [
            {"id": "job1", "status": "pending"},
            {"id": "job2", "status": "completed"}
        ]
        
        with patch('backend.routes.enhanced_routes.batch_service') as mock_service:
            mock_service.get_batch_jobs.return_value = expected_jobs
            
            response = client.get("/api/batch-jobs")
            
            assert response.status_code == 200
            assert response.json() == expected_jobs
            mock_service.get_batch_jobs.assert_called_once()
    
    def test_update_batch_job(self, client, sample_batch_job_data):
        """Test batch job update endpoint."""
        job_id = "test-batch-123"
        update_data = {"status": "processing"}
        
        mock_updated_job = Mock()
        mock_updated_job.dict.return_value = {**sample_batch_job_data, **update_data}
        
        with patch('backend.routes.enhanced_routes.batch_service') as mock_service:
            mock_service.update_batch_job.return_value = mock_updated_job
            
            response = client.put(f"/api/batch-jobs/{job_id}", json=update_data)
            
            assert response.status_code == 200
            assert response.json()["status"] == "processing"
            mock_service.update_batch_job.assert_called_once_with(job_id, **update_data)
    
    def test_start_batch_job(self, client):
        """Test batch job start endpoint."""
        job_id = "test-batch-123"
        
        with patch('backend.routes.enhanced_routes.batch_service') as mock_service:
            response = client.post(f"/api/batch-jobs/{job_id}/start")
            
            assert response.status_code == 200
            mock_service.start_batch_job.assert_called_once_with(job_id)
    
    def test_stop_batch_job(self, client):
        """Test batch job stop endpoint."""
        job_id = "test-batch-123"
        
        with patch('backend.routes.enhanced_routes.batch_service') as mock_service:
            response = client.post(f"/api/batch-jobs/{job_id}/stop")
            
            assert response.status_code == 200
            mock_service.stop_batch_job.assert_called_once_with(job_id)
    
    def test_error_handling(self, client):
        """Test error handling in routes."""
        # Test with invalid JSON
        response = client.post(
            "/api/clients",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_cors_headers(self, client):
        """Test CORS headers are present."""
        response = client.options("/api/clients")
        
        # CORS headers should be present
        assert "access-control-allow-origin" in response.headers
        assert "access-control-allow-methods" in response.headers
    
    def test_rate_limiting(self, client):
        """Test rate limiting (if implemented)."""
        # This test would check if rate limiting is working
        # For now, just ensure the endpoint responds normally
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_service.get_clients.return_value = Mock()
            
            response = client.get("/api/clients")
            assert response.status_code == 200
    
    def test_authentication_required(self, client):
        """Test authentication requirements (if implemented)."""
        # This test would check if authentication is required
        # For now, just ensure the endpoint responds
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_service.get_clients.return_value = Mock()
            
            response = client.get("/api/clients")
            assert response.status_code == 200
    
    def test_logging(self, client):
        """Test logging functionality (if implemented)."""
        # This test would check if requests are being logged
        # For now, just ensure the endpoint responds
        with patch('backend.routes.enhanced_routes.client_service') as mock_service:
            mock_service.get_clients.return_value = Mock()
            
            response = client.get("/api/clients")
            assert response.status_code == 200
    
    @pytest.mark.parametrize("endpoint", [
        "/api/clients",
        "/api/folders", 
        "/api/files",
        "/api/batch-jobs"
    ])
    def test_endpoint_availability(self, client, endpoint):
        """Test that all endpoints are available."""
        response = client.get(endpoint)
        # Should not return 404 (endpoint not found)
        assert response.status_code != 404
