#!/bin/bash

# DataFin Backend Startup Script
# This script starts the FastAPI backend server

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Starting DataFin Backend Server...${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${RED}❌ Virtual environment not found. Please run setup_environment.sh first.${NC}"
    exit 1
fi

# Activate virtual environment
echo -e "${YELLOW}📦 Activating virtual environment...${NC}"
source venv/bin/activate

# Check if required packages are installed
echo -e "${YELLOW}🔍 Checking required packages...${NC}"
if ! python -c "import fastapi, uvicorn" 2>/dev/null; then
    echo -e "${RED}❌ Required packages not found. Installing...${NC}"
    pip install -r backend/requirements.txt
fi

# Get configuration from environment or use defaults
BACKEND_PORT=${BACKEND_PORT:-5001}
BACKEND_HOST=${BACKEND_HOST:-0.0.0.0}

echo -e "${GREEN}✅ Starting FastAPI server on ${BACKEND_HOST}:${BACKEND_PORT}${NC}"
echo -e "${BLUE}📖 API documentation will be available at: http://localhost:${BACKEND_PORT}/docs${NC}"
echo -e "${BLUE}🔍 Health check available at: http://localhost:${BACKEND_PORT}/api/health${NC}"

# Start the server
$PYTHON_PATH -m uvicorn backend.app:app --host $BACKEND_HOST --port $BACKEND_PORT --reload
