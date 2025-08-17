"""
Tests for enhanced models in the DataFin application.
"""

import pytest
from datetime import datetime
from pydantic import ValidationError
from backend.models.enhanced_models import Client, Folder, File, BatchJob


class TestClient:
    """Test cases for Client model."""

    def test_client_creation_with_minimal_data(self):
        """Test client creation with only required fields."""
        client = Client(name="Test Client")
        assert client.name == "Test Client"
        assert client.id is not None
        assert client.created_at is not None
        assert client.updated_at is not None
        assert client.contact_info == {}
        assert client.extracted_metadata == {}

    def test_client_creation_with_all_fields(self):
        """Test client creation with all fields populated."""
        client_data = {
            "name": "Test Client",
            "gstin": "22AAAAA0000A1Z5",
            "pan": "ABCDE1234F",
            "address": "123 Test Street, Test City",
            "contact_info": {"phone": "1234567890", "email": "test@example.com"},
            "source_document_id": "doc123",
            "extracted_metadata": {"industry": "Technology", "revenue": "1000000"}
        }
        client = Client(**client_data)
        
        assert client.name == "Test Client"
        assert client.gstin == "22AAAAA0000A1Z5"
        assert client.pan == "ABCDE1234F"
        assert client.address == "123 Test Street, Test City"
        assert client.contact_info["phone"] == "1234567890"
        assert client.contact_info["email"] == "test@example.com"
        assert client.source_document_id == "doc123"
        assert client.extracted_metadata["industry"] == "Technology"

    def test_client_id_uniqueness(self):
        """Test that each client gets a unique ID."""
        client1 = Client(name="Client 1")
        client2 = Client(name="Client 2")
        assert client1.id != client2.id

    def test_client_timestamps(self):
        """Test that timestamps are set correctly."""
        before_creation = datetime.utcnow()
        client = Client(name="Test Client")
        after_creation = datetime.utcnow()
        
        assert before_creation <= client.created_at <= after_creation
        assert before_creation <= client.updated_at <= after_creation

    def test_client_serialization(self):
        """Test client serialization to JSON."""
        client = Client(
            name="Test Client",
            gstin="22AAAAA0000A1Z5",
            contact_info={"phone": "1234567890"}
        )
        
        client_dict = client.dict()
        assert client_dict["name"] == "Test Client"
        assert client_dict["gstin"] == "22AAAAA0000A1Z5"
        assert client_dict["contact_info"]["phone"] == "1234567890"
        assert "id" in client_dict
        assert "created_at" in client_dict

    def test_client_json_serialization(self):
        """Test client serialization to JSON string."""
        client = Client(name="Test Client")
        json_str = client.json()
        assert "Test Client" in json_str
        assert "id" in json_str


class TestFolder:
    """Test cases for Folder model."""

    def test_folder_creation_with_minimal_data(self):
        """Test folder creation with only required fields."""
        folder = Folder(name="Test Folder", client_id="client123")
        assert folder.name == "Test Folder"
        assert folder.client_id == "client123"
        assert folder.id is not None
        assert folder.status == "active"
        assert folder.total_files == 0
        assert folder.processed_files == 0

    def test_folder_creation_with_all_fields(self):
        """Test folder creation with all fields populated."""
        folder_data = {
            "name": "Test Folder",
            "client_id": "client123",
            "description": "Test folder description",
            "status": "archived",
            "total_files": 10,
            "processed_files": 5
        }
        folder = Folder(**folder_data)
        
        assert folder.name == "Test Folder"
        assert folder.client_id == "client123"
        assert folder.description == "Test folder description"
        assert folder.status == "archived"
        assert folder.total_files == 10
        assert folder.processed_files == 5

    def test_folder_default_values(self):
        """Test folder default values."""
        folder = Folder(name="Test Folder", client_id="client123")
        assert folder.status == "active"
        assert folder.total_files == 0
        assert folder.processed_files == 0
        assert folder.created_at is not None
        assert folder.updated_at is not None

    def test_folder_validation(self):
        """Test folder validation rules."""
        # Should not raise validation error
        folder = Folder(name="Test Folder", client_id="client123")
        assert folder is not None

    def test_folder_serialization(self):
        """Test folder serialization."""
        folder = Folder(
            name="Test Folder",
            client_id="client123",
            description="Test description"
        )
        
        folder_dict = folder.dict()
        assert folder_dict["name"] == "Test Folder"
        assert folder_dict["client_id"] == "client123"
        assert folder_dict["description"] == "Test description"


class TestFile:
    """Test cases for File model."""

    def test_file_creation_with_minimal_data(self):
        """Test file creation with only required fields."""
        file = File(
            filename="test.pdf",
            folder_id="folder123",
            client_id="client123",
            file_path="/path/to/file",
            file_size=1024,
            file_type="application/pdf"
        )
        
        assert file.filename == "test.pdf"
        assert file.folder_id == "folder123"
        assert file.client_id == "client123"
        assert file.file_path == "/path/to/file"
        assert file.file_size == 1024
        assert file.file_type == "application/pdf"
        assert file.processing_status == "pending"
        assert file.is_password_protected is False

    def test_file_creation_with_all_fields(self):
        """Test file creation with all fields populated."""
        file_data = {
            "filename": "test.pdf",
            "folder_id": "folder123",
            "client_id": "client123",
            "file_path": "/path/to/file",
            "file_size": 1024,
            "file_type": "application/pdf",
            "is_password_protected": True,
            "password": "secret123",
            "processing_status": "completed",
            "chunk_count": 5,
            "chunks_directory": "/path/to/chunks",
            "extracted_data_directory": "/path/to/extracted",
            "consolidated_data_path": "/path/to/consolidated.json"
        }
        file = File(**file_data)
        
        assert file.filename == "test.pdf"
        assert file.is_password_protected is True
        assert file.password == "secret123"
        assert file.processing_status == "completed"
        assert file.chunk_count == 5
        assert file.chunks_directory == "/path/to/chunks"

    def test_file_default_values(self):
        """Test file default values."""
        file = File(
            filename="test.pdf",
            folder_id="folder123",
            client_id="client123",
            file_path="/path/to/file",
            file_size=1024,
            file_type="application/pdf"
        )
        
        assert file.processing_status == "pending"
        assert file.is_password_protected is False
        assert file.chunks == []
        assert file.metadata == {}
        assert file.processing_logs == []
        assert file.chunk_count == 0

    def test_file_processing_timestamps(self):
        """Test file processing timestamp fields."""
        file = File(
            filename="test.pdf",
            folder_id="folder123",
            client_id="client123",
            file_path="/path/to/file",
            file_size=1024,
            file_type="application/pdf"
        )
        
        assert file.processing_started_at is None
        assert file.processing_completed_at is None

    def test_file_serialization(self):
        """Test file serialization."""
        file = File(
            filename="test.pdf",
            folder_id="folder123",
            client_id="client123",
            file_path="/path/to/file",
            file_size=1024,
            file_type="application/pdf"
        )
        
        file_dict = file.dict()
        assert file_dict["filename"] == "test.pdf"
        assert file_dict["folder_id"] == "folder123"
        assert file_dict["client_id"] == "client123"


class TestBatchJob:
    """Test cases for BatchJob model."""

    def test_batch_job_creation_with_minimal_data(self):
        """Test batch job creation with only required fields."""
        batch_job = BatchJob(
            folder_id="folder123",
            client_id="client123",
            total_files=10
        )
        
        assert batch_job.folder_id == "folder123"
        assert batch_job.client_id == "client123"
        assert batch_job.total_files == 10
        assert batch_job.status == "pending"
        assert batch_job.processed_files == 0
        assert batch_job.failed_files == 0

    def test_batch_job_creation_with_all_fields(self):
        """Test batch job creation with all fields populated."""
        batch_job_data = {
            "folder_id": "folder123",
            "client_id": "client123",
            "total_files": 10,
            "status": "processing",
            "processed_files": 5,
            "failed_files": 1,
            "agent_workflow": {"step": "extraction", "progress": 50},
            "logs": [{"timestamp": "2024-01-01", "message": "Processing started"}],
            "errors": ["File 1 failed to process"]
        }
        batch_job = BatchJob(**batch_job_data)
        
        assert batch_job.folder_id == "folder123"
        assert batch_job.status == "processing"
        assert batch_job.processed_files == 5
        assert batch_job.failed_files == 1
        assert batch_job.agent_workflow["step"] == "extraction"
        assert len(batch_job.logs) == 1
        assert len(batch_job.errors) == 1

    def test_batch_job_default_values(self):
        """Test batch job default values."""
        batch_job = BatchJob(
            folder_id="folder123",
            client_id="client123",
            total_files=10
        )
        
        assert batch_job.status == "pending"
        assert batch_job.processed_files == 0
        assert batch_job.failed_files == 0
        assert batch_job.agent_workflow == {}
        assert batch_job.logs == []
        assert batch_job.errors == []

    def test_batch_job_timestamps(self):
        """Test batch job timestamp fields."""
        batch_job = BatchJob(
            folder_id="folder123",
            client_id="client123",
            total_files=10
        )
        
        assert batch_job.created_at is not None
        assert batch_job.started_at is None
        assert batch_job.completed_at is None

    def test_batch_job_serialization(self):
        """Test batch job serialization."""
        batch_job = BatchJob(
            folder_id="folder123",
            client_id="client123",
            total_files=10
        )
        
        batch_job_dict = batch_job.dict()
        assert batch_job_dict["folder_id"] == "folder123"
        assert batch_job_dict["client_id"] == "client123"
        assert batch_job_dict["total_files"] == 10


class TestModelIntegration:
    """Test cases for model integration and relationships."""

    def test_client_folder_relationship(self):
        """Test that client and folder can be related via IDs."""
        client = Client(name="Test Client")
        folder = Folder(name="Test Folder", client_id=client.id)
        
        assert folder.client_id == client.id

    def test_folder_file_relationship(self):
        """Test that folder and file can be related via IDs."""
        folder = Folder(name="Test Folder", client_id="client123")
        file = File(
            filename="test.pdf",
            folder_id=folder.id,
            client_id="client123",
            file_path="/path/to/file",
            file_size=1024,
            file_type="application/pdf"
        )
        
        assert file.folder_id == folder.id

    def test_batch_job_relationships(self):
        """Test that batch job can be related to folder and client."""
        client = Client(name="Test Client")
        folder = Folder(name="Test Folder", client_id=client.id)
        batch_job = BatchJob(
            folder_id=folder.id,
            client_id=client.id,
            total_files=5
        )
        
        assert batch_job.folder_id == folder.id
        assert batch_job.client_id == client.id

    def test_model_validation_errors(self):
        """Test that validation errors are raised for invalid data."""
        with pytest.raises(ValidationError):
            # Missing required field
            Client()
        
        with pytest.raises(ValidationError):
            # Missing required field
            Folder(name="Test")
        
        with pytest.raises(ValidationError):
            # Missing required field
            File(filename="test.pdf")

    def test_model_field_types(self):
        """Test that field types are correctly enforced."""
        client = Client(name="Test Client")
        assert isinstance(client.id, str)
        assert isinstance(client.name, str)
        assert isinstance(client.created_at, datetime)
        assert isinstance(client.contact_info, dict)
        assert isinstance(client.extracted_metadata, dict)

        folder = Folder(name="Test Folder", client_id="client123")
        assert isinstance(folder.id, str)
        assert isinstance(folder.total_files, int)
        assert isinstance(folder.processed_files, int)

        file = File(
            filename="test.pdf",
            folder_id="folder123",
            client_id="client123",
            file_path="/path/to/file",
            file_size=1024,
            file_type="application/pdf"
        )
        assert isinstance(file.file_size, int)
        assert isinstance(file.chunks, list)
        assert isinstance(file.metadata, dict)
