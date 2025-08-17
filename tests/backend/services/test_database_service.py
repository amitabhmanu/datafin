"""
Tests for database service.
"""
import pytest
import sqlite3
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from pathlib import Path

from backend.services.database_service import DatabaseService
from backend.models.enhanced_models import Client, Folder, File, BatchJob


class TestDatabaseService:
    """Test cases for DatabaseService."""
    
    @pytest.fixture
    def db_service(self, test_db_path):
        """Create a database service instance for testing."""
        service = DatabaseService(test_db_path)
        service.init_database()
        return service
    
    @pytest.fixture
    def sample_client(self, sample_client_data):
        """Create a sample client instance."""
        return Client(**sample_client_data)
    
    @pytest.fixture
    def sample_folder(self, sample_folder_data):
        """Create a sample folder instance."""
        return Folder(**sample_folder_data)
    
    @pytest.fixture
    def sample_file(self, sample_file_data):
        """Create a sample file instance."""
        return File(**sample_file_data)
    
    @pytest.fixture
    def sample_batch_job(self, sample_batch_job_data):
        """Create a sample batch job instance."""
        return BatchJob(**sample_batch_job_data)
    
    def test_init_database(self, test_db_path):
        """Test database initialization."""
        service = DatabaseService(test_db_path)
        service.init_database()
        
        # Check if database file exists
        assert Path(test_db_path).exists()
        
        # Check if tables are created
        with sqlite3.connect(test_db_path) as conn:
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            
            expected_tables = ['clients', 'folders', 'files', 'batch_jobs', 'processing_logs']
            for table in expected_tables:
                assert table in tables
    
    def test_create_client(self, db_service, sample_client):
        """Test client creation."""
        created_client = db_service.create_client(sample_client)
        
        assert created_client.id == sample_client.id
        assert created_client.name == sample_client.name
        assert created_client.gstin == sample_client.gstin
        
        # Verify client exists in database
        retrieved_client = db_service.get_client(sample_client.id)
        assert retrieved_client is not None
        assert retrieved_client.name == sample_client.name
    
    def test_get_client(self, db_service, sample_client):
        """Test client retrieval."""
        # Create client first
        db_service.create_client(sample_client)
        
        # Retrieve client
        retrieved_client = db_service.get_client(sample_client.id)
        
        assert retrieved_client is not None
        assert retrieved_client.id == sample_client.id
        assert retrieved_client.name == sample_client.name
    
    def test_get_client_not_found(self, db_service):
        """Test client retrieval when not found."""
        retrieved_client = db_service.get_client("non-existent-id")
        assert retrieved_client is None
    
    def test_get_clients(self, db_service, sample_client):
        """Test client list retrieval."""
        # Create multiple clients
        client1 = sample_client
        client2 = Client(
            id="test-client-456",
            name="Another Test Corp",
            gstin="27ANOT1234B2Z6",
            pan="ANOT1234B",
            address="456 Another Street",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        
        db_service.create_client(client1)
        db_service.create_client(client2)
        
        # Get clients list
        clients_list = db_service.get_clients()
        
        assert clients_list.total >= 2
        assert len(clients_list.clients) >= 2
        
        # Check if our test clients are in the list
        client_names = [client.name for client in clients_list.clients]
        assert "Test Corporation Ltd." in client_names
        assert "Another Test Corp" in client_names
    
    def test_update_client(self, db_service, sample_client):
        """Test client update."""
        # Create client first
        db_service.create_client(sample_client)
        
        # Update client
        updated_client = db_service.update_client(
            sample_client.id,
            name="Updated Test Corp",
            address="Updated Address"
        )
        
        assert updated_client is not None
        assert updated_client.name == "Updated Test Corp"
        assert updated_client.address == "Updated Address"
        
        # Verify update in database
        retrieved_client = db_service.get_client(sample_client.id)
        assert retrieved_client.name == "Updated Test Corp"
    
    def test_delete_client(self, db_service, sample_client):
        """Test client deletion."""
        # Create client first
        db_service.create_client(sample_client)
        
        # Verify client exists
        assert db_service.get_client(sample_client.id) is not None
        
        # Delete client
        db_service.delete_client(sample_client.id)
        
        # Verify client is deleted
        assert db_service.get_client(sample_client.id) is None
    
    def test_create_folder(self, db_service, sample_folder):
        """Test folder creation."""
        # Create client first (folder needs client)
        client = Client(
            id=sample_folder.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        db_service.create_client(client)
        
        # Create folder
        created_folder = db_service.create_folder(sample_folder)
        
        assert created_folder.id == sample_folder.id
        assert created_folder.name == sample_folder.name
        assert created_folder.client_id == sample_folder.client_id
        
        # Verify folder exists in database
        retrieved_folder = db_service.get_folder(sample_folder.id)
        assert retrieved_folder is not None
        assert retrieved_folder.name == sample_folder.name
    
    def test_get_folder(self, db_service, sample_folder):
        """Test folder retrieval."""
        # Create client and folder first
        client = Client(
            id=sample_folder.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        db_service.create_client(client)
        db_service.create_folder(sample_folder)
        
        # Retrieve folder
        retrieved_folder = db_service.get_folder(sample_folder.id)
        
        assert retrieved_folder is not None
        assert retrieved_folder.id == sample_folder.id
        assert retrieved_folder.name == sample_folder.name
    
    def test_get_folders(self, db_service, sample_folder):
        """Test folder list retrieval."""
        # Create client and folder first
        client = Client(
            id=sample_folder.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        db_service.create_client(client)
        db_service.create_folder(sample_folder)
        
        # Get folders list
        folders_list = db_service.get_folders()
        
        assert folders_list.total >= 1
        assert len(folders_list.folders) >= 1
        
        # Check if our test folder is in the list
        folder_names = [folder.name for folder in folders_list.folders]
        assert "Test Financial Documents" in folder_names
    
    def test_create_file(self, db_service, sample_file):
        """Test file creation."""
        # Create client and folder first
        client = Client(
            id=sample_file.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        folder = Folder(
            id=sample_file.folder_id,
            name="Test Folder",
            client_id=sample_file.client_id,
            description="Test folder",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="active",
            total_files=0,
            processed_files=0
        )
        
        db_service.create_client(client)
        db_service.create_folder(folder)
        
        # Create file
        created_file = db_service.create_file(sample_file)
        
        assert created_file.id == sample_file.id
        assert created_file.filename == sample_file.filename
        assert created_file.folder_id == sample_file.folder_id
        
        # Verify file exists in database
        retrieved_file = db_service.get_file(sample_file.id)
        assert retrieved_file is not None
        assert retrieved_file.filename == sample_file.filename
    
    def test_get_file(self, db_service, sample_file):
        """Test file retrieval."""
        # Create client, folder, and file first
        client = Client(
            id=sample_file.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        folder = Folder(
            id=sample_file.folder_id,
            name="Test Folder",
            client_id=sample_file.client_id,
            description="Test folder",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="active",
            total_files=0,
            processed_files=0
        )
        
        db_service.create_client(client)
        db_service.create_folder(folder)
        db_service.create_file(sample_file)
        
        # Retrieve file
        retrieved_file = db_service.get_file(sample_file.id)
        
        assert retrieved_file is not None
        assert retrieved_file.id == sample_file.id
        assert retrieved_file.filename == sample_file.filename
    
    def test_get_files(self, db_service, sample_file):
        """Test file list retrieval."""
        # Create client, folder, and file first
        client = Client(
            id=sample_file.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        folder = Folder(
            id=sample_file.folder_id,
            name="Test Folder",
            client_id=sample_file.client_id,
            description="Test folder",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="active",
            total_files=0,
            processed_files=0
        )
        
        db_service.create_client(client)
        db_service.create_folder(folder)
        db_service.create_file(sample_file)
        
        # Get files list
        files_list = db_service.get_files(sample_file.folder_id)
        
        assert len(files_list) >= 1
        
        # Check if our test file is in the list
        file_names = [file['filename'] for file in files_list]
        assert "test_document.pdf" in file_names
    
    def test_create_batch_job(self, db_service, sample_batch_job):
        """Test batch job creation."""
        # Create client and folder first
        client = Client(
            id=sample_batch_job.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        folder = Folder(
            id=sample_batch_job.folder_id,
            name="Test Folder",
            client_id=sample_batch_job.client_id,
            description="Test folder",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="active",
            total_files=0,
            processed_files=0
        )
        
        db_service.create_client(client)
        db_service.create_folder(folder)
        
        # Create batch job
        created_job = db_service.create_batch_job(sample_batch_job)
        
        assert created_job.id == sample_batch_job.id
        assert created_job.status == sample_batch_job.status
        assert created_job.total_files == sample_batch_job.total_files
        
        # Verify batch job exists in database
        retrieved_job = db_service.get_batch_job(sample_batch_job.id)
        assert retrieved_job is not None
        assert retrieved_job.status == sample_batch_job.status
    
    def test_get_batch_job(self, db_service, sample_batch_job):
        """Test batch job retrieval."""
        # Create client, folder, and batch job first
        client = Client(
            id=sample_batch_job.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        folder = Folder(
            id=sample_batch_job.folder_id,
            name="Test Folder",
            client_id=sample_batch_job.client_id,
            description="Test folder",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="active",
            total_files=0,
            processed_files=0
        )
        
        db_service.create_client(client)
        db_service.create_folder(folder)
        db_service.create_batch_job(sample_batch_job)
        
        # Retrieve batch job
        retrieved_job = db_service.get_batch_job(sample_batch_job.id)
        
        assert retrieved_job is not None
        assert retrieved_job.id == sample_batch_job.id
        assert retrieved_job.status == sample_batch_job.status
    
    def test_get_batch_jobs(self, db_service, sample_batch_job):
        """Test batch jobs list retrieval."""
        # Create client, folder, and batch job first
        client = Client(
            id=sample_batch_job.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        folder = Folder(
            id=sample_batch_job.folder_id,
            name="Test Folder",
            client_id=sample_batch_job.client_id,
            description="Test folder",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="active",
            total_files=0,
            processed_files=0
        )
        
        db_service.create_client(client)
        db_service.create_folder(folder)
        db_service.create_batch_job(sample_batch_job)
        
        # Get batch jobs list
        jobs_list = db_service.get_batch_jobs()
        
        assert len(jobs_list.batches) >= 1
        
        # Check if our test job is in the list
        job_ids = [job.id for job in jobs_list.batches]
        assert sample_batch_job.id in job_ids
    
    def test_update_batch_job(self, db_service, sample_batch_job):
        """Test batch job update."""
        # Create client, folder, and batch job first
        client = Client(
            id=sample_batch_job.client_id,
            name="Test Client",
            gstin="27TEST1234A1Z5",
            pan="TEST1234A",
            address="Test Address",
            contact_info={},
            created_at=datetime.now(),
            updated_at=datetime.now(),
            source_document_id=None,
            extracted_metadata={}
        )
        folder = Folder(
            id=sample_batch_job.folder_id,
            name="Test Folder",
            client_id=sample_batch_job.client_id,
            description="Test folder",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status="active",
            total_files=0,
            processed_files=0
        )
        
        db_service.create_client(client)
        db_service.create_folder(folder)
        db_service.create_batch_job(sample_batch_job)
        
        # Update batch job
        updates = {
            'status': 'processing',
            'processed_files': 1
        }
        updated_job = db_service.update_batch_job(
            sample_batch_job.id,
            updates
        )
        
        assert updated_job is not None
        assert updated_job.status == "processing"
        assert updated_job.processed_files == 1
        
        # Verify update in database
        retrieved_job = db_service.get_batch_job(sample_batch_job.id)
        assert retrieved_job.status == "processing"
    
    def test_json_serialization(self, db_service):
        """Test JSON serialization and deserialization."""
        test_data = {
            "key1": "value1",
            "key2": 123,
            "key3": ["item1", "item2"],
            "key4": {"nested": "data"}
        }
        
        # Test serialization
        serialized = db_service._json_serialize(test_data)
        assert isinstance(serialized, str)
        
        # Test deserialization
        deserialized = db_service._json_deserialize(serialized)
        assert deserialized == test_data
        
        # Test deserialization with None
        assert db_service._json_deserialize(None) == {}
        
        # Test deserialization with invalid JSON
        assert db_service._json_deserialize("invalid json") == {}
    
    def test_connection_management(self, db_service):
        """Test database connection management."""
        # Test getting connection
        conn = db_service._get_connection()
        assert conn is not None
        
        # Test connection is working
        cursor = conn.execute("SELECT 1")
        result = cursor.fetchone()
        assert result[0] == 1
        
        conn.close()
    
    def test_database_cleanup(self, db_service, sample_client):
        """Test database cleanup operations."""
        # Create some test data
        db_service.create_client(sample_client)
        
        # Verify data exists
        assert db_service.get_client(sample_client.id) is not None
        
        # Test cleanup (this would be called during teardown)
        # The actual cleanup is handled by pytest fixtures
    
    @pytest.mark.parametrize("invalid_id", ["", None, "invalid-uuid"])
    def test_invalid_id_handling(self, db_service, invalid_id):
        """Test handling of invalid IDs."""
        # Test getting client with invalid ID
        result = db_service.get_client(invalid_id)
        assert result is None
        
        # Test getting folder with invalid ID
        result = db_service.get_folder(invalid_id)
        assert result is None
        
        # Test getting file with invalid ID
        result = db_service.get_file(invalid_id)
        assert result is None
        
        # Test getting batch job with invalid ID
        result = db_service.get_batch_job(invalid_id)
        assert result is None
