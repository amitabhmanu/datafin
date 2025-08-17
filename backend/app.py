"""
Refactored FastAPI Backend for DataFin Financial Statement Processing Agent Frontend

This is the main application file that imports and uses modular components:
- Models: Data structures for jobs and responses
- Services: Business logic for job management and PDF processing
- Routes: API endpoints and WebSocket handlers
- Utils: WebSocket management and communication utilities
"""

import os
import uuid
import logging
from pathlib import Path
from typing import Optional

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Import configuration
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import BACKEND_PORT, MAX_FILE_SIZE, UPLOAD_DIR

# Import modular components
from .services import job_service
from .routes import job_router, websocket_router, enhanced_router, config_router
from .utils import websocket_manager

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="DataFin Financial Statement Processing API",
    description="API for processing financial statement PDF documents using DataFin LangGraph agents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(job_router)
app.include_router(websocket_router)
app.include_router(enhanced_router)
app.include_router(config_router)

# Configuration from settings
UPLOAD_FOLDER = Path(UPLOAD_DIR)
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE

# Create directories if they don't exist
UPLOAD_FOLDER.mkdir(exist_ok=True)

# Global agent variable (will be initialized later)
agent = None


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global agent
    
    try:
        # Import the DataFin Financial Statement Processing Agent
        import sys
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
        
        # Import the available agent
        from pdf_agent import PDFProcessingAgent
        agent = PDFProcessingAgent(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            model_name="auto"
        )
        logger.info(f"✅ DataFin Financial Statement Processing Agent initialized with {agent.llm_provider} provider")
            
    except Exception as e:
        logger.error(f"❌ Failed to initialize DataFin Financial Statement Processing Agent: {e}")
        agent = None


@app.get("/", response_model=dict)
async def root():
    """Root endpoint."""
    return {
        "message": "PDF Processing API",
        "version": "1.0.0",
        "status": "running"
    }


@app.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    password: Optional[str] = Form(None)
):
    """Upload a PDF file for processing."""
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Validate file size
    if file.size and file.size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File size exceeds 50MB limit")
    
    try:
        # Generate a unique job ID
        job_id = str(uuid.uuid4())
        
        # Save uploaded file with job ID
        file_path = UPLOAD_FOLDER / f"{job_id}_{file.filename}"
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        logger.info(f"📁 File uploaded successfully: {file_path} (Job ID: {job_id})")
        
        # Return job ID for tracking
        return {
            "success": True,
            "job_id": job_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "message": "File uploaded successfully"
        }
        
    except Exception as e:
        logger.error(f"❌ File upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/api/process")
async def process_file(
    job_id: str = Form(...),
    password: Optional[str] = Form(None)
):
    """Process an uploaded PDF file asynchronously."""
    if not agent:
        raise HTTPException(status_code=503, detail="DataFin Financial Statement Processing Agent not available")
    
    try:
        # Find the uploaded file by job ID
        upload_folder = UPLOAD_FOLDER
        file_pattern = f"{job_id}_*.pdf"
        matching_files = list(upload_folder.glob(file_pattern))
        
        if not matching_files:
            raise HTTPException(status_code=404, detail="Uploaded file not found")
        
        file_path = matching_files[0]
        logger.info(f"🚀 Processing uploaded file: {file_path} (Job ID: {job_id})")
        
        # Process with agent using intelligent chunking
        result = agent.process_document(str(file_path), password=password)
        
        # Add processing metadata
        if isinstance(result, dict):
            result["metadata"] = {
                "processing_time": "Real processing time",
                "agent_provider": agent.llm_provider,
                "model": "Intelligent chunking system",
                "extraction_method": "Intelligent chunking with LLM"
            }
        else:
            result = {
                "success": True,
                "extracted_data": result,
                "metadata": {
                    "processing_time": "Real processing time",
                    "agent_provider": agent.llm_provider,
                    "model": "Intelligent chunking system",
                    "extraction_method": "Intelligent chunking with LLM"
                }
            }
        
        # Clean up uploaded file after processing
        file_path.unlink(missing_ok=True)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Processing failed for job {job_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@app.post("/api/process-sync")
async def process_sync(
    file: UploadFile = File(...),
    password: Optional[str] = Form(None),
    folder_id: Optional[str] = Form(None),
    client_id: Optional[str] = Form(None)
):
    """Synchronous PDF processing endpoint."""
    logger.info(f"🚀 process_sync called with:")
    logger.info(f"   - filename: {file.filename}")
    logger.info(f"   - file size: {file.size}")
    logger.info(f"   - folder_id: {folder_id}")
    logger.info(f"   - client_id: {client_id}")
    logger.info(f"   - password provided: {password is not None}")
    
    if not agent:
        error_msg = "DataFin Financial Statement Processing Agent not available"
        logger.error(f"❌ {error_msg}")
        raise HTTPException(status_code=503, detail=error_msg)
    
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        logger.error(f"❌ Invalid file type: {file.filename}")
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Validate file size
    if file.size and file.size > MAX_FILE_SIZE_BYTES:
        logger.error(f"❌ File too large: {file.size} bytes")
        raise HTTPException(status_code=413, detail="File size exceeds 50MB limit")
    
    try:
        logger.info(f"✅ File validation passed, proceeding with processing")
        
        # Generate a job ID for this processing session
        job_id = str(uuid.uuid4())
        logger.info(f"🔍 Generated job_id: {job_id}")
        
        # If folder_id and client_id are not provided, create a temporary file ID
        if not folder_id or not client_id:
            logger.info(f"🔍 No folder_id or client_id provided, creating temporary file record")
            # Create a temporary file record for logging purposes
            try:
                from services.enhanced_services import FileService, ClientService, FolderService
                file_service = FileService()
                client_service = ClientService()
                folder_service = FolderService()
                logger.info(f"✅ Successfully imported services from enhanced_services")
            except ImportError as import_error:
                logger.error(f"❌ Failed to import services: {import_error}")
                raise HTTPException(status_code=500, detail=f"Service import failed: {str(import_error)}")
            
            # Read file content
            try:
                file_content = await file.read()
                logger.info(f"✅ File content read successfully, size: {len(file_content)} bytes")
            except Exception as read_error:
                logger.error(f"❌ Failed to read file content: {read_error}")
                raise HTTPException(status_code=500, detail=f"File read failed: {str(read_error)}")
            
            # Create temporary client and folder for this processing session
            try:
                from models.enhanced_models import ClientCreateRequest, FolderCreateRequest
                
                temp_client_data = ClientCreateRequest(
                    name=f"temp_client_{job_id}",
                    gstin="TEMP",
                    pan="TEMP",
                    address="Temporary client for processing",
                    contact_info={"email": "temp@processing.local"}
                )
                
                temp_folder_data = FolderCreateRequest(
                    name=f"temp_folder_{job_id}",
                    client_id="",  # Will be set after client creation
                    description="Temporary folder for processing"
                )
                
                # Create temporary client first
                temp_client = await client_service.create_client(temp_client_data)
                logger.info(f"✅ Created temporary client: {temp_client.id}")
                
                # Update folder data with client ID
                temp_folder_data.client_id = temp_client.id
                
                # Create temporary folder
                temp_folder = await folder_service.create_folder(temp_folder_data)
                logger.info(f"✅ Created temporary folder: {temp_folder.id}")
                
                temp_folder_id = temp_folder.id
                temp_client_id = temp_client.id
                
            except Exception as temp_creation_error:
                logger.error(f"❌ Failed to create temporary client/folder: {temp_creation_error}")
                raise HTTPException(status_code=500, detail=f"Temporary record creation failed: {str(temp_creation_error)}")
            
            logger.info(f"🔍 Creating temporary file record with folder_id: {temp_folder_id}, client_id: {temp_client_id}")
            
            # Upload file to database with temporary IDs
            try:
                uploaded_file = await file_service.upload_file(
                    file_content, file.filename, temp_folder_id, temp_client_id, password
                )
                logger.info(f"✅ File uploaded to database: {uploaded_file}")
            except Exception as upload_error:
                logger.error(f"❌ Failed to upload file to database: {upload_error}")
                raise HTTPException(status_code=500, detail=f"Database upload failed: {str(upload_error)}")
            
            if not uploaded_file or not hasattr(uploaded_file, 'id'):
                logger.error(f"❌ Uploaded file missing ID: {uploaded_file}")
                raise HTTPException(status_code=500, detail="Failed to create temporary file record")
            
            file_id = uploaded_file.id
            logger.info(f"✅ Created temporary file record with ID: {file_id}")
        else:
            logger.info(f"🔍 Using provided folder_id: {folder_id}, client_id: {client_id}")
            # First, upload the file to get a proper file ID
            try:
                from services.enhanced_services import FileService
                file_service = FileService()
                logger.info(f"✅ Successfully imported FileService from enhanced_services")
            except ImportError as import_error:
                logger.error(f"❌ Failed to import FileService: {import_error}")
                raise HTTPException(status_code=500, detail=f"Service import failed: {str(import_error)}")
            
            # Read file content
            try:
                file_content = await file.read()
                logger.info(f"✅ File content read successfully, size: {len(file_content)} bytes")
            except Exception as read_error:
                logger.error(f"❌ Failed to read file content: {read_error}")
                raise HTTPException(status_code=500, detail=f"File read failed: {str(read_error)}")
            
            # Upload file to database
            try:
                uploaded_file = await file_service.upload_file(
                    file_content, file.filename, folder_id, client_id, password
                )
                logger.info(f"✅ File uploaded to database: {uploaded_file}")
            except Exception as upload_error:
                logger.error(f"❌ Failed to upload file to database: {upload_error}")
                raise HTTPException(status_code=500, detail=f"Database upload failed: {str(upload_error)}")
            
            if not uploaded_file or not hasattr(uploaded_file, 'id'):
                logger.error(f"❌ Uploaded file missing ID: {uploaded_file}")
                raise HTTPException(status_code=500, detail="Failed to upload file")
            
            file_id = uploaded_file.id
            logger.info(f"✅ File uploaded with ID: {file_id}")
        
        logger.info(f"🔍 Final file_id for logging: {file_id}")
        logger.info(f"🔍 Job ID: {job_id}")
        logger.info(f"🔍 Folder ID: {folder_id}")
        logger.info(f"🔍 Client ID: {client_id}")
        
        # Store processing logs in the database
        try:
            from services.logging_service import logging_service
            
            # Validate agent is properly initialized
            if not agent:
                error_msg = "DataFin Financial Statement Processing Agent is not available"
                logger.error(f"❌ {error_msg}")
                raise HTTPException(status_code=503, detail=error_msg)
            
            logger.info(f"🔍 Agent validation:")
            logger.info(f"   - Agent object: {agent}")
            logger.info(f"   - Agent type: {type(agent)}")
            logger.info(f"   - Agent has process_document: {hasattr(agent, 'process_document')}")
            logger.info(f"   - Agent has llm_provider: {hasattr(agent, 'llm_provider')}")
            if hasattr(agent, 'llm_provider'):
                logger.info(f"   - LLM Provider: {agent.llm_provider}")
            
            # Log the processing start
            logger.info(f"🔍 About to call logging_service.log_and_broadcast for start")
            logger.info(f"🔍 Parameters: job_id={job_id}, file_id={file_id}, level=INFO, message='PDF processing started', step='initialization'")
            
            await logging_service.log_and_broadcast(
                job_id=job_id,
                file_id=file_id,
                level="INFO",
                message="PDF processing started",
                step="initialization"
            )
            
            logger.info(f"✅ Successfully logged processing start")
            
            # Process with agent using intelligent chunking
            logger.info(f"🚀 Processing PDF with intelligent chunking: {file.filename}")
            
            # Save file temporarily for processing
            temp_file_path = UPLOAD_FOLDER / f"temp_{uuid.uuid4()}_{file.filename}"
            with open(temp_file_path, "wb") as buffer:
                # Read file content again if we didn't already
                if 'file_content' not in locals():
                    file_content = await file.read()
                buffer.write(file_content)
            
            # Validate temporary file was created successfully
            logger.info(f"🔍 Temporary file validation:")
            logger.info(f"   - Temp file path: {temp_file_path}")
            logger.info(f"   - File exists: {temp_file_path.exists()}")
            logger.info(f"   - File size: {temp_file_path.stat().st_size if temp_file_path.exists() else 'N/A'}")
            
            if not temp_file_path.exists():
                error_msg = f"Failed to create temporary file: {temp_file_path}"
                logger.error(f"❌ {error_msg}")
                raise HTTPException(status_code=500, detail=error_msg)
            
            if temp_file_path.stat().st_size == 0:
                error_msg = f"Temporary file is empty: {temp_file_path}"
                logger.error(f"❌ {error_msg}")
                raise HTTPException(status_code=500, detail=error_msg)
            
            logger.info(f"✅ Temporary file created successfully")
            
            # Call the real agent
            logger.info(f"🔍 Calling agent.process_document with file: {temp_file_path}")
            try:
                result = agent.process_document(str(temp_file_path), password=password)
                logger.info(f"🔍 Agent returned result: {type(result)} - {result}")
            except Exception as agent_error:
                logger.error(f"❌ Agent processing failed with error: {agent_error}")
                logger.error(f"❌ Error type: {type(agent_error)}")
                import traceback
                logger.error(f"❌ Full traceback: {traceback.format_exc()}")
                
                # Create error result
                result = {
                    "success": False,
                    "errors": [f"Agent processing failed: {str(agent_error)}"],
                    "metadata": {
                        "processing_time": "Failed",
                        "agent_provider": getattr(agent, 'llm_provider', 'unknown'),
                        "model_used": "Failed",
                        "extraction_method": "Failed",
                        "file_id": file_id,
                        "job_id": job_id,
                        "error_details": str(agent_error)
                    }
                }
                
                logger.info(f"🔍 Created error result: {result}")
            
            # Add processing metadata
            if isinstance(result, dict):
                logger.info(f"🔍 Result is a dictionary with keys: {list(result.keys())}")
                result["metadata"] = {
                    "processing_time": "Real processing time",
                    "agent_provider": agent.llm_provider,
                    "model_used": "Intelligent chunking system",
                    "extraction_method": "Intelligent chunking with LLM",
                    "file_id": file_id,
                    "job_id": job_id
                }
            else:
                logger.info(f"🔍 Result is not a dictionary, converting to dict. Type: {type(result)}")
                result = {
                    "success": True,
                    "extracted_data": result,
                    "metadata": {
                        "processing_time": "Real processing time",
                        "agent_provider": agent.llm_provider,
                        "model_used": "Intelligent chunking system",
                        "extraction_method": "Intelligent chunking with LLM",
                        "file_id": file_id,
                        "job_id": job_id
                    }
                }
            
            logger.info(f"🔍 Final result after metadata addition: {result}")
            
            # Log the processing result
            if result.get("success", False):
                logger.info(f"✅ Processing succeeded, logging success")
                logger.info(f"🔍 About to call logging_service.log_and_broadcast for completion")
                logger.info(f"🔍 Parameters: job_id={job_id}, file_id={file_id}, level=SUCCESS, message='PDF processing completed successfully', step='completion'")
                
                await logging_service.log_and_broadcast(
                    job_id=job_id,
                    file_id=file_id,
                    level="SUCCESS",
                    message="PDF processing completed successfully",
                    step="completion"
                )
                
                logger.info(f"✅ Successfully logged completion")
            else:
                logger.warning(f"⚠️ Processing failed, logging error. Result: {result}")
                error_details = result.get('metadata', {}).get('errors', result.get('errors', ['Unknown error']))
                if isinstance(error_details, list):
                    error_message = f"PDF processing failed: {', '.join(error_details)}"
                else:
                    error_message = f"PDF processing failed: {error_details}"
                
                logger.info(f"🔍 About to call logging_service.log_and_broadcast for error")
                logger.info(f"🔍 Parameters: job_id={job_id}, file_id={file_id}, level=ERROR, message='{error_message}', step='error'")
                
                await logging_service.log_and_broadcast(
                    job_id=job_id,
                    file_id=file_id,
                    level="ERROR",
                    message=error_message,
                    step="error"
                )
                
                logger.info(f"✅ Successfully logged error")
            
            # Clean up temp file
            temp_file_path.unlink(missing_ok=True)
            
            return result
                
        except Exception as log_error:
            logger.warning(f"Failed to store processing logs: {log_error}")
            # Clean up temp file on error
            if 'temp_file_path' in locals():
                temp_file_path.unlink(missing_ok=True)
            raise HTTPException(status_code=500, detail=f"Processing failed: {str(log_error)}")
        
    except Exception as e:
        logger.error(f"❌ process_sync failed with exception: {e}")
        logger.error(f"❌ Exception type: {type(e)}")
        import traceback
        logger.error(f"❌ Full traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@app.get("/api/agent-status")
async def get_agent_status():
    """Get the status of the DataFin financial statement processing agent."""
    if agent:
        return {
            "status": "available",
            "provider": agent.llm_provider,
            "model": getattr(agent.llm, 'model_name', 'unknown'),
            "timestamp": "now"
        }
    else:
        return {
            "status": "unavailable",
            "error": "Agent not initialized",
            "timestamp": "now"
        }


@app.get("/api/stats")
async def get_stats():
    """Get system statistics."""
    try:
        # Count files in uploads folder
        upload_folder = UPLOAD_FOLDER
        pdf_files = list(upload_folder.glob("*.pdf")) if upload_folder.exists() else []
        
        # Get basic stats
        stats = {
            "total_files": len(pdf_files),
            "total_size_mb": sum(f.stat().st_size for f in pdf_files) / (1024 * 1024) if pdf_files else 0,
            "agent_status": "available" if agent else "unavailable",
            "timestamp": "now"
        }
        
        return stats
        
    except Exception as e:
        logger.error(f"❌ Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


@app.get("/api/debug/logs")
async def debug_logs():
    """Debug endpoint to check what logs exist in the database."""
    try:
        from services.database_service import DatabaseService
        db_service = DatabaseService()
        
        # Get all processing logs
        with db_service._get_connection() as conn:
            cursor = conn.execute("""
                SELECT id, job_id, file_id, log_level, message, step, timestamp
                FROM processing_logs 
                ORDER BY timestamp DESC 
                LIMIT 50
            """)
            
            logs = []
            for row in cursor.fetchall():
                log = {
                    "id": row[0],
                    "job_id": row[1],
                    "file_id": row[2],
                    "level": row[3],
                    "message": row[4],
                    "step": row[5],
                    "timestamp": str(row[6])
                }
                logs.append(log)
        
        return {
            "total_logs": len(logs),
            "logs": logs
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get debug logs: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get debug logs: {str(e)}")


@app.get("/api/debug/files")
async def debug_files():
    """Debug endpoint to check what files exist in the database."""
    try:
        from services.database_service import DatabaseService
        db_service = DatabaseService()
        
        # Get all files
        with db_service._get_connection() as conn:
            cursor = conn.execute("""
                SELECT id, filename, file_path, file_size, file_type, processing_status, uploaded_at
                FROM files 
                ORDER BY uploaded_at DESC 
                LIMIT 50
            """)
            
            files = []
            for row in cursor.fetchall():
                file_info = {
                    "id": row[0],
                    "filename": row[1],
                    "file_path": row[2],
                    "file_size": row[3],
                    "file_type": row[4],
                    "processing_status": row[5],
                    "uploaded_at": str(row[6])
                }
                files.append(file_info)
        
        return {
            "total_files": len(files),
            "files": files
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get debug files: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get debug files: {str(e)}")


@app.get("/api/debug/table-structure")
async def debug_table_structure():
    """Debug endpoint to check the processing_logs table structure."""
    try:
        from services.database_service import DatabaseService
        db_service = DatabaseService()
        
        # Get table structure
        with db_service._get_connection() as conn:
            cursor = conn.execute("PRAGMA table_info(processing_logs)")
            
            columns = []
            for row in cursor.fetchall():
                column = {
                    "cid": row[0],
                    "name": row[1],
                    "type": row[2],
                    "notnull": row[3],
                    "default_value": row[4],
                    "pk": row[5]
                }
                columns.append(column)
        
        return {
            "table": "processing_logs",
            "columns": columns
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get table structure: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get table structure: {str(e)}")


@app.get("/api/debug/files-table-structure")
async def debug_files_table_structure():
    """Debug endpoint to check the files table structure."""
    try:
        from services.database_service import DatabaseService
        db_service = DatabaseService()
        
        # Get table structure
        with db_service._get_connection() as conn:
            cursor = conn.execute("PRAGMA table_info(files)")
            
            columns = []
            for row in cursor.fetchall():
                column = {
                    "cid": row[0],
                    "name": row[1],
                    "type": row[2],
                    "notnull": row[3],
                    "default_value": row[4],
                    "pk": row[5]
                }
                columns.append(column)
        
        return {
            "table": "files",
            "columns": columns
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to get files table structure: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get files table structure: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    from config.settings import BACKEND_HOST, BACKEND_PORT
    uvicorn.run(app, host=BACKEND_HOST, port=BACKEND_PORT)
