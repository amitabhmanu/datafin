#!/usr/bin/env python3
"""
Configuration validation script for DataFin

This script validates the configuration settings and environment variables
to ensure the system is properly configured before startup.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

def load_environment():
    """Load environment variables from .env file if it exists."""
    env_file = Path(".env")
    if env_file.exists():
        load_dotenv(env_file)
        print("✅ Loaded environment variables from .env file")
    else:
        print("⚠️  No .env file found, using system environment variables")

def validate_required_keys():
    """Validate that required API keys are set."""
    print("\n🔑 Validating API Keys...")
    
    openai_key = os.getenv("OPENAI_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    if not openai_key:
        print("❌ ERROR: OPENAI_API_KEY is not set")
        print("   This is required for the system to function")
        return False
    else:
        print("✅ OPENAI_API_KEY is set")
    
    if not anthropic_key:
        print("⚠️  WARNING: ANTHROPIC_API_KEY is not set")
        print("   This is optional but recommended for fallback")
    else:
        print("✅ ANTHROPIC_API_KEY is set")
    
    return True

def validate_server_config():
    """Validate server configuration."""
    print("\n🌐 Validating Server Configuration...")
    
    backend_port = int(os.getenv("BACKEND_PORT", "5001"))
    frontend_port = int(os.getenv("FRONTEND_PORT", "3000"))
    
    if backend_port == frontend_port:
        print("❌ ERROR: Backend and frontend ports cannot be the same")
        return False
    
    print(f"✅ Backend port: {backend_port}")
    print(f"✅ Frontend port: {frontend_port}")
    
    # Check if ports are in valid range
    if not (1024 <= backend_port <= 65535):
        print(f"⚠️  WARNING: Backend port {backend_port} is outside recommended range (1024-65535)")
    
    if not (1024 <= frontend_port <= 65535):
        print(f"⚠️  WARNING: Frontend port {frontend_port} is outside recommended range (1024-65535)")
    
    return True

def validate_file_config():
    """Validate file processing configuration."""
    print("\n📁 Validating File Configuration...")
    
    upload_dir = os.getenv("UPLOAD_DIR", "backend/uploads")
    public_dir = os.getenv("PUBLIC_DIR", "public")
    max_file_size = int(os.getenv("MAX_FILE_SIZE", "52428800"))
    
    # Check directories
    if not Path(upload_dir).exists():
        print(f"⚠️  WARNING: Upload directory does not exist: {upload_dir}")
        print("   It will be created automatically when needed")
    else:
        print(f"✅ Upload directory exists: {upload_dir}")
    
    if not Path(public_dir).exists():
        print(f"⚠️  WARNING: Public directory does not exist: {public_dir}")
    else:
        print(f"✅ Public directory exists: {public_dir}")
    
    # Check file size limit
    max_size_mb = max_file_size / (1024 * 1024)
    print(f"✅ Maximum file size: {max_size_mb:.1f} MB")
    
    if max_file_size > 100 * 1024 * 1024:  # 100MB
        print("⚠️  WARNING: Very large file size limit may impact performance")
    
    return True

def validate_frontend_config():
    """Validate frontend configuration."""
    print("\n⚛️  Validating Frontend Configuration...")
    
    # Check React environment variables
    react_vars = [
        "REACT_APP_API_BASE_URL",
        "REACT_APP_WS_BASE_URL",
        "REACT_APP_API_TIMEOUT",
        "REACT_APP_MAX_FILE_SIZE"
    ]
    
    for var in react_vars:
        value = os.getenv(var)
        if value:
            print(f"✅ {var}: {value}")
        else:
            print(f"⚠️  {var} not set (will use default)")
    
    return True

def validate_database_config():
    """Validate database configuration."""
    print("\n🗄️  Validating Database Configuration...")
    
    # Check if SQLite database directory exists
    db_dir = Path("backend/data")
    if not db_dir.exists():
        print(f"⚠️  WARNING: Database directory does not exist: {db_dir}")
        print("   It will be created automatically when needed")
    else:
        print(f"✅ Database directory exists: {db_dir}")
    
    # Check ChromaDB directory
    chroma_dir = Path("backend/data/chromadb")
    if not chroma_dir.exists():
        print(f"⚠️  WARNING: ChromaDB directory does not exist: {chroma_dir}")
        print("   It will be created automatically when needed")
    else:
        print(f"✅ ChromaDB directory exists: {chroma_dir}")
    
    return True

def validate_llm_config():
    """Validate LLM configuration."""
    print("\n🤖 Validating LLM Configuration...")
    
    temperature = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    max_tokens = int(os.getenv("MAX_TOKENS_PER_REQUEST", "4000"))
    
    if not (0.0 <= temperature <= 1.0):
        print(f"❌ ERROR: Invalid LLM_TEMPERATURE: {temperature}")
        print("   Must be between 0.0 and 1.0")
        return False
    
    if max_tokens < 100:
        print(f"⚠️  WARNING: Very low MAX_TOKENS_PER_REQUEST: {max_tokens}")
        print("   This may cause processing failures")
    
    print(f"✅ LLM Temperature: {temperature}")
    print(f"✅ Max Tokens: {max_tokens}")
    
    return True

def check_port_availability():
    """Check if configured ports are available."""
    print("\n🔌 Checking Port Availability...")
    
    import socket
    
    backend_port = int(os.getenv("BACKEND_PORT", "5001"))
    frontend_port = int(os.getenv("FRONTEND_PORT", "3000"))
    
    def is_port_available(port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('localhost', port))
                return True
            except OSError:
                return False
    
    if is_port_available(backend_port):
        print(f"✅ Backend port {backend_port} is available")
    else:
        print(f"❌ ERROR: Backend port {backend_port} is already in use")
        return False
    
    if is_port_available(frontend_port):
        print(f"✅ Frontend port {frontend_port} is available")
    else:
        print(f"❌ ERROR: Frontend port {frontend_port} is already in use")
        return False
    
    return True

def main():
    """Main validation function."""
    print("🔍 DataFin Configuration Validation")
    print("=" * 50)
    
    # Load environment
    load_environment()
    
    # Run validations
    validations = [
        validate_required_keys(),
        validate_server_config(),
        validate_file_config(),
        validate_frontend_config(),
        validate_database_config(),
        validate_llm_config(),
        check_port_availability()
    ]
    
    print("\n" + "=" * 50)
    print("📋 Validation Summary")
    print("=" * 50)
    
    if all(validations):
        print("🎉 All validations passed! The system is ready to start.")
        print("\n🚀 To start the system:")
        print("   1. Backend:   ./scripts/start_backend.sh")
        print("   2. Frontend:  ./scripts/start_frontend.sh")
        return 0
    else:
        print("❌ Some validations failed. Please fix the issues above.")
        print("\n💡 Tips:")
        print("   - Copy env_complete.txt to .env and update values")
        print("   - Ensure required API keys are set")
        print("   - Check that ports are not already in use")
        return 1

if __name__ == "__main__":
    sys.exit(main())
