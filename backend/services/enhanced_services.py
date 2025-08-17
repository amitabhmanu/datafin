"""
Enhanced services for client management, folder management, and batch processing.
"""

import logging
import asyncio
import os
import sys
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from ..models.enhanced_models import (
    Client, Folder, File, BatchJob, AgentWorkflow,
    ClientCreateRequest, FolderCreateRequest, BatchCreateRequest
)
from .database_service import db_service
from .pdf_processing_service import process_pdf_background

logger = logging.getLogger(__name__)


class ClientService:
    """Service for client management operations."""
    
    def __init__(self):
        """Initialize client service."""
        self.db = db_service
    
    async def create_client(self, client_data: ClientCreateRequest) -> Client:
        """Create a new client."""
        try:
            client = Client(
                name=client_data.name,
                gstin=client_data.gstin,
                pan=client_data.pan,
                address=client_data.address,
                contact_info=client_data.contact_info
            )
            
            created_client = self.db.create_client(client)
            logger.info(f"✅ Client created successfully: {created_client.name}")
            return created_client
            
        except Exception as e:
            logger.error(f"❌ Failed to create client: {e}")
            raise
    
    async def get_client(self, client_id: str) -> Optional[Client]:
        """Get client by ID."""
        try:
            return self.db.get_client(client_id)
        except Exception as e:
            logger.error(f"❌ Failed to get client: {e}")
            raise
    
    async def get_clients(self, skip: int = 0, limit: int = 100) -> List[Client]:
        """Get list of clients."""
        try:
            result = self.db.get_clients(skip=skip, limit=limit)
            return result.clients
        except Exception as e:
            logger.error(f"❌ Failed to get clients: {e}")
            raise
    
    async def update_client(self, client_id: str, **kwargs) -> Optional[Client]:
        """Update client information."""
        try:
            return self.db.update_client(client_id, **kwargs)
        except Exception as e:
            logger.error(f"❌ Failed to update client: {e}")
            raise
    
    async def delete_client(self, client_id: str) -> bool:
        """Delete client."""
        try:
            return self.db.delete_client(client_id)
        except Exception as e:
            logger.error(f"❌ Failed to delete client: {e}")
            raise
    
    async def extract_client_from_document(self, document_path: str) -> Optional[Client]:
        """Extract client information from a document using AI."""
        try:
            logger.info(f"🔍 Extracting client info from document: {document_path}")
            
            # Import the PDF agent for document processing
            try:
                import sys
                sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'src'))
                from pdf_agent import ModularPDFProcessingAgent
                from pdf_extractor.pdf_reader import PDFReader
                
                # Initialize PDF reader and agent
                pdf_reader = PDFReader()
                pdf_agent = ModularPDFProcessingAgent()
                
                # Extract text from PDF
                text_content = pdf_reader.extract_text(document_path)
                if not text_content:
                    logger.warning(f"⚠️ No text content extracted from document: {document_path}")
                    # Fallback to basic extraction
                    return self._extract_basic_client_info(document_path)
                
                # Use the agent to extract client information
                client_info = await pdf_agent.extract_client_information(text_content)
                
                if client_info:
                    # Create client object from extracted information
                    client = Client(
                        name=client_info.get("name", "Unknown Client"),
                        gstin=client_info.get("gstin", ""),
                        pan=client_info.get("pan", ""),
                        address=client_info.get("address", ""),
                        source_document_id=str(uuid.uuid4()),
                        extracted_metadata=client_info
                    )
                    
                    logger.info(f"✅ Client information extracted successfully: {client.name}")
                    return client
                else:
                    logger.warning(f"⚠️ No client information could be extracted from document: {document_path}")
                    # Fallback to basic extraction
                    return self._extract_basic_client_info(document_path)
                    
            except (ImportError, Exception) as e:
                logger.warning(f"⚠️ PDF agent not available or failed: {e}")
                # Fallback to basic extraction
                return self._extract_basic_client_info(document_path)
            
        except Exception as e:
            logger.error(f"❌ Failed to extract client from document: {e}")
            # Final fallback to basic extraction
            return self._extract_basic_client_info(document_path)
    
    def _extract_basic_client_info(self, document_path: str) -> Optional[Client]:
        """Fallback method for basic client information extraction."""
        try:
            # Basic extraction using file name and path
            filename = Path(document_path).stem
            
            # Try to extract GSTIN pattern from filename
            import re
            gstin_pattern = r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}'
            gstin_match = re.search(gstin_pattern, filename.upper())
            gstin = gstin_match.group(0) if gstin_match else ""
            
            # Try to extract PAN pattern from filename
            pan_pattern = r'[A-Z]{5}[0-9]{4}[A-Z]{1}'
            pan_match = re.search(pan_pattern, filename.upper())
            pan = pan_match.group(0) if pan_match else ""
            
            # Create basic client info
            client = Client(
                name=filename.replace("_", " ").replace("-", " ").title(),
                gstin=gstin,
                pan=pan,
                address="",
                source_document_id=str(uuid.uuid4()),
                extracted_metadata={
                    "extraction_method": "basic_pattern_matching",
                    "filename": filename,
                    "gstin_detected": bool(gstin),
                    "pan_detected": bool(pan)
                }
            )
            
            logger.info(f"✅ Basic client information extracted: {client.name}")
            return client
            
        except Exception as e:
            logger.error(f"❌ Failed to extract basic client info: {e}")
            return None


class FolderService:
    """Service for folder management operations."""
    
    def __init__(self):
        """Initialize folder service."""
        self.db = db_service
    
    def _get_file_service(self):
        """Get file service instance, creating it if needed."""
        # Import here to avoid circular dependency
        from .enhanced_services import file_service
        return file_service
    
    async def create_folder(self, folder_data: FolderCreateRequest) -> Folder:
        """Create a new folder for a client."""
        try:
            folder = Folder(
                name=folder_data.name,
                client_id=folder_data.client_id,
                description=folder_data.description
            )
            
            created_folder = self.db.create_folder(folder)
            logger.info(f"✅ Folder created successfully: {created_folder.name}")
            return created_folder
            
        except Exception as e:
            logger.error(f"❌ Failed to create folder: {e}")
            raise
    
    async def get_folder(self, folder_id: str) -> Optional[Folder]:
        """Get folder by ID."""
        try:
            return self.db.get_folder(folder_id)
        except Exception as e:
            logger.error(f"❌ Failed to get folder: {e}")
            raise
    
    async def get_folders(self, client_id: Optional[str] = None, skip: int = 0, limit: int = 100) -> List[Folder]:
        """Get list of folders, optionally filtered by client."""
        try:
            result = self.db.get_folders(client_id=client_id, skip=skip, limit=limit)
            return result.folders
        except Exception as e:
            logger.error(f"❌ Failed to get folders: {e}")
            raise
    
    async def update_folder(self, folder_id: str, **kwargs) -> Optional[Folder]:
        """Update folder information."""
        try:
            logger.info(f"🔄 Updating folder: {folder_id}")
            
            # Get current folder
            current_folder = await self.get_folder(folder_id)
            if not current_folder:
                logger.warning(f"⚠️ Folder not found for update: {folder_id}")
                return None
            
            # Update folder attributes
            update_data = {}
            for key, value in kwargs.items():
                if hasattr(current_folder, key) and value is not None:
                    update_data[key] = value
            
            if not update_data:
                logger.warning(f"⚠️ No valid fields to update for folder: {folder_id}")
                return current_folder
            
            # Update in database
            updated_folder = self.db.update_folder(folder_id, update_data)
            if updated_folder:
                logger.info(f"✅ Folder updated successfully: {folder_id}")
                return updated_folder
            else:
                logger.error(f"❌ Failed to update folder in database: {folder_id}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Failed to update folder: {e}")
            raise
    
    async def delete_folder(self, folder_id: str) -> bool:
        """Delete folder and all associated files."""
        try:
            logger.info(f"🗑️ Deleting folder: {folder_id}")
            
            # Get folder to check if it exists
            folder = await self.get_folder(folder_id)
            if not folder:
                logger.warning(f"⚠️ Folder not found for deletion: {folder_id}")
                return False
            
            # Get all files in the folder
            file_service = self._get_file_service()
            files = await file_service.get_files(folder_id)
            
            # Delete all files in the folder
            for file in files:
                try:
                    await file_service.delete_file(file.id)
                    logger.info(f"🗑️ Deleted file: {file.filename}")
                except Exception as e:
                    logger.error(f"❌ Failed to delete file {file.filename}: {e}")
                    # Continue with other files even if one fails
            
            # Delete folder from database
            success = self.db.delete_folder(folder_id)
            if success:
                logger.info(f"✅ Folder deleted successfully: {folder_id}")
                return True
            else:
                logger.error(f"❌ Failed to delete folder from database: {folder_id}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Failed to delete folder: {e}")
            raise
    
    async def get_folder_stats(self, folder_id: str) -> Dict[str, Any]:
        """Get folder statistics."""
        try:
            folder = await self.get_folder(folder_id)
            if not folder:
                return {}
            
            return {
                "total_files": folder.total_files,
                "processed_files": folder.processed_files,
                "pending_files": folder.total_files - folder.processed_files,
                "completion_percentage": (folder.processed_files / folder.total_files * 100) if folder.total_files > 0 else 0
            }
        except Exception as e:
            logger.error(f"❌ Failed to get folder stats: {e}")
            raise


class FileService:
    """Service for file management operations."""
    
    def __init__(self):
        """Initialize file service."""
        self.db = db_service
        # Import configuration
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
        from config.settings import UPLOAD_DIR
        
        self.upload_folder = Path(UPLOAD_DIR)
        # Don't create directory during import, only when needed
    
    async def upload_file(self, file_data: bytes, filename: str, folder_id: str, 
                         client_id: str, password: Optional[str] = None) -> File:
        """Upload a file to a specific folder."""
        try:
            # Validate folder exists
            folder = self.db.get_folder(folder_id)
            if not folder:
                raise ValueError(f"Folder not found: {folder_id}")
            
            # Ensure upload directory exists
            self.upload_folder.mkdir(parents=True, exist_ok=True)
            
            # Check for duplicate files in the same folder
            existing_files = self.db.get_files(folder_id)
            for existing_file in existing_files:
                if (existing_file['filename'] == filename and 
                    existing_file['file_size'] == len(file_data)):
                    logger.warning(f"⚠️ Duplicate file detected: {filename} (size: {len(file_data)} bytes)")
                    raise ValueError(f"File '{filename}' already exists in this folder with the same size. Duplicate uploads are not allowed.")
            
            # Create unique file path
            file_id = str(uuid.uuid4())
            file_extension = Path(filename).suffix
            file_path = self.upload_folder / f"{file_id}{file_extension}"
            
            # Save file to disk
            with open(file_path, "wb") as f:
                f.write(file_data)
            
            # Detect password protection for PDF files
            is_password_protected = False
            if file_extension.lower() == '.pdf':
                is_password_protected = self._detect_pdf_password_protection(file_path)
                logger.info(f"🔐 PDF password protection detected: {is_password_protected}")
            
            # Create file record
            file = File(
                id=file_id,
                filename=filename,
                folder_id=folder_id,
                client_id=client_id,
                file_path=str(file_path),
                file_size=len(file_data),
                file_type=self._get_mime_type(file_extension),
                is_password_protected=is_password_protected,
                password=password
            )
            
            created_file = self.db.create_file(file)
            logger.info(f"✅ File uploaded successfully: {filename}")
            return created_file
            
        except Exception as e:
            logger.error(f"❌ Failed to upload file: {e}")
            raise
    
    def get_file(self, file_id: str) -> Optional[File]:
        """Get file by ID."""
        try:
            logger.info(f"🔍 FileService.get_file called for file_id: {file_id}")
            file_result = self.db.get_file(file_id)
            if file_result:
                logger.info(f"✅ File found in database:")
                logger.info(f"   - ID: {file_result.id}")
                logger.info(f"   - Filename: {file_result.filename}")
                logger.info(f"   - File path: {file_result.file_path}")
                logger.info(f"   - File size: {file_result.file_size}")
                logger.info(f"   - File type: {file_result.file_type}")
                logger.info(f"   - Processing status: {file_result.processing_status}")
            else:
                logger.warning(f"⚠️ No file found in database for file_id: {file_id}")
            return file_result
        except Exception as e:
            logger.error(f"❌ Failed to get file: {e}")
            logger.error(f"❌ Error type: {type(e).__name__}")
            import traceback
            logger.error(f"❌ Full traceback: {traceback.format_exc()}")
            raise
    
    async def get_files(self, folder_id: str, skip: int = 0, limit: int = 100) -> List[File]:
        """Get list of files in a folder."""
        try:
            db_files = self.db.get_files(folder_id, skip=skip, limit=limit)
            
            # Convert database dictionaries to File model objects
            files = []
            for file_dict in db_files:
                try:
                    # Handle datetime fields
                    if 'upload_timestamp' in file_dict and file_dict['upload_timestamp']:
                        if isinstance(file_dict['upload_timestamp'], str):
                            from datetime import datetime
                            file_dict['upload_timestamp'] = datetime.fromisoformat(file_dict['upload_timestamp'].replace('Z', '+00:00'))
                    
                    if 'processing_started_at' in file_dict and file_dict['processing_started_at']:
                        if isinstance(file_dict['processing_started_at'], str):
                            from datetime import datetime
                            file_dict['processing_started_at'] = datetime.fromisoformat(file_dict['processing_started_at'].replace('Z', '+00:00'))
                    
                    if 'processing_completed_at' in file_dict and file_dict['processing_completed_at']:
                        if isinstance(file_dict['processing_completed_at'], str):
                            from datetime import datetime
                            file_dict['processing_completed_at'] = datetime.fromisoformat(file_dict['processing_completed_at'].replace('Z', '+00:00'))
                    
                    # Create File model object
                    file_obj = File(**file_dict)
                    files.append(file_obj)
                    
                except Exception as e:
                    logger.warning(f"⚠️ Failed to convert file dict to model: {e}")
                    continue
            
            return files
        except Exception as e:
            logger.error(f"❌ Failed to get files: {e}")
            raise

    async def get_all_files(self, skip: int = 0, limit: int = 100) -> List[File]:
        """Get all files across all folders."""
        try:
            db_files = self.db.get_all_files(skip, limit)
            
            # Convert database dictionaries to File model objects
            files = []
            for file_dict in db_files:
                try:
                    # Handle datetime fields
                    if 'upload_timestamp' in file_dict and file_dict['upload_timestamp']:
                        if isinstance(file_dict['upload_timestamp'], str):
                            from datetime import datetime
                            file_dict['upload_timestamp'] = datetime.fromisoformat(file_dict['upload_timestamp'].replace('Z', '+00:00'))
                    
                    if 'processing_started_at' in file_dict and file_dict['processing_started_at']:
                        if isinstance(file_dict['processing_started_at'], str):
                            from datetime import datetime
                            file_dict['processing_started_at'] = datetime.fromisoformat(file_dict['processing_started_at'].replace('Z', '+00:00'))
                    
                    if 'processing_completed_at' in file_dict and file_dict['processing_completed_at']:
                        if isinstance(file_dict['processing_completed_at'], str):
                            from datetime import datetime
                            file_dict['processing_completed_at'] = datetime.fromisoformat(file_dict['processing_completed_at'].replace('Z', '+00:00'))
                    
                    # Create File model object
                    file_obj = File(**file_dict)
                    files.append(file_obj)
                    
                except Exception as e:
                    logger.warning(f"⚠️ Failed to convert file dict to model: {e}")
                    continue
            
            return files
        except Exception as e:
            logger.error(f"❌ Failed to get all files: {e}")
            raise
    
    def update_file_password(self, file_id: str, password: str) -> bool:
        """Update file password."""
        try:
            success = self.db.update_file_password(file_id, password)
            if success:
                logger.info(f"🔐 Password updated successfully for file: {file_id}")
            return success
        except Exception as e:
            logger.error(f"❌ Failed to update file password: {e}")
            raise
    
    def delete_file(self, file_id: str) -> bool:
        """Delete file from storage and database."""
        try:
            logger.info(f"🗑️ Starting file deletion for ID: {file_id}")
            
            file = self.get_file(file_id)
            if not file:
                logger.warning(f"File not found for deletion: {file_id}")
                return False
            
            logger.info(f"🗑️ Deleting file: {file.filename} from path: {file.file_path}")
            
            # Delete physical file
            file_path = Path(file.file_path)
            if file_path.exists():
                file_path.unlink()
                logger.info(f"🗑️ Physical file deleted: {file.file_path}")
            else:
                logger.warning(f"Physical file not found: {file.file_path}")
            
            # Delete from database
            logger.info(f"🗑️ Deleting file record from database: {file_id}")
            success = self.db.delete_file(file_id)
            if success:
                logger.info(f"✅ File deleted from database: {file.filename}")
                return True
            else:
                logger.error(f"❌ Failed to delete file from database: {file_id}")
                return False
            
        except Exception as e:
            logger.error(f"❌ Failed to delete file: {e}")
            raise
    
    def check_for_duplicates(self, filename: str, file_size: int, folder_id: str) -> bool:
        """Check if a file with the same name and size already exists in the folder."""
        try:
            existing_files = self.db.get_files(folder_id)
            for existing_file in existing_files:
                if (existing_file['filename'] == filename and 
                    existing_file['file_size'] == file_size):
                    return True
            return False
        except Exception as e:
            logger.error(f"❌ Failed to check for duplicates: {e}")
            raise
    
    def _get_mime_type(self, file_extension: str) -> str:
        """Get MIME type from file extension."""
        mime_types = {
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.txt': 'text/plain'
        }
        return mime_types.get(file_extension.lower(), 'application/octet-stream')
    
    def _detect_pdf_password_protection(self, file_path: Path) -> bool:
        """Detect if a PDF file is password protected."""
        try:
            # Try to import PyPDF2 for password detection
            try:
                from PyPDF2 import PdfReader
                with open(file_path, 'rb') as file:
                    pdf_reader = PdfReader(file)
                    return pdf_reader.is_encrypted
            except ImportError:
                logger.warning("PyPDF2 not available, cannot detect PDF password protection")
                return False
            except Exception as e:
                logger.warning(f"Error detecting PDF password protection: {e}")
                return False
        except Exception as e:
            logger.error(f"Failed to detect PDF password protection: {e}")
            return False


class BatchProcessingService:
    """Service for batch processing operations."""
    
    def __init__(self):
        """Initialize batch processing service."""
        self.db = db_service
        self.pdf_service = None  # Using process_pdf_background function instead
        self.active_batches: Dict[str, asyncio.Task] = {}
    
    async def create_batch_job(self, batch_data: BatchCreateRequest) -> BatchJob:
        """Create a new batch processing job."""
        try:
            # Get folder and count files
            folder = self.db.get_folder(batch_data.folder_id)
            if not folder:
                raise ValueError(f"Folder not found: {batch_data.folder_id}")
            
            # Count files in folder
            files = self.db.get_files(batch_data.folder_id)
            total_files = len(files)
            
            batch = BatchJob(
                folder_id=batch_data.folder_id,
                client_id=batch_data.client_id,
                total_files=total_files
            )
            
            created_batch = self.db.create_batch_job(batch)
            logger.info(f"✅ Batch job created: {created_batch.id} with {total_files} files")
            return created_batch
            
        except Exception as e:
            logger.error(f"❌ Failed to create batch job: {e}")
            raise
    
    async def start_batch_processing(self, batch_id: str) -> bool:
        """Start processing a batch job."""
        try:
            batch = self.db.get_batch_job(batch_id)
            if not batch:
                raise ValueError(f"Batch job not found: {batch_id}")
            
            if batch.status != "pending":
                raise ValueError(f"Batch job is not in pending status: {batch.status}")
            
            # Update status to processing
            self.db.update_batch_status(batch_id, "processing")
            
            # Start processing in background
            task = asyncio.create_task(self._process_batch(batch_id))
            self.active_batches[batch_id] = task
            
            logger.info(f"🚀 Batch processing started: {batch_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to start batch processing: {e}")
            raise
    
    async def get_batch_status(self, batch_id: str) -> Optional[BatchJob]:
        """Get current batch job status."""
        try:
            return self.db.get_batch_job(batch_id)
        except Exception as e:
            logger.error(f"❌ Failed to get batch status: {e}")
            raise
    
    async def get_batch_jobs(self, skip: int = 0, limit: int = 100) -> List[BatchJob]:
        """Get list of batch jobs."""
        try:
            result = self.db.get_batch_jobs(skip=skip, limit=limit)
            return result.batches
        except Exception as e:
            logger.error(f"❌ Failed to get batch jobs: {e}")
            raise
    
    async def _process_batch(self, batch_id: str):
        """Process batch job in background."""
        try:
            batch = self.db.get_batch_job(batch_id)
            if not batch:
                return
            
            # Get files in folder
            files = self.db.get_files(batch.folder_id)
            processed_files = 0
            failed_files = 0
            
            # Process each file
            for file in files:
                try:
                    if file['processing_status'] == "pending":
                        # Update file status to processing
                        self.db.update_file_status(file['id'], "processing")
                        
                        # Process file with PDF service
                        if file['file_type'] == "application/pdf":
                            result = await process_pdf_background(
                                str(uuid.uuid4()),  # Generate a job ID for this file
                                file['file_path'], 
                                password=file.get('password')
                            )
                            
                            # Update file with extracted data
                            self.db.update_file_status(
                                file['id'], 
                                "completed", 
                                extracted_data=result
                            )
                            processed_files += 1
                        else:
                            # Skip non-PDF files for now
                            self.db.update_file_status(file['id'], "skipped")
                            processed_files += 1
                    
                    # Update batch progress
                    self.db.update_batch_status(
                        batch_id, 
                        "processing", 
                        processed_files=processed_files,
                        failed_files=failed_files
                    )
                    
                except Exception as e:
                    logger.error(f"❌ Failed to process file {file['filename']}: {e}")
                    failed_files += 1
                    self.db.update_file_status(file['id'], "failed")
                    
                    # Update batch progress
                    self.db.update_batch_status(
                        batch_id, 
                        "processing", 
                        processed_files=processed_files,
                        failed_files=failed_files
                    )
            
            # Mark batch as completed
            self.db.update_batch_status(
                batch_id, 
                "completed", 
                processed_files=processed_files,
                failed_files=failed_files
            )
            
            # Remove from active batches
            if batch_id in self.active_batches:
                del self.active_batches[batch_id]
            
            logger.info(f"✅ Batch processing completed: {batch_id}")
            
        except Exception as e:
            logger.error(f"❌ Batch processing failed: {batch_id}: {e}")
            self.db.update_batch_status(batch_id, "failed")
            
            # Remove from active batches
            if batch_id in self.active_batches:
                del self.active_batches[batch_id]
    
    async def stop_batch_processing(self, batch_id: str) -> bool:
        """Stop a running batch job."""
        try:
            if batch_id in self.active_batches:
                task = self.active_batches[batch_id]
                task.cancel()
                del self.active_batches[batch_id]
                
                # Update batch status
                self.db.update_batch_status(batch_id, "stopped")
                logger.info(f"⏹️ Batch processing stopped: {batch_id}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"❌ Failed to stop batch processing: {e}")
            raise


# Global service instances
client_service = ClientService()
folder_service = FolderService()
file_service = FileService()
batch_service = BatchProcessingService()
