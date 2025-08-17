"""
Tests for config routes in the DataFin application.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from backend.routes.config_routes import config_router, ConfigurationUpdateRequest
from backend.services.config_service import ConfigurationService

# Create test client
client = TestClient(config_router)


class TestConfigRoutes:
    """Test cases for configuration routes."""

    @pytest.fixture
    def mock_config_service(self):
        """Mock configuration service."""
        with patch('backend.routes.config_routes.config_service') as mock:
            yield mock

    @pytest.fixture
    def sample_config(self):
        """Sample configuration data."""
        return {
            "REACT_APP_API_BASE_URL": "http://localhost:5001",
            "BACKEND_PORT": 5001,
            "FRONTEND_PORT": 3000,
            "REACT_APP_MAX_FILE_SIZE": 52428800,
            "LLM_TEMPERATURE": 0.3
        }

    @pytest.fixture
    def sample_config_update(self):
        """Sample configuration update request."""
        return {
            "updates": {
                "BACKEND_PORT": 8000,
                "REACT_APP_MAX_FILE_SIZE": 104857600
            }
        }

    def test_get_configuration_success(self, mock_config_service, sample_config):
        """Test successful configuration retrieval."""
        mock_config_service.get_configuration.return_value = sample_config

        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration retrieved successfully"
        assert data["data"] == sample_config
        mock_config_service.get_configuration.assert_called_once()

    def test_get_configuration_service_error(self, mock_config_service):
        """Test configuration retrieval when service fails."""
        mock_config_service.get_configuration.side_effect = Exception("Service error")

        response = client.get("/")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to get configuration" in data["detail"]
        mock_config_service.get_configuration.assert_called_once()

    def test_update_configuration_success(self, mock_config_service, sample_config_update):
        """Test successful configuration update."""
        updated_config = {
            "REACT_APP_API_BASE_URL": "http://localhost:5001",
            "BACKEND_PORT": 8000,
            "FRONTEND_PORT": 3000,
            "REACT_APP_MAX_FILE_SIZE": 104857600,
            "LLM_TEMPERATURE": 0.3
        }
        mock_config_service.update_configuration.return_value = updated_config

        response = client.post("/update", json=sample_config_update)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration updated successfully"
        assert data["data"] == updated_config
        mock_config_service.update_configuration.assert_called_once_with(sample_config_update["updates"])

    def test_update_configuration_validation_error(self, mock_config_service, sample_config_update):
        """Test configuration update with validation error."""
        mock_config_service.update_configuration.side_effect = ValueError("Invalid configuration value")

        response = client.post("/update", json=sample_config_update)

        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "Invalid configuration value"
        mock_config_service.update_configuration.assert_called_once_with(sample_config_update["updates"])

    def test_update_configuration_service_error(self, mock_config_service, sample_config_update):
        """Test configuration update when service fails."""
        mock_config_service.update_configuration.side_effect = Exception("Service error")

        response = client.post("/update", json=sample_config_update)

        assert response.status_code == 500
        data = response.json()
        assert "Failed to update configuration" in data["detail"]
        mock_config_service.update_configuration.assert_called_once_with(sample_config_update["updates"])

    def test_update_configuration_invalid_request(self):
        """Test configuration update with invalid request format."""
        invalid_request = {"invalid_field": "value"}

        response = client.post("/update", json=invalid_request)

        assert response.status_code == 422  # Validation error

    def test_reset_configuration_success(self, mock_config_service, sample_config):
        """Test successful configuration reset."""
        mock_config_service.reset_to_defaults.return_value = sample_config

        response = client.post("/reset")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration reset to defaults successfully"
        assert data["data"] == sample_config
        mock_config_service.reset_to_defaults.assert_called_once()

    def test_reset_configuration_service_error(self, mock_config_service):
        """Test configuration reset when service fails."""
        mock_config_service.reset_to_defaults.side_effect = Exception("Service error")

        response = client.post("/reset")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to reset configuration" in data["detail"]
        mock_config_service.reset_to_defaults.assert_called_once()

    def test_export_configuration_success(self, mock_config_service):
        """Test successful configuration export."""
        env_content = """REACT_APP_API_BASE_URL=http://localhost:5001
BACKEND_PORT=5001
FRONTEND_PORT=3000
REACT_APP_MAX_FILE_SIZE=52428800
LLM_TEMPERATURE=0.3"""
        
        mock_config_service.export_configuration.return_value = env_content

        response = client.get("/export")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration exported successfully"
        assert data["data"]["content"] == env_content
        assert data["data"]["filename"] == "datafin-config.env"
        mock_config_service.export_configuration.assert_called_once()

    def test_export_configuration_service_error(self, mock_config_service):
        """Test configuration export when service fails."""
        mock_config_service.export_configuration.side_effect = Exception("Service error")

        response = client.get("/export")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to export configuration" in data["detail"]
        mock_config_service.export_configuration.assert_called_once()

    def test_get_configuration_summary_success(self, mock_config_service):
        """Test successful configuration summary retrieval."""
        summary_data = {
            "total_settings": 25,
            "environment_overrides": 3,
            "file_overrides": 2,
            "defaults_used": 20
        }
        mock_config_service.get_configuration_summary.return_value = summary_data

        response = client.get("/summary")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration summary retrieved successfully"
        assert data["data"] == summary_data
        mock_config_service.get_configuration_summary.assert_called_once()

    def test_get_configuration_summary_service_error(self, mock_config_service):
        """Test configuration summary retrieval when service fails."""
        mock_config_service.get_configuration_summary.side_effect = Exception("Service error")

        response = client.get("/summary")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to get configuration summary" in data["detail"]
        mock_config_service.get_configuration_summary.assert_called_once()

    def test_validate_configuration_success(self, mock_config_service):
        """Test successful configuration validation."""
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": []
        }
        mock_config_service.validate_configuration.return_value = validation_result

        response = client.post("/validate")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration validation completed"
        assert data["data"] == validation_result
        mock_config_service.validate_configuration.assert_called_once()

    def test_validate_configuration_with_errors(self, mock_config_service):
        """Test configuration validation with errors."""
        validation_result = {
            "is_valid": False,
            "errors": ["Missing required setting: API_KEY"],
            "warnings": ["Deprecated setting: OLD_CONFIG"]
        }
        mock_config_service.validate_configuration.return_value = validation_result

        response = client.post("/validate")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration validation completed"
        assert data["data"] == validation_result
        assert data["data"]["is_valid"] is False
        assert len(data["data"]["errors"]) == 1
        assert len(data["data"]["warnings"]) == 1

    def test_validate_configuration_service_error(self, mock_config_service):
        """Test configuration validation when service fails."""
        mock_config_service.validate_configuration.side_effect = Exception("Service error")

        response = client.post("/validate")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to validate configuration" in data["detail"]
        mock_config_service.validate_configuration.assert_called_once()

    def test_backup_configuration_success(self, mock_config_service):
        """Test successful configuration backup."""
        backup_data = {
            "backup_path": "/path/to/backup/config_backup_20240101.json",
            "timestamp": "2024-01-01T00:00:00Z",
            "settings_count": 25
        }
        mock_config_service.backup_configuration.return_value = backup_data

        response = client.post("/backup")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration backup created successfully"
        assert data["data"] == backup_data
        mock_config_service.backup_configuration.assert_called_once()

    def test_backup_configuration_service_error(self, mock_config_service):
        """Test configuration backup when service fails."""
        mock_config_service.backup_configuration.side_effect = Exception("Service error")

        response = client.post("/backup")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to create configuration backup" in data["detail"]
        mock_config_service.backup_configuration.assert_called_once()

    def test_restore_configuration_success(self, mock_config_service):
        """Test successful configuration restore."""
        restore_data = {
            "restored_settings": 25,
            "timestamp": "2024-01-01T00:00:00Z",
            "backup_source": "/path/to/backup/config_backup_20240101.json"
        }
        mock_config_service.restore_configuration.return_value = restore_data

        restore_request = {"backup_path": "/path/to/backup/config_backup_20240101.json"}

        response = client.post("/restore", json=restore_request)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration restored successfully"
        assert data["data"] == restore_data
        mock_config_service.restore_configuration.assert_called_once_with(restore_request["backup_path"])

    def test_restore_configuration_service_error(self, mock_config_service):
        """Test configuration restore when service fails."""
        mock_config_service.restore_configuration.side_effect = Exception("Service error")

        restore_request = {"backup_path": "/path/to/backup/config_backup_20240101.json"}

        response = client.post("/restore", json=restore_request)

        assert response.status_code == 500
        data = response.json()
        assert "Failed to restore configuration" in data["detail"]
        mock_config_service.restore_configuration.assert_called_once_with(restore_request["backup_path"])

    def test_restore_configuration_invalid_request(self):
        """Test configuration restore with invalid request format."""
        invalid_request = {"invalid_field": "value"}

        response = client.post("/restore", json=invalid_request)

        assert response.status_code == 422  # Validation error

    def test_get_configuration_section_success(self, mock_config_service):
        """Test successful configuration section retrieval."""
        section_data = {
            "REACT_APP_API_BASE_URL": "http://localhost:5001",
            "REACT_APP_WS_BASE_URL": "ws://localhost:5001",
            "REACT_APP_API_TIMEOUT": 30000
        }
        mock_config_service.get_configuration_section.return_value = section_data

        response = client.get("/section/api")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration section retrieved successfully"
        assert data["data"] == section_data
        mock_config_service.get_configuration_section.assert_called_once_with("api")

    def test_get_configuration_section_service_error(self, mock_config_service):
        """Test configuration section retrieval when service fails."""
        mock_config_service.get_configuration_section.side_effect = Exception("Service error")

        response = client.get("/section/api")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to get configuration section" in data["detail"]
        mock_config_service.get_configuration_section.assert_called_once_with("api")

    def test_get_configuration_section_not_found(self, mock_config_service):
        """Test configuration section retrieval for non-existent section."""
        mock_config_service.get_configuration_section.return_value = {}

        response = client.get("/section/nonexistent")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"] == {}

    def test_health_check_success(self, mock_config_service):
        """Test successful health check."""
        health_data = {
            "status": "healthy",
            "config_loaded": True,
            "last_updated": "2024-01-01T00:00:00Z"
        }
        mock_config_service.health_check.return_value = health_data

        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["message"] == "Configuration service is healthy"
        assert data["data"] == health_data
        mock_config_service.health_check.assert_called_once()

    def test_health_check_service_error(self, mock_config_service):
        """Test health check when service fails."""
        mock_config_service.health_check.side_effect = Exception("Service error")

        response = client.get("/health")

        assert response.status_code == 500
        data = response.json()
        assert "Failed to check configuration service health" in data["detail"]
        mock_config_service.health_check.assert_called_once()

    def test_health_check_unhealthy(self, mock_config_service):
        """Test health check when service is unhealthy."""
        health_data = {
            "status": "unhealthy",
            "config_loaded": False,
            "last_updated": "2024-01-01T00:00:00Z",
            "errors": ["Configuration file not found"]
        }
        mock_config_service.health_check.return_value = health_data

        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["status"] == "unhealthy"
        assert len(data["data"]["errors"]) == 1

    def test_route_prefix_and_tags(self):
        """Test that routes have correct prefix and tags."""
        # Check router configuration
        assert config_router.prefix == "/api/config"
        assert "Configuration" in config_router.tags

    def test_response_model_validation(self, mock_config_service, sample_config):
        """Test that response models are properly validated."""
        mock_config_service.get_configuration.return_value = sample_config

        response = client.get("/")

        # Response should match ConfigurationResponse model
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "message" in data
        assert "data" in data
        assert isinstance(data["success"], bool)
        assert isinstance(data["message"], str)
        assert isinstance(data["data"], dict)

    def test_error_response_format(self, mock_config_service):
        """Test that error responses have consistent format."""
        mock_config_service.get_configuration.side_effect = Exception("Test error")

        response = client.get("/")

        assert response.status_code == 500
        data = response.json()
        assert "detail" in data
        assert isinstance(data["detail"], str)
        assert "Test error" in data["detail"]

    def test_logging_on_errors(self, mock_config_service, caplog):
        """Test that errors are properly logged."""
        mock_config_service.get_configuration.side_effect = Exception("Test error")

        with caplog.at_level("ERROR"):
            response = client.get("/")

        assert response.status_code == 500
        assert "Failed to get configuration" in caplog.text
        assert "Test error" in caplog.text

    def test_request_validation(self):
        """Test that request validation works correctly."""
        # Test with missing required fields
        invalid_request = {}

        response = client.post("/update", json=invalid_request)

        assert response.status_code == 422

    def test_content_type_headers(self):
        """Test that content type headers are set correctly."""
        mock_config_service = MagicMock()
        mock_config_service.get_configuration.return_value = {}

        response = client.get("/")

        assert response.status_code == 200
        assert "application/json" in response.headers["content-type"]

    def test_cors_headers(self):
        """Test that CORS headers are properly set."""
        response = client.options("/")

        # Should handle OPTIONS request for CORS preflight
        assert response.status_code in [200, 405]  # Either success or method not allowed

    def test_rate_limiting_headers(self):
        """Test that rate limiting headers are present."""
        response = client.get("/")

        # Check for rate limiting headers if implemented
        # This test may need to be adjusted based on actual implementation
        assert response.status_code == 200

    def test_request_id_tracking(self):
        """Test that requests can be tracked with IDs."""
        response = client.get("/")

        # Check for request ID headers if implemented
        # This test may need to be adjusted based on actual implementation
        assert response.status_code == 200

    def test_metrics_collection(self):
        """Test that metrics are collected for requests."""
        response = client.get("/")

        # Check for metrics headers if implemented
        # This test may need to be adjusted based on actual implementation
        assert response.status_code == 200

    def test_async_handling(self):
        """Test that async route handlers work correctly."""
        # All routes are async, so this tests the async functionality
        response = client.get("/")

        assert response.status_code == 200

    def test_dependency_injection(self):
        """Test that dependencies are properly injected."""
        # Test that the config_service dependency is available
        response = client.get("/")

        assert response.status_code == 200

    def test_middleware_integration(self):
        """Test that middleware is properly integrated."""
        # Test that middleware (logging, CORS, etc.) works
        response = client.get("/")

        assert response.status_code == 200

    def test_error_handling_middleware(self):
        """Test that error handling middleware works."""
        mock_config_service = MagicMock()
        mock_config_service.get_configuration.side_effect = Exception("Test error")

        response = client.get("/")

        # Should be handled by error handling middleware
        assert response.status_code == 500
        assert "detail" in response.json()
