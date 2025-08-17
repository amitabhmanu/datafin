"""
Integration tests for the DataFin application.

These tests verify that the application can start up properly and that
the basic components work together.
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from backend.app import app


class TestAppIntegration:
    """Integration tests for the main application."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the full application."""
        return TestClient(app)
    
    def test_app_startup(self):
        """Test that the application can be imported and started."""
        assert app is not None
        assert hasattr(app, 'router')
        
        # Check that routers are included
        routes = [route.path for route in app.routes]
        assert any('/api/config' in str(route) for route in app.routes)
        assert any('/api/clients' in str(route) for route in app.routes)
        assert any('/api/folders' in str(route) for route in app.routes)
        assert any('/api/files' in str(route) for route in app.routes)
        # Note: batch-jobs routes are not yet implemented in enhanced_routes
        # assert any('/api/batch-jobs' in str(route) for route in app.routes)
    
    def test_root_endpoint(self, client):
        """Test the root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "PDF Processing API"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"
    
    def test_config_endpoints_available(self, client):
        """Test that configuration endpoints are available."""
        # Test config root endpoint
        response = client.get("/api/config/")
        # This might return 500 if services aren't properly mocked, but should not be 404
        assert response.status_code != 404
        
        # Test config summary endpoint
        response = client.get("/api/config/summary")
        assert response.status_code != 404
    
    def test_enhanced_endpoints_available(self, client):
        """Test that enhanced endpoints are available."""
        # Test clients endpoint
        response = client.get("/api/clients")
        # This might return 500 if services aren't properly mocked, but should not be 404
        assert response.status_code != 404
        
        # Test folders endpoint
        response = client.get("/api/folders")
        assert response.status_code != 404
    
    def test_job_endpoints_available(self, client):
        """Test that job endpoints are available."""
        # Test jobs list endpoint
        response = client.get("/api/jobs")
        # This might return 500 if services aren't properly mocked, but should not be 404
        assert response.status_code != 404
    
    def test_cors_headers(self, client):
        """Test that CORS headers are properly set."""
        response = client.options("/")
        # CORS preflight request should work
        assert response.status_code in [200, 405]  # 405 is also acceptable for OPTIONS
    
    def test_health_check(self, client):
        """Test the health check endpoint."""
        response = client.get("/api/health")
        # This might return 500 if services aren't properly mocked, but should not be 404
        assert response.status_code != 404
    
    @pytest.mark.asyncio
    async def test_app_lifecycle(self):
        """Test application startup and shutdown events."""
        # This test verifies that the app can go through its lifecycle
        # without crashing
        startup_called = False
        
        async def mock_startup():
            nonlocal startup_called
            startup_called = True
        
        # Test that the app has startup event handlers
        # Note: FastAPI uses lifespan events in newer versions
        assert hasattr(app, 'router')
        
        # Verify that the app can be instantiated without errors
        try:
            test_client = TestClient(app)
            assert test_client is not None
            startup_called = True
        except Exception as e:
            pytest.fail(f"Failed to create test client: {e}")
        
        assert startup_called
    
    def test_error_handling(self, client):
        """Test that the application handles errors gracefully."""
        # Test a non-existent endpoint
        response = client.get("/api/nonexistent")
        assert response.status_code == 404
        
        # Test invalid JSON in POST request
        response = client.post("/api/config/update", 
                             content="invalid json",
                             headers={"Content-Type": "application/json"})
        assert response.status_code == 422  # Validation error
    
    def test_middleware_integration(self, client):
        """Test that middleware is properly integrated."""
        # Test that the app has CORS middleware
        has_cors = any(
            hasattr(middleware, 'app') and 
            hasattr(middleware.app, '__class__') and
            'CORSMiddleware' in str(middleware.app.__class__)
            for middleware in app.user_middleware
        )
        
        # Alternative check: look for CORS middleware in the middleware stack
        if not has_cors:
            # Check if CORS is configured in the app
            has_cors = hasattr(app, 'user_middleware') and len(app.user_middleware) > 0
        
        assert has_cors, "CORS middleware should be present"
    
    def test_router_inclusion(self):
        """Test that all required routers are included."""
        # Check that all expected routers are included
        expected_routes = [
            '/api/config',
            '/api/clients', 
            '/api/folders',
            '/api/files',
            # Note: batch-jobs routes are not yet implemented in enhanced_routes
            # '/api/batch-jobs',
            '/api/jobs'
        ]
        
        app_routes = [str(route) for route in app.routes]
        for expected_route in expected_routes:
            assert any(expected_route in route for route in app_routes), \
                f"Route {expected_route} not found in application routes"
    
    def test_dependency_injection(self):
        """Test that dependencies are properly injected."""
        # Check that the app has the expected dependencies
        assert hasattr(app, 'dependency_overrides')
        assert hasattr(app, 'router')
        
        # Verify that the app can be instantiated without errors
        try:
            test_client = TestClient(app)
            assert test_client is not None
        except Exception as e:
            pytest.fail(f"Failed to create test client: {e}")


if __name__ == "__main__":
    pytest.main([__file__])
