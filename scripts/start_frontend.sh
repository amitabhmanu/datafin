#!/bin/bash

# DataFin Frontend Startup Script
# This script starts the React frontend development server

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Starting DataFin Frontend Development Server...${NC}"

# Check if frontend directory exists
if [ ! -d "frontend" ]; then
    echo -e "${RED}❌ Frontend directory not found.${NC}"
    exit 1
fi

# Change to frontend directory
cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}📦 Installing frontend dependencies...${NC}"
    npm install
fi

# Get configuration from environment or use defaults
FRONTEND_PORT=${FRONTEND_PORT:-3000}
BACKEND_PORT=${BACKEND_PORT:-5001}

echo -e "${GREEN}✅ Starting React development server on port ${FRONTEND_PORT}${NC}"
echo -e "${BLUE}🌐 The app will open at: http://localhost:${FRONTEND_PORT}${NC}"
echo -e "${BLUE}🔗 Backend API expected at: http://localhost:${BACKEND_PORT}${NC}"
echo -e "${YELLOW}⚠️  Make sure the backend server is running on port ${BACKEND_PORT}${NC}"

# Start the development server
npm start
