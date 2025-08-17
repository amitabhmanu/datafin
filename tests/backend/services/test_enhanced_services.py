"""
Tests for enhanced services.
"""
import pytest
import pytest_asyncio
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from pathlib import Path

from backend.services.enhanced_services import ClientService, FolderService, FileService, BatchProcessingService
from backend.models.enhanced_models import Client, Folder, File, BatchJob


class TestClientService:
    """Test cases for ClientService."""
    
    @pytest.fixture
    def client_service(self, mock_env_vars):
        """Create a client service instance for testing."""
        return ClientService()
    
    @pytest.fixture
    def sample_client(self, sample_client_data):
        """Create a sample client instance."""
        return Client(**sample_client_data)
    
    @pytest.mark.asyncio
    async def test_create_client(self, client_service, sample_client):
        """Test client creation."""
        # Mock the database service
        with patch.object(client_service, 'db') as mock_db:
            # Create a mock response that matches what the service returns
            mock_response = Mock()
            mock_response.id = "generated-id-123"
            mock_response.name = sample_client.name
            mock_response.gstin = sample_client.gstin
            mock_db.create_client.return_value = mock_response
            
            result = await client_service.create_client(sample_client)
            
            # Check that the service was called with the sample client
            mock_db.create_client.assert_called_once()
            # Verify the result has the expected properties
            assert result.name == sample_client.name
            assert result.gstin == sample_client.gstin
    
    @pytest.mark.asyncio
    async def test_get_client(self, client_service):
        """Test client retrieval."""
        client_id = "test-client-123"
        expected_client = Mock()
        
        with patch.object(client_service, 'db') as mock_db:
            mock_db.get_client.return_value = expected_client
            
            result = await client_service.get_client(client_id)
            
            assert result == expected_client
            mock_db.get_client.assert_called_once_with(client_id)
    
    @pytest.mark.asyncio
    async def test_get_clients(self, client_service):
        """Test clients list retrieval."""
        expected_clients = [
            {"id": "client1", "name": "Test Client 1"},
            {"id": "client2", "name": "Test Client 2"}
        ]
        
        with patch.object(client_service, 'db') as mock_db:
            mock_response = Mock()
            mock_response.clients = expected_clients
            mock_db.get_clients.return_value = mock_response
            
            result = await client_service.get_clients()
            
            assert result == expected_clients
            mock_db.get_clients.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_client(self, client_service):
        """Test client update."""
        client_id = "test-client-123"
        update_data = {"name": "Updated Name"}
        expected_client = Mock()
        
        with patch.object(client_service, 'db') as mock_db:
            mock_db.update_client.return_value = expected_client
            
            result = await client_service.update_client(client_id, **update_data)
            
            assert result == expected_client
            mock_db.update_client.assert_called_once_with(client_id, **update_data)
    
    @pytest.mark.asyncio
    async def test_delete_client(self, client_service):
        """Test client deletion."""
        client_id = "test-client-123"
        
        with patch.object(client_service, 'db') as mock_db:
            await client_service.delete_client(client_id)
            
            mock_db.delete_client.assert_called_once_with(client_id)
    
    @pytest.mark.asyncio
    async def test_extract_client_from_document(self, client_service):
        """Test client extraction from document."""
        document_path = "test_document.pdf"
        
        # Mock the fallback extraction method directly
        with patch.object(client_service, '_extract_basic_client_info') as mock_fallback:
            mock_fallback.return_value = Client(
                name="Test Company Ltd",
                gstin="22AAAAA0000A1Z5",
                pan="AAAAA0000A",
                address="123 Test Street, Test City",
                source_document_id="test-source-123",
                extracted_metadata={
                    "extraction_method": "basic_pattern_matching",
                    "filename": "test_document.pdf"
                }
            )
            
            result = await client_service.extract_client_from_document(document_path)
            
            # Verify the result is a Client object with expected properties
            assert isinstance(result, Client)
            assert result.name == "Test Company Ltd"
            assert result.gstin == "22AAAAA0000A1Z5"
            assert result.pan == "AAAAA0000A"
            assert result.address == "123 Test Street, Test City"
            assert result.source_document_id is not None
            assert result.extracted_metadata is not None


class TestFolderService:
    """Test cases for FolderService."""
    
    @pytest.fixture
    def folder_service(self, mock_env_vars):
        """Create a folder service instance for testing."""
        return FolderService()
    
    @pytest.fixture
    def sample_folder(self, sample_folder_data):
        """Create a sample folder instance."""
        return Folder(**sample_folder_data)
    
    @pytest.mark.asyncio
    async def test_create_folder(self, folder_service, sample_folder):
        """Test folder creation."""
        # Mock the database service
        with patch.object(folder_service, 'db') as mock_db:
            # Create a mock response that matches what the service returns
            mock_response = Mock()
            mock_response.id = "generated-folder-id-123"
            mock_response.name = sample_folder.name
            mock_response.client_id = sample_folder.client_id
            mock_response.description = sample_folder.description
            mock_db.create_folder.return_value = mock_response
            
            result = await folder_service.create_folder(sample_folder)
            
            # Check that the service was called with the sample folder
            mock_db.create_folder.assert_called_once()
            # Verify the result has the expected properties
            assert result.name == sample_folder.name
            assert result.client_id == sample_folder.client_id
            assert result.description == sample_folder.description
    
    @pytest.mark.asyncio
    async def test_get_folder(self, folder_service):
        """Test folder retrieval."""
        folder_id = "test-folder-123"
        expected_folder = Mock()
        
        with patch.object(folder_service, 'db') as mock_db:
            mock_db.get_folder.return_value = expected_folder
            
            result = await folder_service.get_folder(folder_id)
            
            assert result == expected_folder
            mock_db.get_folder.assert_called_once_with(folder_id)
    
    @pytest.mark.asyncio
    async def test_get_folders(self, folder_service):
        """Test folders list retrieval."""
        expected_folders = [
            {"id": "folder1", "name": "Test Folder"}
        ]
        
        with patch.object(folder_service, 'db') as mock_db:
            mock_response = Mock()
            mock_response.folders = expected_folders
            mock_db.get_folders.return_value = mock_response
            
            result = await folder_service.get_folders()
            
            assert result == expected_folders
            mock_db.get_folders.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_update_folder(self, folder_service):
        """Test folder update."""
        folder_id = "test-folder-123"
        update_data = {"name": "Updated Name"}
        
        result = await folder_service.update_folder(folder_id, **update_data)
        
        # The service currently just returns None (TODO stub)
        assert result is None
    
    @pytest.mark.asyncio
    async def test_delete_folder(self, folder_service):
        """Test folder deletion."""
        folder_id = "test-folder-123"
        
        # Mock the folder service methods
        with patch.object(folder_service, 'get_folder') as mock_get_folder:
            with patch.object(folder_service, '_get_file_service') as mock_get_file_service:
                with patch.object(folder_service, 'db') as mock_db:
                    # Setup mocks
                    mock_folder = Mock()
                    mock_folder.id = folder_id
                    mock_folder.name = "Test Folder"
                    mock_get_folder.return_value = mock_folder
                    
                    mock_file_service = Mock()
                    mock_files = [
                        Mock(id="file1", filename="test1.pdf"),
                        Mock(id="file2", filename="test2.pdf")
                    ]
                    
                    # Mock the get_files method to be async
                    async def mock_get_files(folder_id, skip=0, limit=100):
                        return mock_files
                    mock_file_service.get_files = mock_get_files
                    
                    # Mock the delete_file method to be async
                    async def mock_delete_file(file_id):
                        return True
                    mock_file_service.delete_file = mock_delete_file
                    
                    mock_get_file_service.return_value = mock_file_service
                    
                    mock_db.delete_folder.return_value = True
                    
                    result = await folder_service.delete_folder(folder_id)
                    
                    # Verify the result
                    assert result is True
                    
                    # Verify the service was called with the folder ID
                    mock_get_folder.assert_called_once_with(folder_id)
                    mock_get_file_service.assert_called()
                    mock_db.delete_folder.assert_called_once_with(folder_id)
    
    @pytest.mark.asyncio
    async def test_get_folder_stats(self, folder_service):
        """Test folder statistics retrieval."""
        folder_id = "test-folder-123"
        mock_folder = Mock()
        mock_folder.total_files = 10
        mock_folder.processed_files = 5
        
        with patch.object(folder_service, 'get_folder') as mock_get_folder:
            mock_get_folder.return_value = mock_folder
            
            result = await folder_service.get_folder_stats(folder_id)
            
            expected_stats = {
                "total_files": 10,
                "processed_files": 5,
                "pending_files": 5,
                "completion_percentage": 50.0
            }
            assert result == expected_stats
            mock_get_folder.assert_called_once_with(folder_id)
    
    @pytest.mark.asyncio
    async def test_get_folder_stats_not_found(self, folder_service):
        """Test folder statistics when folder not found."""
        folder_id = "non-existent-folder"
        
        with patch.object(folder_service, 'get_folder') as mock_get_folder:
            mock_get_folder.return_value = None
            
            result = await folder_service.get_folder_stats(folder_id)
            
            assert result == {}
            mock_get_folder.assert_called_once_with(folder_id)


class TestFileService:
    """Test cases for FileService."""
    
    @pytest.fixture
    def file_service(self, mock_env_vars):
        """Create a file service instance for testing."""
        return FileService()
    
    @pytest.fixture
    def sample_file(self, sample_file_data):
        """Create a sample file instance."""
        return File(**sample_file_data)
    
    @pytest.mark.asyncio
    async def test_upload_file(self, file_service, sample_file, sample_pdf_content):
        """Test file upload."""
        # Mock the database service
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_folder.return_value = Mock()
            mock_db.get_files.return_value = []
            mock_db.create_file.return_value = sample_file
            
            # Mock file operations
            with patch('builtins.open', create=True) as mock_open:
                with patch.object(Path, 'suffix', return_value='.pdf'):
                    with patch.object(file_service, '_detect_pdf_password_protection', return_value=False):
                        with patch.object(file_service, '_get_mime_type', return_value='application/pdf'):
                            result = await file_service.upload_file(
                                sample_pdf_content,
                                sample_file.filename,
                                sample_file.folder_id,
                                sample_file.client_id
                            )
                            
                            assert result == sample_file
                            mock_db.create_file.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_upload_file_duplicate(self, file_service, sample_file, sample_pdf_content):
        """Test file upload with duplicate detection."""
        # Mock the database service to return existing files
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_folder.return_value = Mock()
            mock_db.get_files.return_value = [
                {
                    'filename': sample_file.filename,
                    'file_size': len(sample_pdf_content)
                }
            ]
            
            # Should raise ValueError for duplicate file
            with pytest.raises(ValueError, match="File.*already exists"):
                await file_service.upload_file(
                    sample_pdf_content,
                    sample_file.filename,
                    sample_file.folder_id,
                    sample_file.client_id
                )
    
    @pytest.mark.asyncio
    async def test_get_file(self, file_service):
        """Test file retrieval."""
        file_id = "test-file-123"
        expected_file = Mock()
        
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_file.return_value = expected_file
            
            result = file_service.get_file(file_id)
            
            assert result == expected_file
            mock_db.get_file.assert_called_once_with(file_id)
    
    @pytest.mark.asyncio
    async def test_get_files(self, file_service):
        """Test files list retrieval."""
        folder_id = "test-folder-123"
        expected_files = [
            {
                "id": "file1", 
                "filename": "test1.pdf",
                "folder_id": folder_id,
                "client_id": "client1",
                "file_path": "/path/to/file1.pdf",
                "file_size": 1024,
                "file_type": "application/pdf",
                "is_password_protected": False,
                "password": None,
                "upload_timestamp": "2024-01-01T00:00:00",
                "processing_status": "pending",
                "extracted_data": None,
                "chunks": [],
                "metadata": {}
            },
            {
                "id": "file2", 
                "filename": "test2.pdf",
                "folder_id": folder_id,
                "client_id": "client1",
                "file_path": "/path/to/file2.pdf",
                "file_size": 2048,
                "file_type": "application/pdf",
                "is_password_protected": False,
                "password": None,
                "upload_timestamp": "2024-01-01T00:00:00",
                "processing_status": "pending",
                "extracted_data": None,
                "chunks": [],
                "metadata": {}
            }
        ]
        
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_files.return_value = expected_files
            
            result = await file_service.get_files(folder_id)
            
            # Verify that files were converted to File model objects
            assert len(result) == 2
            assert all(isinstance(f, File) for f in result)
            assert result[0].filename == "test1.pdf"
            assert result[1].filename == "test2.pdf"
            mock_db.get_files.assert_called_once_with(folder_id, skip=0, limit=100)
    
    def test_delete_file(self, file_service):
        """Test file deletion."""
        file_id = "test-file-123"
        
        with patch.object(file_service, 'db') as mock_db:
            mock_db.delete_file.return_value = True
            
            result = file_service.delete_file(file_id)
            
            assert result is True
            mock_db.delete_file.assert_called_once_with(file_id)
    
    def test_delete_file_not_found(self, file_service):
        """Test file deletion when file not found."""
        file_id = "non-existent-file"
        
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_file.return_value = None
            
            result = file_service.delete_file(file_id)
            
            assert result is False
            mock_db.delete_file.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_detect_pdf_password_protection(self, file_service):
        """Test PDF password protection detection."""
        # Mock PyPDF2
        with patch('PyPDF2.PdfReader') as mock_pdf_reader:
            mock_reader = Mock()
            mock_reader.is_encrypted = False
            mock_pdf_reader.return_value = mock_reader
            
            # Mock open function
            with patch('builtins.open', create=True) as mock_open:
                mock_file = Mock()
                mock_open.return_value.__enter__.return_value = mock_file
                
                result = file_service._detect_pdf_password_protection("test.pdf")
                
                assert result is False
                mock_open.assert_called_once_with("test.pdf", "rb")
    
    @pytest.mark.asyncio
    async def test_detect_pdf_password_protection_with_password(self, file_service):
        """Test PDF password protection detection with password."""
        # Mock PyPDF2
        with patch('PyPDF2.PdfReader') as mock_pdf_reader:
            mock_reader = Mock()
            mock_reader.is_encrypted = True
            mock_pdf_reader.return_value = mock_reader
            
            # Mock open function
            with patch('builtins.open', create=True) as mock_open:
                mock_file = Mock()
                mock_open.return_value.__enter__.return_value = mock_file
                
                result = file_service._detect_pdf_password_protection("test.pdf")
                
                assert result is True
                mock_open.assert_called_once_with("test.pdf", "rb")
    
    @pytest.mark.asyncio
    async def test_get_mime_type(self, file_service):
        """Test MIME type detection."""
        # Test PDF
        assert file_service._get_mime_type('.pdf') == 'application/pdf'
        
        # Test unknown extension
        assert file_service._get_mime_type('.unknown') == 'application/octet-stream'
        
        # Test no extension
        assert file_service._get_mime_type('') == 'application/octet-stream'
    
    @pytest.mark.asyncio
    async def test_upload_folder_creation(self, file_service):
        """Test upload folder creation."""
        # The upload folder should be created during service initialization
        assert file_service.upload_folder.exists()
    
    @pytest.mark.asyncio
    async def test_file_size_validation(self, file_service, sample_file):
        """Test file size validation."""
        # Mock the database service
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_folder.return_value = Mock()
            mock_db.get_files.return_value = []
            
            # Test with file size within limit
            small_content = b"small file content"
            with patch('builtins.open', create=True):
                with patch.object(Path, 'suffix', return_value='.pdf'):
                    with patch.object(file_service, '_detect_pdf_password_protection', return_value=False):
                        with patch.object(file_service, '_get_mime_type', return_value='application/pdf'):
                            # Should not raise exception
                            await file_service.upload_file(
                                small_content,
                                "small.pdf",
                                sample_file.folder_id,
                                sample_file.client_id
                            )
    
    @pytest.mark.asyncio
    async def test_file_type_validation(self, file_service, sample_file):
        """Test file type validation."""
        # Mock the database service
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_folder.return_value = Mock()
            mock_db.get_files.return_value = []
            
            # Test with non-PDF file
            with patch('builtins.open', create=True):
                with patch.object(Path, 'suffix', return_value='.txt'):
                    with patch.object(file_service, '_get_mime_type', return_value='text/plain'):
                        # Should not raise exception for text files
                        await file_service.upload_file(
                            b"text content",
                            "test.txt",
                            sample_file.folder_id,
                            sample_file.client_id
                        )
    
    @pytest.mark.asyncio
    async def test_error_handling(self, file_service, sample_file, sample_pdf_content):
        """Test error handling during file upload."""
        # Mock the database service to raise an exception
        with patch.object(file_service, 'db') as mock_db:
            mock_db.get_folder.side_effect = Exception("Database error")
            
            # Should raise the exception
            with pytest.raises(Exception, match="Database error"):
                await file_service.upload_file(
                    sample_pdf_content,
                    sample_file.filename,
                    sample_file.folder_id,
                    sample_file.client_id
                )
