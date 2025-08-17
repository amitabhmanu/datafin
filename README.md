# DataFin - Financial Statement Processing Agent

A sophisticated financial statement processing system that combines a LangGraph-based AI agent with a modern React frontend and FastAPI backend. This system can intelligently extract structured data from financial PDF documents, including password-protected files, with comprehensive client management, folder organization, and batch processing capabilities.

## 🚀 Features

### Core PDF Processing
- **Intelligent Document Analysis**: Uses LLM to understand document structure and content
- **Adaptive Extraction Strategy**: Determines optimal approach based on document analysis
- **Multi-format Support**: Handles text, tables, and structured data
- **Password Protection**: Supports encrypted PDFs seamlessly
- **Validation & Refinement**: Ensures data quality with automatic refinement
- **LangGraph Workflow**: Stateful, multi-step processing with error handling

### Enhanced Client & Document Management
- **Client Management**: Full CRUD operations for clients with GSTIN, PAN, address, and contact details
- **Folder Organization**: Hierarchical folder structure with client-based organization
- **Batch Processing**: Process multiple files simultaneously with real-time progress tracking
- **Advanced File Management**: Structured storage with metadata tracking and processing status

### Modern Frontend
- **React 18 + TypeScript**: Modern, type-safe frontend development
- **Tailwind CSS**: Beautiful, responsive design system
- **Drag & Drop Upload**: Intuitive file upload experience
- **Real-time Progress**: Live updates during processing via WebSocket
- **Structured Results**: Organized display of extracted data
- **Export Functionality**: Download results as JSON
- **Mobile Responsive**: Works on all device sizes
- **Multi-tab Interface**: Separate tabs for clients, folders, batch processing, and document upload

### Backend Integration
- **FastAPI Backend**: Modern, high-performance API server running on port 5001
- **Async Processing**: Background job processing with status tracking
- **File Management**: Secure file upload and processing
- **CORS Support**: Frontend-backend integration
- **Error Handling**: Comprehensive error management
- **Database Integration**: SQLite for relational data, ChromaDB for vector storage
- **WebSocket Support**: Real-time communication for progress updates

## 🏗️ Architecture

### Backend Structure
```
DataFin/
├── src/                          # Core Financial Statement Processing Agent
│   ├── pdf_agent.py             # Main agent entry point
│   ├── agent_base.py            # Base agent class
│   ├── workflow_handlers.py     # Workflow execution handlers
│   ├── agent_helpers.py         # Utility functions
│   ├── pdf_extractor/           # PDF processing tools
│   └── llm_processor/           # LLM integration
├── frontend/                     # React Frontend
│   ├── src/components/          # UI components
│   │   ├── ClientManagement.tsx # Client management interface
│   │   ├── FolderManagement.tsx # Folder management interface
│   │   ├── BatchProcessing.tsx  # Batch processing interface
│   │   └── ...                  # Other components
│   ├── src/pages/               # Page components
│   ├── src/types/               # TypeScript definitions
│   └── package.json             # Frontend dependencies
├── backend/                      # FastAPI Backend
│   ├── models/                  # Data models
│   │   ├── enhanced_models.py   # Enhanced data models
│   │   └── job_models.py        # Job models
│   ├── services/                # Business logic
│   │   ├── database_service.py  # SQLite operations
│   │   ├── enhanced_services.py # Business logic services
│   │   ├── chromadb_service.py  # Vector storage service
│   │   ├── pdf_processing_service.py # PDF processing
│   │   └── logging_service.py   # Logging and WebSocket
│   ├── routes/                  # API endpoints
│   │   ├── enhanced_routes.py   # Enhanced API endpoints
│   │   ├── job_routes.py        # Job routes
│   │   └── websocket_routes.py  # WebSocket handling
│   ├── app.py                   # Main FastAPI application
│   └── requirements.txt         # Python dependencies
├── public/                      # Sample PDF files
└── README.md                    # This file
```

### Database Schema
- **SQLite Tables**: clients, folders, files, batch_jobs, agent_workflows, processing_logs
- **ChromaDB Collections**: files, chunks, extracted_data for vector storage

## 🛠️ Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd DataFin
```

### 2. Set Up Environment Variables
Create a `.env` file in the root directory by copying the example:
```bash
# Copy the complete environment template
cp env_complete.txt .env

# Edit the .env file with your actual values
# At minimum, you need to set:
OPENAI_API_KEY=your_openai_api_key_here
ANTHROPIC_API_KEY=your_anthropic_api_key_here  # Optional but recommended
```

**Required Configuration:**
- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `ANTHROPIC_API_KEY`: Your Anthropic API key (optional but recommended)

**Default Ports (configurable):**
- Backend: Port 5001
- Frontend: Port 3000

**Configuration Validation:**
```bash
# Validate your configuration before starting
python scripts/validate_config.py
```

### 3. Install Python Dependencies
```bash
# Activate virtual environment (if using one)
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

### 5. Install Backend Dependencies
```bash
cd backend
pip install -r requirements.txt
cd ..
```

## 🚀 Usage

### Option 1: Full Stack (Recommended)

1. **Start the Backend**:
   ```bash
   cd backend
   uvicorn app:app --reload --host 0.0.0.0 --port 5001
   ```
   The FastAPI server will start on `http://localhost:5001`

2. **Start the Frontend**:
   ```bash
   cd frontend
   npm start
   ```
   The React app will open at `http://localhost:3000`

3. **Use the Enhanced Interface**:
   - **Clients Tab**: Manage client information and details
   - **Folders Tab**: Organize files in client-based folder structure
   - **Batch Processing Tab**: Process multiple files simultaneously
   - **Document Upload Tab**: Upload and process individual documents

### Option 2: Command Line Only

```bash
python src/pdf_agent.py
```

### Option 3: Python API

```python
from src.pdf_agent import ModularPDFProcessingAgent

agent = ModularPDFProcessingAgent()
result = agent.process_document("path/to/document.pdf", password="optional_password")
print(result)
```

## 🔧 Configuration

### Configuration Management
DataFin uses a centralized configuration system to avoid hardcoded values:

- **Backend**: Configuration loaded from `config/settings.py` and environment variables
- **Frontend**: Configuration loaded from `frontend/src/config/config.ts` and React environment variables
- **Scripts**: Configuration loaded from environment variables with sensible defaults

### Environment Variables
All configuration can be customized via environment variables:

```bash
# Server Configuration
BACKEND_PORT=5001          # Backend server port
FRONTEND_PORT=3000         # Frontend server port
BACKEND_HOST=0.0.0.0      # Backend server host

# File Processing
MAX_FILE_SIZE=52428800     # Maximum file size (50MB default)
UPLOAD_DIR=backend/uploads # Upload directory

# LLM Configuration
LLM_TEMPERATURE=0.3       # AI creativity level (0.0-1.0)
MAX_TOKENS_PER_REQUEST=4000 # Maximum tokens per LLM request
```

### Frontend Configuration
React environment variables (must start with `REACT_APP_`):

```bash
REACT_APP_API_BASE_URL=http://localhost:5001
REACT_APP_WS_BASE_URL=ws://localhost:5001
REACT_APP_MAX_FILE_SIZE=52428800
```

### LLM Providers
The system supports both OpenAI and Anthropic:

- **OpenAI**: GPT-3.5-turbo, GPT-4, etc.
- **Anthropic**: Claude-3-Sonnet, Claude-3-Opus, etc.

### Model Selection
```python
# Auto-detect (prefers OpenAI if available)
agent = ModularPDFProcessingAgent(model_name="auto")

# Force OpenAI
agent = ModularPDFProcessingAgent(model_name="openai")

# Force Anthropic
agent = ModularPDFProcessingAgent(model_name="anthropic")

# Specific model
agent = ModularPDFProcessingAgent(model_name="gpt-4")
```

### Configuration Validation
Before starting the system, validate your configuration:

```bash
# Run the configuration validation script
python scripts/validate_config.py

# This will check:
# - API keys are set
# - Ports are available
# - Directories exist
# - Configuration values are valid
```

## 📊 API Endpoints

### Enhanced API (FastAPI)

#### Client Management
- `POST /api/clients` - Create new client
- `GET /api/clients` - List all clients
- `GET /api/clients/{client_id}` - Get client details
- `PUT /api/clients/{client_id}` - Update client
- `DELETE /api/clients/{client_id}` - Delete client

#### Folder Management
- `POST /api/folders` - Create new folder
- `GET /api/folders` - List folders (with optional client filter)
- `GET /api/folders/{folder_id}` - Get folder details
- `PUT /api/folders/{folder_id}` - Update folder
- `DELETE /api/folders/{folder_id}` - Delete folder

#### File Management
- `POST /api/files/upload` - Upload file to folder
- `GET /api/files/{file_id}` - Get file details
- `GET /api/folders/{folder_id}/files` - List files in folder
- `PUT /api/files/{file_id}/password` - Update file password
- `DELETE /api/files/{file_id}` - Delete file

#### Batch Processing
- `POST /api/batches` - Create new batch job
- `GET /api/batches` - List batch jobs
- `GET /api/batches/{batch_id}` - Get batch details
- `POST /api/batches/{batch_id}/start` - Start batch processing
- `POST /api/batches/{batch_id}/stop` - Stop batch processing

#### Original Job Routes
- `GET /api/health` - Health check
- `POST /api/upload` - Upload PDF for processing
- `GET /api/jobs/<job_id>/status` - Get job status
- `GET /api/jobs/<job_id>/result` - Get job results
- `GET /api/jobs` - List all jobs
- `POST /api/process-sync` - Process document synchronously

#### Debug Endpoints
- `GET /api/debug/logs` - View processing logs
- `GET /api/debug/files` - View file records
- `GET /api/debug/table-structure` - View database schema

### Frontend Routes

- `/` - Redirects to `/clients`
- `/clients` - Client management interface
- `/folders` - Folder management interface
- `/files` - File management interface
- `/batch-processing` - Batch processing interface
- `/logs` - Processing logs display
- `/artifacts` - Processing artifacts
- `/data` - Data visualization

## 🎯 Use Cases

- **Bank Statements**: Extract account details, transactions, balances
- **Invoices**: Extract vendor info, amounts, dates
- **Contracts**: Extract key terms, parties, dates
- **Reports**: Extract structured data from complex documents
- **Forms**: Extract form fields and responses
- **Client Management**: Organize and track client information
- **Batch Processing**: Handle large volumes of documents efficiently

## 🔒 Security Features

- **File Validation**: Type and size checking
- **Secure Uploads**: Temporary file handling
- **Password Protection**: Secure password handling
- **CORS Configuration**: Controlled cross-origin access
- **Input Sanitization**: Secure filename handling
- **Database Security**: SQL injection prevention and secure queries

## 🚀 Performance

- **Async Processing**: Background job processing
- **Content Truncation**: Smart handling of large documents
- **Progress Tracking**: Real-time status updates via WebSocket
- **Memory Management**: Efficient PDF handling
- **Caching**: LangGraph checkpointing for state persistence
- **Vector Storage**: Fast semantic search with ChromaDB
- **Database Optimization**: Indexed queries and efficient data retrieval

## 🧪 Testing

### Frontend Tests
```bash
cd frontend
npm test
```

### Backend Tests
```bash
cd backend
python -m pytest tests/
```

### Agent Tests
```bash
python test_agent.py
```

### E2E Tests
```bash
cd frontend
npm run test:e2e
```

## 📱 Deployment

### Frontend (React)
```bash
cd frontend
npm run build
# Deploy build/ folder to any static hosting service
```

### Backend (FastAPI)
```bash
cd backend
# Use uvicorn for production
uvicorn app:app --host 0.0.0.0 --port 5001 --workers 4
```

### Docker (Optional)
```bash
docker-compose up -d
```

## 🔧 Troubleshooting

### Common Issues

1. **API Key Errors**: Check your `.env` file and API key validity
2. **PDF Processing Errors**: Verify PDF is not corrupted and password is correct
3. **Context Length Errors**: Large PDFs are automatically truncated
4. **Import Errors**: Ensure all dependencies are installed correctly
5. **Database Connection Errors**: Ensure SQLite is installed and file permissions are correct
6. **ChromaDB Issues**: Verify ChromaDB installation and check disk space
7. **Port Conflicts**: Ensure backend is running on port 5001 and frontend on port 3000

### Debug Mode

Enable detailed logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Debug Endpoints

Use the debug endpoints to troubleshoot:
- `/api/debug/logs` - Check processing logs
- `/api/debug/files` - Verify file records
- `/api/debug/table-structure` - Check database schema

## 🚧 Future Enhancements

### Planned Features
1. **AI Integration**: Full DataFin agent integration for client extraction
2. **Advanced Search**: Semantic search across all stored data
3. **User Authentication**: Role-based access control
4. **Real-time Updates**: Enhanced WebSocket-based live updates
5. **Data Export**: CSV/Excel export functionality
6. **Advanced Analytics**: Processing statistics and insights

### Technical Improvements
1. **Microservices**: Split into separate services
2. **Caching**: Redis integration for performance
3. **Load Balancing**: Horizontal scaling support
4. **Monitoring**: Prometheus/Grafana integration
5. **Testing**: Comprehensive test coverage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project follows the same license as the main DataFin project.

## 🙏 Acknowledgments

- **LangGraph**: For the workflow orchestration framework
- **LangChain**: For LLM integration components
- **React Team**: For the amazing frontend framework
- **Tailwind CSS**: For the utility-first CSS framework
- **FastAPI**: For the high-performance backend framework
- **ChromaDB**: For vector storage capabilities

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the documentation
3. Open an issue on GitHub
4. Contact the development team

---

**Happy PDF Processing! 🎉**
