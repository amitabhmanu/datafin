"""
Configuration service for managing application settings
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


class ConfigurationService:
    """Service for managing application configuration"""
    
    def __init__(self):
        """Initialize configuration service"""
        self.config_dir = Path("config")
        self.env_file = Path(".env")
        self.config_file = self.config_dir / "app_config.json"
        self.backup_dir = self.config_dir / "backups"
        
        # Ensure directories exist
        self.config_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
        
        # Load current configuration
        self.load_configuration()
    
    def load_configuration(self) -> Dict[str, Any]:
        """Load current configuration from environment and config files"""
        try:
            # Load environment variables
            if self.env_file.exists():
                load_dotenv(self.env_file)
            
            # Load configuration from config file if it exists
            config = {}
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
            
            # Override with environment variables
            config.update(self._get_env_config())
            
            logger.info("Configuration loaded successfully")
            return config
            
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            return {}
    
    def _get_env_config(self) -> Dict[str, Any]:
        """Extract configuration from environment variables"""
        env_config = {}
        
        # API Configuration
        env_config['REACT_APP_API_BASE_URL'] = os.getenv('REACT_APP_API_BASE_URL', 'http://localhost:5001')
        env_config['REACT_APP_WS_BASE_URL'] = os.getenv('REACT_APP_WS_BASE_URL', 'ws://localhost:5001')
        env_config['REACT_APP_API_TIMEOUT'] = int(os.getenv('REACT_APP_API_TIMEOUT', '30000'))
        
        # Server Configuration
        env_config['BACKEND_PORT'] = int(os.getenv('BACKEND_PORT', '5001'))
        env_config['FRONTEND_PORT'] = int(os.getenv('FRONTEND_PORT', '3000'))
        env_config['BACKEND_HOST'] = os.getenv('BACKEND_HOST', '0.0.0.0')
        
        # File Configuration
        env_config['REACT_APP_MAX_FILE_SIZE'] = int(os.getenv('REACT_APP_MAX_FILE_SIZE', '52428800'))
        env_config['REACT_APP_ALLOWED_FILE_TYPES'] = os.getenv('REACT_APP_ALLOWED_FILE_TYPES', '.pdf')
        env_config['REACT_APP_UPLOAD_TIMEOUT'] = int(os.getenv('REACT_APP_UPLOAD_TIMEOUT', '300000'))
        
        # UI Configuration
        env_config['REACT_APP_DEFAULT_TIMEOUT'] = int(os.getenv('REACT_APP_DEFAULT_TIMEOUT', '30000'))
        env_config['REACT_APP_RETRY_ATTEMPTS'] = int(os.getenv('REACT_APP_RETRY_ATTEMPTS', '3'))
        env_config['REACT_APP_REFRESH_INTERVAL'] = int(os.getenv('REACT_APP_REFRESH_INTERVAL', '5000'))
        
        # Feature Flags
        env_config['REACT_APP_ENABLE_WEBSOCKET'] = os.getenv('REACT_APP_ENABLE_WEBSOCKET', 'true').lower() == 'true'
        env_config['REACT_APP_ENABLE_REALTIME'] = os.getenv('REACT_APP_ENABLE_REALTIME', 'true').lower() == 'true'
        env_config['REACT_APP_ENABLE_BATCH'] = os.getenv('REACT_APP_ENABLE_BATCH', 'true').lower() == 'true'
        
        # LLM Configuration
        env_config['LLM_TEMPERATURE'] = float(os.getenv('LLM_TEMPERATURE', '0.3'))
        env_config['MAX_TOKENS_PER_REQUEST'] = int(os.getenv('MAX_TOKENS_PER_REQUEST', '4000'))
        env_config['DEFAULT_MAX_TOKENS'] = int(os.getenv('DEFAULT_MAX_TOKENS', '1000'))
        
        # Security Configuration
        env_config['ENABLE_CORS'] = os.getenv('ENABLE_CORS', 'true').lower() == 'true'
        env_config['ENABLE_RATE_LIMITING'] = os.getenv('ENABLE_RATE_LIMITING', 'true').lower() == 'true'
        env_config['RATE_LIMIT_REQUESTS_PER_MINUTE'] = int(os.getenv('RATE_LIMIT_REQUESTS_PER_MINUTE', '100'))
        
        # Testing Configuration
        env_config['TEST_MODE'] = os.getenv('TEST_MODE', 'false').lower() == 'true'
        env_config['MOCK_EXTERNAL_SERVICES'] = os.getenv('MOCK_EXTERNAL_SERVICES', 'true').lower() == 'true'
        
        return env_config
    
    def get_configuration(self) -> Dict[str, Any]:
        """Get current configuration"""
        return self.load_configuration()
    
    def update_configuration(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update configuration with new values"""
        try:
            # Load current configuration
            current_config = self.load_configuration()
            
            # Apply updates
            current_config.update(updates)
            
            # Validate configuration
            validation_errors = self.validate_configuration(current_config)
            if validation_errors:
                raise ValueError(f"Configuration validation failed: {', '.join(validation_errors)}")
            
            # Create backup of current config
            self._create_backup()
            
            # Save updated configuration
            self._save_configuration(current_config)
            
            # Update environment variables (if possible)
            self._update_env_variables(updates)
            
            logger.info("Configuration updated successfully")
            return current_config
            
        except Exception as e:
            logger.error(f"Failed to update configuration: {e}")
            raise
    
    def validate_configuration(self, config: Dict[str, Any]) -> List[str]:
        """Validate configuration values"""
        errors = []
        
        # Validate required fields
        required_fields = ['REACT_APP_API_BASE_URL', 'REACT_APP_WS_BASE_URL']
        for field in required_fields:
            if not config.get(field):
                errors.append(f"{field} is required")
        
        # Validate numeric fields
        numeric_fields = ['BACKEND_PORT', 'FRONTEND_PORT', 'REACT_APP_MAX_FILE_SIZE']
        for field in numeric_fields:
            value = config.get(field)
            if value is not None and (not isinstance(value, (int, float)) or value < 0):
                errors.append(f"{field} must be a positive number")
        
        # Validate port conflicts
        if config.get('BACKEND_PORT') == config.get('FRONTEND_PORT'):
            errors.append("Backend and Frontend ports cannot be the same")
        
        # Validate port ranges
        for port_field in ['BACKEND_PORT', 'FRONTEND_PORT']:
            port = config.get(port_field)
            if port is not None:
                try:
                    port_int = int(port)
                    if port_int < 1024 or port_int > 65535:
                        errors.append(f"{port_field} must be between 1024 and 65535")
                except (ValueError, TypeError):
                    errors.append(f"{port_field} must be a valid integer")
        
        # Validate file size limits
        max_file_size = config.get('REACT_APP_MAX_FILE_SIZE')
        if max_file_size is not None:
            try:
                size_int = int(max_file_size)
                if size_int > 100 * 1024 * 1024:  # 100MB
                    errors.append("Maximum file size cannot exceed 100MB")
            except (ValueError, TypeError):
                errors.append("REACT_APP_MAX_FILE_SIZE must be a valid integer")
        
        return errors
    
    def reset_to_defaults(self) -> Dict[str, Any]:
        """Reset configuration to default values"""
        try:
            # Create backup of current config
            self._create_backup()
            
            # Load default configuration
            default_config = self._get_env_config()
            
            # Save default configuration
            self._save_configuration(default_config)
            
            logger.info("Configuration reset to defaults successfully")
            return default_config
            
        except Exception as e:
            logger.error(f"Failed to reset configuration: {e}")
            raise
    
    def export_configuration(self) -> str:
        """Export configuration as environment file content"""
        try:
            config = self.load_configuration()
            
            # Convert to environment file format
            env_content = []
            for key, value in config.items():
                if isinstance(value, bool):
                    env_content.append(f"{key}={str(value).lower()}")
                else:
                    env_content.append(f"{key}={value}")
            
            return '\n'.join(env_content)
            
        except Exception as e:
            logger.error(f"Failed to export configuration: {e}")
            raise
    
    def backup_configuration(self) -> str:
        """Create a backup of the current configuration."""
        try:
            self._create_backup()
            timestamp = self._get_timestamp()
            backup_file = self.backup_dir / f"config_backup_{timestamp}.json"
            
            # Copy current config to backup
            config = self.load_configuration()
            with open(backup_file, 'w') as f:
                json.dump(config, f, indent=2, default=str)
            
            logger.info(f"Configuration backup created: {backup_file}")
            return str(backup_file)
            
        except Exception as e:
            logger.error(f"Failed to create configuration backup: {e}")
            raise
    
    def restore_configuration(self, backup_file: str) -> bool:
        """Restore configuration from a backup file."""
        try:
            backup_path = Path(backup_file)
            if not backup_path.exists():
                raise FileNotFoundError(f"Backup file not found: {backup_file}")
            
            with open(backup_path, 'r') as f:
                backup_config = json.load(f)
            
            # Validate backup configuration
            if not self._validate_configuration(backup_config):
                raise ValueError("Invalid backup configuration")
            
            # Restore configuration
            self._save_configuration(backup_config)
            self._update_env_variables(backup_config)
            
            logger.info(f"Configuration restored from backup: {backup_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to restore configuration: {e}")
            raise
    
    def import_configuration(self, import_file: str) -> bool:
        """Import configuration from a file."""
        try:
            import_path = Path(import_file)
            if not import_path.exists():
                raise FileNotFoundError(f"Import file not found: {import_file}")
            
            with open(import_path, 'r') as f:
                import_config = json.load(f)
            
            # Validate imported configuration
            if not self._validate_configuration(import_config):
                raise ValueError("Invalid import configuration")
            
            # Import configuration
            self._save_configuration(import_config)
            self._update_env_variables(import_config)
            
            logger.info(f"Configuration imported from: {import_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to import configuration: {e}")
            raise
    
    def get_configuration_section(self, section: str) -> Dict[str, Any]:
        """Get configuration for a specific section."""
        try:
            config = self.load_configuration()
            
            # Define section mappings
            sections = {
                'api': ['REACT_APP_API_BASE_URL', 'REACT_APP_WS_BASE_URL', 'REACT_APP_API_TIMEOUT'],
                'server': ['BACKEND_PORT', 'FRONTEND_PORT', 'BACKEND_HOST'],
                'file': ['REACT_APP_MAX_FILE_SIZE', 'REACT_APP_ALLOWED_FILE_TYPES', 'REACT_APP_UPLOAD_TIMEOUT'],
                'ui': ['REACT_APP_DEFAULT_TIMEOUT', 'REACT_APP_RETRY_ATTEMPTS', 'REACT_APP_REFRESH_INTERVAL'],
                'llm': ['LLM_TEMPERATURE', 'MAX_TOKENS_PER_REQUEST', 'DEFAULT_MAX_TOKENS'],
                'security': ['ENABLE_CORS', 'ENABLE_RATE_LIMITING', 'RATE_LIMIT_REQUESTS_PER_MINUTE']
            }
            
            if section not in sections:
                return {}
            
            section_config = {}
            for key in sections[section]:
                if key in config:
                    section_config[key] = config[key]
            
            return section_config
            
        except Exception as e:
            logger.error(f"Failed to get configuration section {section}: {e}")
            return {}
    
    def reset_configuration(self) -> bool:
        """Reset configuration to default values."""
        try:
            # Get default configuration
            default_config = self._get_env_config()
            
            # Save default configuration
            self._save_configuration(default_config)
            self._update_env_variables(default_config)
            
            logger.info("Configuration reset to default values")
            return True
            
        except Exception as e:
            logger.error(f"Failed to reset configuration: {e}")
            raise
    
    def _create_backup(self):
        """Create backup of current configuration"""
        try:
            if self.config_file.exists():
                timestamp = self._get_timestamp()
                backup_file = self.backup_dir / f"config_backup_{timestamp}.json"
                
                with open(self.config_file, 'r') as src, open(backup_file, 'w') as dst:
                    dst.write(src.read())
                
                logger.info(f"Configuration backup created: {backup_file}")
                
        except Exception as e:
            logger.warning(f"Failed to create configuration backup: {e}")
    
    def _save_configuration(self, config: Dict[str, Any]):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2, default=str)
            
            logger.info(f"Configuration saved to {self.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            raise
    
    def _update_env_variables(self, updates: Dict[str, Any]):
        """Update environment variables (if possible)"""
        try:
            # Note: This is a simplified approach
            # In a real application, you might want to update the .env file
            # or use a configuration management system
            
            for key, value in updates.items():
                if key.startswith('REACT_APP_'):
                    # Frontend environment variables
                    os.environ[key] = str(value)
                else:
                    # Backend environment variables
                    os.environ[key] = str(value)
            
            logger.info("Environment variables updated")
            
        except Exception as e:
            logger.warning(f"Failed to update environment variables: {e}")
    
    def _get_timestamp(self) -> str:
        """Get current timestamp for backup files"""
        from datetime import datetime
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def _get_last_modified_time(self) -> Optional[str]:
        """Get last modified time of configuration file"""
        try:
            if self.config_file.exists():
                timestamp = self.config_file.stat().st_mtime
                from datetime import datetime
                return datetime.fromtimestamp(timestamp).isoformat()
        except Exception:
            pass
        return None

    def _validate_configuration(self, config: Dict[str, Any]) -> bool:
        """Validate configuration data."""
        try:
            required_fields = ['REACT_APP_API_BASE_URL', 'BACKEND_PORT', 'FRONTEND_PORT']
            
            for field in required_fields:
                if field not in config:
                    return False
            
            # Validate port numbers
            if not (1 <= config.get('BACKEND_PORT', 0) <= 65535):
                return False
            if not (1 <= config.get('FRONTEND_PORT', 0) <= 65535):
                return False
            
            return True
            
        except Exception:
            return False
    
    def get_configuration_summary(self) -> Dict[str, Any]:
        """Get configuration summary statistics"""
        try:
            config = self.load_configuration()
            
            total_settings = len(config)
            configured_settings = len([v for v in config.values() if v is not None and v != ''])
            
            return {
                'total_settings': total_settings,
                'configured_settings': configured_settings,
                'configuration_percentage': round((configured_settings / total_settings) * 100, 2) if total_settings > 0 else 0,
                'last_updated': self._get_last_modified_time(),
                'backup_count': len(list(self.backup_dir.glob('*.json')))
            }
            
        except Exception as e:
            logger.error(f"Failed to get configuration summary: {e}")
            return {}
    
    def validate_current_configuration(self) -> Dict[str, Any]:
        """Validate current configuration and return validation results."""
        try:
            config = self.load_configuration()
            errors = []
            warnings = []
            
            # Check required fields
            required_fields = ['REACT_APP_API_BASE_URL', 'BACKEND_PORT', 'FRONTEND_PORT']
            for field in required_fields:
                if field not in config or not config[field]:
                    errors.append(f"Missing required field: {field}")
            
            # Check port numbers
            if 'BACKEND_PORT' in config:
                try:
                    port = int(config['BACKEND_PORT'])
                    if not (1 <= port <= 65535):
                        errors.append(f"Invalid BACKEND_PORT: {port}")
                except (ValueError, TypeError):
                    errors.append("BACKEND_PORT must be a valid integer")
            
            if 'FRONTEND_PORT' in config:
                try:
                    port = int(config['FRONTEND_PORT'])
                    if not (1 <= port <= 65535):
                        errors.append(f"Invalid FRONTEND_PORT: {port}")
                except (ValueError, TypeError):
                    errors.append("FRONTEND_PORT must be a valid integer")
            
            # Check URL formats
            if 'REACT_APP_API_BASE_URL' in config:
                url = config['REACT_APP_API_BASE_URL']
                if not url.startswith(('http://', 'https://')):
                    warnings.append(f"API URL should start with http:// or https://: {url}")
            
            # Check file size limits
            if 'REACT_APP_MAX_FILE_SIZE' in config:
                try:
                    size = int(config['REACT_APP_MAX_FILE_SIZE'])
                    if size <= 0:
                        warnings.append("MAX_FILE_SIZE should be positive")
                except (ValueError, TypeError):
                    warnings.append("MAX_FILE_SIZE must be a valid integer")
            
            return {
                'is_valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'total_checks': len(required_fields) + 4,  # Required fields + port checks + URL + file size
                'passed_checks': len(required_fields) + 4 - len(errors)
            }
            
        except Exception as e:
            logger.error(f"Failed to validate configuration: {e}")
            return {
                'is_valid': False,
                'errors': [f"Validation failed: {e}"],
                'warnings': [],
                'total_checks': 0,
                'passed_checks': 0
            }


# Global configuration service instance
config_service = ConfigurationService()
