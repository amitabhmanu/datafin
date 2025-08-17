"""
Tests for ConfigurationService in the DataFin application.
"""

import pytest
import json
import os
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, mock_open, MagicMock
from backend.services.config_service import ConfigurationService


class TestConfigurationService:
    """Test cases for ConfigurationService."""

    @pytest.fixture
    def temp_config_dir(self):
        """Create a temporary directory for testing."""
        temp_dir = tempfile.mkdtemp()
        yield Path(temp_dir)
        shutil.rmtree(temp_dir)

    @pytest.fixture
    def mock_env_file(self, temp_config_dir):
        """Create a mock .env file."""
        env_file = temp_config_dir / ".env"
        env_content = """
        REACT_APP_API_BASE_URL=http://test-api:5001
        BACKEND_PORT=5002
        REACT_APP_MAX_FILE_SIZE=104857600
        LLM_TEMPERATURE=0.5
        """
        env_file.write_text(env_content)
        return env_file

    @pytest.fixture
    def mock_config_file(self, temp_config_dir):
        """Create a mock config file."""
        config_file = temp_config_dir / "config" / "app_config.json"
        config_file.parent.mkdir(exist_ok=True)
        config_content = {
            "custom_setting": "test_value",
            "nested": {"key": "value"}
        }
        config_file.write_text(json.dumps(config_content))
        return config_file

    def test_configuration_service_initialization(self, temp_config_dir):
        """Test ConfigurationService initialization."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            assert service.config_dir == temp_config_dir / "config"
            assert service.env_file == temp_config_dir / ".env"
            assert service.config_file == temp_config_dir / "config" / "app_config.json"
            assert service.backup_dir == temp_config_dir / "config" / "backups"

    def test_load_configuration_with_env_file(self, temp_config_dir, mock_env_file):
        """Test configuration loading with environment file."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            config = service.load_configuration()
            
            assert config['REACT_APP_API_BASE_URL'] == 'http://test-api:5001'
            assert config['BACKEND_PORT'] == 5002
            assert config['REACT_APP_MAX_FILE_SIZE'] == 104857600
            assert config['LLM_TEMPERATURE'] == 0.5

    def test_load_configuration_with_config_file(self, temp_config_dir, mock_config_file):
        """Test configuration loading with config file."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            config = service.load_configuration()
            
            assert config['custom_setting'] == 'test_value'
            assert config['nested']['key'] == 'value'

    def test_load_configuration_environment_override(self, temp_config_dir, mock_env_file, mock_config_file):
        """Test that environment variables override config file values."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            config = service.load_configuration()
            
            # Environment should override config file
            assert config['REACT_APP_API_BASE_URL'] == 'http://test-api:5001'
            assert config['custom_setting'] == 'test_value'

    def test_load_configuration_default_values(self, temp_config_dir):
        """Test configuration loading with default values."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            config = service.load_configuration()
            
            # Test that configuration has expected structure
            assert 'REACT_APP_API_BASE_URL' in config
            assert 'BACKEND_PORT' in config
            assert 'FRONTEND_PORT' in config
            assert 'REACT_APP_MAX_FILE_SIZE' in config
            
            # Test that values are not empty
            assert config['REACT_APP_API_BASE_URL'] is not None
            assert config['BACKEND_PORT'] is not None
            assert config['FRONTEND_PORT'] is not None

    def test_load_configuration_missing_files(self, temp_config_dir):
        """Test configuration loading when files are missing."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            config = service.load_configuration()
            
            # Test that configuration has expected structure even when files are missing
            assert 'REACT_APP_API_BASE_URL' in config
            assert 'BACKEND_PORT' in config
            assert 'FRONTEND_PORT' in config
            assert 'REACT_APP_MAX_FILE_SIZE' in config
            
            # Test that values are not empty
            assert config['REACT_APP_API_BASE_URL'] is not None
            assert config['BACKEND_PORT'] is not None
            assert config['FRONTEND_PORT'] is not None

    def test_get_env_config_boolean_values(self, temp_config_dir):
        """Test environment configuration boolean parsing."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            # Test with different boolean values
            with patch.dict(os.environ, {
                'REACT_APP_ENABLE_WEBSOCKET': 'false',
                'REACT_APP_ENABLE_REALTIME': 'true',
                'TEST_MODE': 'true'
            }):
                service = ConfigurationService()
                config = service.load_configuration()
                
                assert config['REACT_APP_ENABLE_WEBSOCKET'] is False
                assert config['REACT_APP_ENABLE_REALTIME'] is True
                assert config['TEST_MODE'] is True

    def test_get_env_config_numeric_values(self, temp_config_dir):
        """Test environment configuration numeric parsing."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            # Test with different numeric values
            with patch.dict(os.environ, {
                'BACKEND_PORT': '8000',
                'REACT_APP_MAX_FILE_SIZE': '209715200',
                'LLM_TEMPERATURE': '0.7'
            }):
                service = ConfigurationService()
                config = service.load_configuration()
                
                assert config['BACKEND_PORT'] == 8000
                assert config['REACT_APP_MAX_FILE_SIZE'] == 209715200
                assert config['LLM_TEMPERATURE'] == 0.7

    def test_get_configuration_method(self, temp_config_dir):
        """Test the get_configuration method."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            config = service.get_configuration()
            
            # Should return the loaded configuration
            assert isinstance(config, dict)
            assert 'REACT_APP_API_BASE_URL' in config

    def test_update_configuration(self, temp_config_dir):
        """Test configuration update functionality."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test updating configuration
            updates = {
                'REACT_APP_API_BASE_URL': 'http://new-api:5001',
                'BACKEND_PORT': 8000,
                'custom_setting': 'updated_value'
            }
            
            result = service.update_configuration(updates)
            assert isinstance(result, dict)
            assert result['REACT_APP_API_BASE_URL'] == 'http://new-api:5001'
            assert result['BACKEND_PORT'] == 8000
            assert result['custom_setting'] == 'updated_value'

    def test_update_configuration_validation(self, temp_config_dir):
        """Test configuration update validation."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test with invalid updates
            invalid_updates = {
                'INVALID_KEY': 'value',
                'BACKEND_PORT': 'not_a_number'
            }
            
            # Should raise ValueError for invalid updates
            with pytest.raises(ValueError) as exc_info:
                service.update_configuration(invalid_updates)
            
            # Verify error message contains validation details
            error_msg = str(exc_info.value)
            assert 'Configuration validation failed' in error_msg
            assert 'BACKEND_PORT must be a valid integer' in error_msg

    def test_backup_configuration(self, temp_config_dir):
        """Test configuration backup functionality."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test backup creation
            backup_path = service.backup_configuration()
            assert backup_path is not None
            assert Path(backup_path).exists()

    def test_restore_configuration(self, temp_config_dir):
        """Test configuration restore functionality."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Create a backup first
            backup_path = service.backup_configuration()
            
            # Test restore
            result = service.restore_configuration(backup_path)
            assert result is True

    def test_restore_configuration_invalid_backup(self, temp_config_dir):
        """Test configuration restore with invalid backup."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test restore with non-existent backup
            with pytest.raises(FileNotFoundError) as exc_info:
                service.restore_configuration("invalid_backup.json")
            
            # Verify error message
            error_msg = str(exc_info.value)
            assert 'Backup file not found: invalid_backup.json' in error_msg

    def test_validate_configuration(self, temp_config_dir):
        """Test configuration validation."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test valid configuration
            config = service.get_configuration()
            validation_result = service.validate_current_configuration()
            assert validation_result['is_valid'] is True

    def test_validate_configuration_missing_required(self, temp_config_dir):
        """Test configuration validation with missing required fields."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Mock load_configuration to return config with missing required fields
            with patch.object(service, 'load_configuration') as mock_load:
                mock_load.return_value = {
                    'REACT_APP_API_BASE_URL': 'http://localhost:5001'
                    # Missing BACKEND_PORT and FRONTEND_PORT
                }
                
                validation_result = service.validate_current_configuration()
                assert validation_result['is_valid'] is False
                assert len(validation_result['errors']) > 0
                assert any('Missing required field: BACKEND_PORT' in error for error in validation_result['errors'])
                assert any('Missing required field: FRONTEND_PORT' in error for error in validation_result['errors'])

    def test_get_configuration_section(self, temp_config_dir):
        """Test getting configuration sections."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test getting API configuration
            api_config = service.get_configuration_section('api')
            assert isinstance(api_config, dict)
            assert 'REACT_APP_API_BASE_URL' in api_config

    def test_reset_configuration(self, temp_config_dir):
        """Test configuration reset functionality."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test reset
            result = service.reset_configuration()
            assert result is True

    def test_export_configuration(self, temp_config_dir):
        """Test configuration export functionality."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test export
            export_content = service.export_configuration()
            
            # Verify export content
            assert export_content is not None
            assert isinstance(export_content, str)
            assert 'REACT_APP_API_BASE_URL=' in export_content
            assert 'BACKEND_PORT=' in export_content
            assert 'FRONTEND_PORT=' in export_content
            
            # Verify it's in environment file format
            lines = export_content.split('\n')
            assert len(lines) > 0
            for line in lines:
                if line.strip():
                    assert '=' in line

    def test_import_configuration(self, temp_config_dir):
        """Test configuration import functionality."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Create a test import file
            import_file = temp_config_dir / "test_import.json"
            import_config = {
                'REACT_APP_API_BASE_URL': 'http://imported-api:5001',
                'BACKEND_PORT': 9000,
                'FRONTEND_PORT': 4000,
                'IMPORTED_SETTING': 'imported_value'
            }
            with open(import_file, 'w') as f:
                json.dump(import_config, f)
            
            # Test import
            result = service.import_configuration(str(import_file))
            
            # Verify import was successful
            assert result is True
            
            # Verify configuration was updated
            config = service.get_configuration()
            assert config['REACT_APP_API_BASE_URL'] == 'http://imported-api:5001'
            assert config['BACKEND_PORT'] == 9000
            assert config['FRONTEND_PORT'] == 4000
            assert config['IMPORTED_SETTING'] == 'imported_value'

    def test_import_configuration_invalid_file(self, temp_config_dir):
        """Test configuration import with invalid file."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test import with non-existent file
            with pytest.raises(FileNotFoundError) as exc_info:
                service.import_configuration("invalid_import.json")
            
            # Verify error message
            error_msg = str(exc_info.value)
            assert 'Import file not found: invalid_import.json' in error_msg

    def test_configuration_persistence(self, temp_config_dir):
        """Test that configuration changes persist."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Test configuration persistence
            updates = {
                'REACT_APP_API_BASE_URL': 'http://persistent-api:5001',
                'BACKEND_PORT': 9000
            }
            
            result = service.update_configuration(updates)
            assert isinstance(result, dict)
            assert result['REACT_APP_API_BASE_URL'] == 'http://persistent-api:5001'
            assert result['BACKEND_PORT'] == 9000

    def test_error_handling_file_not_found(self, temp_config_dir):
        """Test error handling when files are not found."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            service = ConfigurationService()
            
            # Should handle missing files gracefully
            config = service.load_configuration()
            assert isinstance(config, dict)

    def test_error_handling_invalid_json(self, temp_config_dir):
        """Test error handling with invalid JSON."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            # Create invalid JSON file
            config_file = temp_config_dir / "config" / "app_config.json"
            config_file.parent.mkdir(exist_ok=True)
            config_file.write_text("invalid json content")
            
            service = ConfigurationService()
            
            # Should handle invalid JSON gracefully
            config = service.load_configuration()
            assert isinstance(config, dict)

    def test_environment_variable_priority(self, temp_config_dir):
        """Test that environment variables take priority over config file."""
        with patch('backend.services.config_service.Path') as mock_path:
            mock_path.return_value = temp_config_dir
            mock_path.side_effect = lambda x: temp_config_dir / x
            
            # Create config file with one value
            config_file = temp_config_dir / "config" / "app_config.json"
            config_file.parent.mkdir(exist_ok=True)
            config_file.write_text('{"REACT_APP_API_BASE_URL": "http://config-file:5001"}')
            
            # Set environment variable with different value
            with patch.dict(os.environ, {'REACT_APP_API_BASE_URL': 'http://env-var:5001'}):
                service = ConfigurationService()
                config = service.load_configuration()
                
                # Environment should take priority
                assert config['REACT_APP_API_BASE_URL'] == 'http://env-var:5001'
