"""
Configuration management API routes
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List
from pydantic import BaseModel
import logging

from ..services.config_service import config_service

logger = logging.getLogger(__name__)

# Create router
config_router = APIRouter(prefix="/api/config", tags=["Configuration"])


class ConfigurationUpdateRequest(BaseModel):
    """Request model for configuration updates"""
    updates: Dict[str, Any]


class ConfigurationResponse(BaseModel):
    """Response model for configuration operations"""
    success: bool
    message: str
    data: Dict[str, Any] = {}


@config_router.get("/", response_model=ConfigurationResponse)
async def get_configuration():
    """Get current configuration"""
    try:
        config = config_service.get_configuration()
        return ConfigurationResponse(
            success=True,
            message="Configuration retrieved successfully",
            data=config
        )
    except Exception as e:
        logger.error(f"Failed to get configuration: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get configuration: {str(e)}")


@config_router.post("/update", response_model=ConfigurationResponse)
async def update_configuration(request: ConfigurationUpdateRequest):
    """Update configuration with new values"""
    try:
        updated_config = config_service.update_configuration(request.updates)
        return ConfigurationResponse(
            success=True,
            message="Configuration updated successfully",
            data=updated_config
        )
    except ValueError as e:
        logger.warning(f"Configuration validation failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to update configuration: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update configuration: {str(e)}")


@config_router.post("/reset", response_model=ConfigurationResponse)
async def reset_configuration():
    """Reset configuration to default values"""
    try:
        default_config = config_service.reset_to_defaults()
        return ConfigurationResponse(
            success=True,
            message="Configuration reset to defaults successfully",
            data=default_config
        )
    except Exception as e:
        logger.error(f"Failed to reset configuration: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to reset configuration: {str(e)}")


@config_router.get("/export")
async def export_configuration():
    """Export configuration as environment file content"""
    try:
        env_content = config_service.export_configuration()
        return {
            "success": True,
            "message": "Configuration exported successfully",
            "data": {
                "content": env_content,
                "filename": "datafin-config.env"
            }
        }
    except Exception as e:
        logger.error(f"Failed to export configuration: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to export configuration: {str(e)}")


@config_router.get("/summary", response_model=ConfigurationResponse)
async def get_configuration_summary():
    """Get configuration summary statistics"""
    try:
        summary = config_service.get_configuration_summary()
        return ConfigurationResponse(
            success=True,
            message="Configuration summary retrieved successfully",
            data=summary
        )
    except Exception as e:
        logger.error(f"Failed to get configuration summary: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get configuration summary: {str(e)}")


@config_router.get("/validate")
async def validate_configuration():
    """Validate current configuration"""
    try:
        config = config_service.get_configuration()
        validation_errors = config_service.validate_configuration(config)
        
        return {
            "success": True,
            "message": "Configuration validation completed",
            "data": {
                "is_valid": len(validation_errors) == 0,
                "errors": validation_errors,
                "error_count": len(validation_errors)
            }
        }
    except Exception as e:
        logger.error(f"Failed to validate configuration: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to validate configuration: {str(e)}")


@config_router.get("/health")
async def configuration_health():
    """Check configuration service health"""
    try:
        # Try to load configuration
        config = config_service.get_configuration()
        
        # Check if essential fields are present
        essential_fields = ['REACT_APP_API_BASE_URL', 'BACKEND_PORT', 'FRONTEND_PORT']
        missing_fields = [field for field in essential_fields if not config.get(field)]
        
        return {
            "success": True,
            "message": "Configuration service is healthy",
            "data": {
                "status": "healthy" if not missing_fields else "degraded",
                "missing_fields": missing_fields,
                "total_config_fields": len(config),
                "configured_fields": len([v for v in config.values() if v is not None and v != ''])
            }
        }
    except Exception as e:
        logger.error(f"Configuration service health check failed: {e}")
        return {
            "success": False,
            "message": "Configuration service is unhealthy",
            "data": {
                "status": "unhealthy",
                "error": str(e)
            }
        }
