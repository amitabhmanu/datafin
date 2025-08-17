# DataFin - Financial Statement Data Extraction Tool

A sophisticated Python-based tool for extracting structured data from financial statement PDF files using LLM processing, with a modern React frontend and FastAPI backend.

## 🚀 Current Implementation

### Core Components
- **LangGraph Agent**: Modular, stateful PDF processing with intelligent chunking
- **React Frontend**: Modern TypeScript-based UI with multi-tab interface
- **FastAPI Backend**: High-performance API server with WebSocket support
- **Database Layer**: SQLite for relational data, ChromaDB for vector storage

### Key Features
- **Intelligent PDF Processing**: LLM-powered document analysis and data extraction
- **Client Management**: Full CRUD operations for client information
- **Folder Organization**: Hierarchical folder structure with client-based organization
- **Batch Processing**: Process multiple files simultaneously with real-time progress
- **Real-time Updates**: WebSocket-based progress tracking and logging
- **Password Protection**: Support for encrypted PDF documents
- **Multi-format Support**: Handles text, tables, and structured data

## 🏗️ Project Structure

```
DataFin/
├── src/                    # Core Financial Statement Processing Agent
│   ├── pdf_agent.py       # Main agent entry point
│   ├── agent_base.py      # Base agent class
│   ├── workflow_handlers.py # Workflow execution handlers
│   ├── agent_helpers.py   # Utility functions
│   ├── pdf_extractor/     # PDF processing logic
│   └── llm_processor/     # LLM integration
├── frontend/               # React TypeScript Frontend
│   ├── src/components/    # UI components
│   ├── src/pages/         # Page components
│   ├── src/types/         # TypeScript definitions
│   └── package.json       # Frontend dependencies
├── backend/                # FastAPI Backend
│   ├── models/            # Data models
│   ├── services/          # Business logic
│   ├── routes/            # API endpoints
│   ├── app.py             # Main application
│   └── requirements.txt   # Python dependencies
├── config/                 # Configuration files
├── docs/                   # Documentation
├── public/                 # Sample PDF files
├── tests/                  # Test cases
└── README.md               # Main project documentation
```

## 📚 Documentation Files

- **[README.md](../README.md)** - Main project overview and setup
- **[DESIGN.md](DESIGN.md)** - Original system design
- **[ENHANCED_DATAFIN_DESIGN.md](ENHANCED_DATAFIN_DESIGN.md)** - Enhanced system architecture
- **[IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md)** - Implementation roadmap
- **[langgraph_agent_design.md](langgraph_agent_design.md)** - LangGraph agent design

## 🚀 Quick Start

### 1. Backend (FastAPI)
```bash
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 5001
```

### 2. Frontend (React)
```bash
cd frontend
npm start
```

### 3. Core Agent
```bash
python src/pdf_agent.py
```

## 🔧 Configuration

Set up environment variables in `.env`:
```bash
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
OPENAI_MODEL=gpt-3.5-turbo
ANTHROPIC_MODEL=claude-3-sonnet-20240229
```

## 📊 API Endpoints

- **Enhanced API**: `/api/clients`, `/api/folders`, `/api/files`, `/api/batches`
- **Job API**: `/api/upload`, `/api/process-sync`, `/api/jobs`
- **Debug API**: `/api/debug/logs`, `/api/debug/files`

## 🧪 Testing

```bash
# Frontend tests
cd frontend && npm test

# Backend tests
cd backend && python -m pytest

# E2E tests
cd frontend && npm run test:e2e
```

## 📖 Additional Resources

- Check the main [README.md](../README.md) for comprehensive setup and usage
- Review [ENHANCED_DATAFIN_DESIGN.md](ENHANCED_DATAFIN_DESIGN.md) for architecture details
- See [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for development roadmap
