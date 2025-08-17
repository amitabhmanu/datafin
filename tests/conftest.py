"""
Pytest configuration and fixtures for DataFin backend tests.
"""
import pytest
import os
import sys
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, patch

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Add backend to Python path
backend_path = project_root / "backend"
sys.path.insert(0, str(backend_path))

# Add src to Python path
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

# Add config to Python path
config_path = project_root / "config"
sys.path.insert(0, str(config_path))

@pytest.fixture
def test_db_path():
    """Create a temporary test database path for each test."""
    temp_dir = tempfile.mkdtemp()
    db_path = Path(temp_dir) / "test_datafin.db"
    yield str(db_path)
    shutil.rmtree(temp_dir)

@pytest.fixture
def test_chromadb_path():
    """Create a temporary ChromaDB path for each test."""
    temp_dir = tempfile.mkdtemp()
    chroma_path = Path(temp_dir) / "test_chromadb"
    yield str(chroma_path)
    shutil.rmtree(temp_dir)

@pytest.fixture
def test_upload_path():
    """Create a temporary upload directory for each test."""
    temp_dir = tempfile.mkdtemp()
    upload_path = Path(temp_dir) / "test_uploads"
    upload_path.mkdir(exist_ok=True)
    yield str(upload_path)
    shutil.rmtree(temp_dir)

@pytest.fixture
def mock_env_vars():
    """Mock environment variables for testing."""
    env_vars = {
        "OPENAI_API_KEY": "test_openai_key",
        "ANTHROPIC_API_KEY": "test_anthropic_key",
        "OPENAI_MODEL": "gpt-3.5-turbo",
        "ANTHROPIC_MODEL": "claude-3-sonnet-20240229",
        "LLM_TEMPERATURE": "0.1",
        "MAX_TOKENS_PER_REQUEST": "1000",
        "PREFER_PYMUPDF": "true",
        "DATABASE_PATH": "test_datafin.db",
        "CHROMADB_PATH": "test_chromadb/",
        "BACKEND_PORT": "5001",
        "FRONTEND_PORT": "3000",
        "MAX_FILE_SIZE": "52428800"
    }
    
    with patch.dict(os.environ, env_vars):
        yield env_vars

@pytest.fixture
def sample_pdf_content():
    """Sample PDF content for testing."""
    return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n/Pages 2 0 R\n>>\nendobj\n2 0 obj\n<<\n/Type /Pages\n/Kids [3 0 R]\n/Count 1\n>>\nendobj\n3 0 obj\n<<\n/Type /Page\n/Parent 2 0 R\n/MediaBox [0 0 612 792]\n/Contents 4 0 R\n>>\nendobj\n4 0 obj\n<<\n/Length 44\n>>\nstream\nBT\n/F1 12 Tf\n72 720 Td\n(Test PDF Content) Tj\nET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000111 00000 n \n0000000206 00000 n \ntrailer\n<<\n/Size 5\n/Root 1 0 R\n>>\nstartxref\n297\n%%EOF\n"

@pytest.fixture
def sample_client_data():
    """Sample client data for testing."""
    return {
        "id": "test-client-123",
        "name": "Test Corporation Ltd.",
        "gstin": "27TEST1234A1Z5",
        "pan": "TEST1234A",
        "address": "123 Test Street, Test City, Test State 123456",
        "contact_info": {
            "email": "test@testcorp.com",
            "phone": "+91-22-1234-5678",
            "contact_person": "Mr. Test User"
        },
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00",
        "source_document_id": None,
        "extracted_metadata": {}
    }

@pytest.fixture
def sample_folder_data():
    """Sample folder data for testing."""
    return {
        "id": "test-folder-123",
        "name": "Test Financial Documents",
        "client_id": "test-client-123",
        "description": "Test folder for financial documents",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00",
        "status": "active",
        "total_files": 0,
        "processed_files": 0
    }

@pytest.fixture
def sample_file_data():
    """Sample file data for testing."""
    return {
        "id": "test-file-123",
        "filename": "test_document.pdf",
        "folder_id": "test-folder-123",
        "client_id": "test-client-123",
        "file_path": "test_uploads/test_document.pdf",
        "file_size": 1024,
        "file_type": "application/pdf",
        "is_password_protected": False,
        "password": None,
        "upload_timestamp": "2024-01-01T00:00:00",
        "processing_status": "pending",
        "extracted_data": None,
        "chunks": [],
        "metadata": {}
    }

@pytest.fixture
def sample_batch_job_data():
    """Sample batch job data for testing."""
    return {
        "id": "test-batch-123",
        "folder_id": "test-folder-123",
        "client_id": "test-client-123",
        "status": "pending",
        "total_files": 1,
        "processed_files": 0,
        "failed_files": 0,
        "created_at": "2024-01-01T00:00:00",
        "started_at": None,
        "completed_at": None,
        "logs": [],
        "errors": []
    }

@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client for testing."""
    mock_client = Mock()
    mock_client.chat.completions.create.return_value.choices[0].message.content = "Test response from OpenAI"
    return mock_client

@pytest.fixture
def mock_anthropic_client():
    """Mock Anthropic client for testing."""
    mock_client = Mock()
    mock_client.messages.create.return_value.content[0].text = "Test response from Anthropic"
    return mock_client

@pytest.fixture
def mock_chromadb_client():
    """Mock ChromaDB client for testing."""
    mock_client = Mock()
    mock_collection = Mock()
    mock_client.create_collection.return_value = mock_collection
    mock_client.get_collection.return_value = mock_collection
    return mock_client

@pytest.fixture
def mock_websocket_manager():
    """Mock WebSocket manager for testing."""
    mock_manager = Mock()
    mock_manager.send_message = Mock()
    mock_manager.broadcast = Mock()
    return mock_manager
