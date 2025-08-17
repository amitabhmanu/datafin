"""
Enhanced API routes for client management, folder management, and batch processing.
"""

import logging
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import JSONResponse

from ..models.enhanced_models import (
    Client, Folder, File as FileModel, BatchJob,
    ClientCreateRequest, FolderCreateRequest, BatchCreateRequest,
    ClientList, FolderList, FileList, BatchList
)
from ..services.enhanced_services import (
    client_service, folder_service, file_service, batch_service
)

logger = logging.getLogger(__name__)

# Create router
enhanced_router = APIRouter(prefix="/api", tags=["Enhanced DataFin"])


# Client Management Routes
@enhanced_router.post("/clients", response_model=Client)
async def create_client(client_data: ClientCreateRequest):
    """Create a new client."""
    try:
        client = await client_service.create_client(client_data)
        return client
    except Exception as e:
        logger.error(f"❌ Failed to create client: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/clients", response_model=List[Client])
async def get_clients(skip: int = 0, limit: int = 100):
    """Get list of all clients."""
    try:
        clients = await client_service.get_clients(skip=skip, limit=limit)
        return clients
    except Exception as e:
        logger.error(f"❌ Failed to get clients: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/clients/{client_id}", response_model=Client)
async def get_client(client_id: str):
    """Get client by ID."""
    try:
        client = await client_service.get_client(client_id)
        if not client:
            raise HTTPException(status_code=404, detail="Client not found")
        return client
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get client: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.put("/clients/{client_id}", response_model=Client)
async def update_client(client_id: str, client_data: ClientCreateRequest):
    """Update client information."""
    try:
        client = await client_service.update_client(
            client_id,
            name=client_data.name,
            gstin=client_data.gstin,
            pan=client_data.pan,
            address=client_data.address,
            contact_info=client_data.contact_info
        )
        if not client:
            raise HTTPException(status_code=404, detail="Client not found")
        return client
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to update client: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.delete("/clients/{client_id}")
async def delete_client(client_id: str):
    """Delete client."""
    try:
        success = await client_service.delete_client(client_id)
        if not success:
            raise HTTPException(status_code=404, detail="Client not found")
        return {"message": "Client deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to delete client: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.post("/clients/extract-from-doc")
async def extract_client_from_document(document_path: str):
    """Extract client information from a document using AI."""
    try:
        client = await client_service.extract_client_from_document(document_path)
        if not client:
            raise HTTPException(status_code=400, detail="Failed to extract client information")
        return client
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to extract client from document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Folder Management Routes
@enhanced_router.post("/folders", response_model=Folder)
async def create_folder(folder_data: FolderCreateRequest):
    """Create a new folder for a client."""
    try:
        folder = await folder_service.create_folder(folder_data)
        return folder
    except Exception as e:
        logger.error(f"❌ Failed to create folder: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/folders", response_model=List[Folder])
async def get_folders(client_id: Optional[str] = None, skip: int = 0, limit: int = 100):
    """Get list of folders, optionally filtered by client."""
    try:
        folders = await folder_service.get_folders(client_id=client_id, skip=skip, limit=limit)
        return folders
    except Exception as e:
        logger.error(f"❌ Failed to get folders: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/folders/{folder_id}", response_model=Folder)
async def get_folder(folder_id: str):
    """Get folder by ID."""
    try:
        folder = await folder_service.get_folder(folder_id)
        if not folder:
            raise HTTPException(status_code=404, detail="Folder not found")
        return folder
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get folder: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.put("/folders/{folder_id}", response_model=Folder)
async def update_folder(folder_id: str, folder_data: FolderCreateRequest):
    """Update folder information."""
    try:
        folder = await folder_service.update_folder(
            folder_id,
            name=folder_data.name,
            description=folder_data.description
        )
        if not folder:
            raise HTTPException(status_code=404, detail="Folder not found")
        return folder
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to update folder: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.delete("/folders/{folder_id}")
async def delete_folder(folder_id: str):
    """Delete folder and all associated files."""
    try:
        success = await folder_service.delete_folder(folder_id)
        if not success:
            raise HTTPException(status_code=404, detail="Folder not found")
        return {"message": "Folder deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to delete folder: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/folders/{folder_id}/stats")
async def get_folder_stats(folder_id: str):
    """Get folder statistics."""
    try:
        stats = await folder_service.get_folder_stats(folder_id)
        return stats
    except Exception as e:
        logger.error(f"❌ Failed to get folder stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# File Management Routes
@enhanced_router.get("/files")
async def get_all_files(skip: int = 0, limit: int = 100):
    """Get all files across all folders."""
    try:
        files = await file_service.get_all_files(skip=skip, limit=limit)
        return {"files": files}
    except Exception as e:
        logger.error(f"❌ Failed to get all files: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.post("/files/upload")
async def upload_file(
    file: UploadFile = File(...),
    folder_id: str = Form(...),
    client_id: str = Form(...),
    password: Optional[str] = Form(None)
):
    """Upload a file to a specific folder."""
    try:
        # Read file content
        file_content = await file.read()
        
        # Upload file
        uploaded_file = await file_service.upload_file(
            file_content, file.filename, folder_id, client_id, password
        )
        
        return uploaded_file
    except Exception as e:
        logger.error(f"❌ Failed to upload file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/files/{file_id}", response_model=FileModel)
async def get_file(file_id: str):
    """Get file by ID."""
    try:
        file = file_service.get_file(file_id)
        if not file:
            raise HTTPException(status_code=404, detail="File not found")
        return file
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/folders/{folder_id}/files", response_model=List[FileModel])
async def get_files_in_folder(folder_id: str, skip: int = 0, limit: int = 100):
    """Get list of files in a folder."""
    try:
        files = await file_service.get_files(folder_id, skip=skip, limit=limit)
        return files
    except Exception as e:
        logger.error(f"❌ Failed to get files: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.put("/files/{file_id}/password")
async def update_file_password(file_id: str, password_data: dict):
    """Update file password."""
    try:
        password = password_data.get("password", "")
        success = file_service.update_file_password(file_id, password)
        if not success:
            raise HTTPException(status_code=404, detail="File not found")
        return {"message": "File password updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to update file password: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.delete("/files/{file_id}")
async def delete_file(file_id: str):
    """Delete file."""
    try:
        success = file_service.delete_file(file_id)
        if not success:
            raise HTTPException(status_code=404, detail="File not found")
        return {"message": "File deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to delete file: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@enhanced_router.get("/files/{file_id}/extracted-data")
async def get_file_extracted_data(file_id: str):
    """Get extracted data for a specific file."""
    try:
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"🔍 get_file_extracted_data called for file_id: {file_id}")
        
        from services.processing_artifact_service import processing_artifact_service
        artifacts = processing_artifact_service.get_file_artifacts(file_id)
        
        logger.info(f"📦 Found {len(artifacts)} artifacts for file {file_id}")
        
        # Find extracted data artifact
        extracted_data_artifact = next((a for a in artifacts if a.artifact_type == 'extracted_data'), None)
        if not extracted_data_artifact:
            logger.warning(f"⚠️ No extracted_data artifact found for file {file_id}")
            raise HTTPException(status_code=404, detail="Extracted data not found")
        
        logger.info(f"✅ Found extracted_data artifact: {extracted_data_artifact.id}")
        
        # Read artifact content
        content = processing_artifact_service.read_artifact_content(extracted_data_artifact)
        return content
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error getting extracted data for file {file_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")





@enhanced_router.get("/files/{file_id}/content")
async def get_file_content(file_id: str):
    """Get the original file content for viewing."""
    try:
        from services.database_service import db_service
        import logging
        
        logger = logging.getLogger(__name__)
        logger.info(f"🔍 get_file_content called for file_id: {file_id}")
        
        # Get file info from database
        file_info = db_service.get_file(file_id)
        if not file_info:
            logger.error(f"❌ File not found in database: {file_id}")
            raise HTTPException(status_code=404, detail="File not found")
        
        logger.info(f"✅ File found in database: {file_info.filename}")
        logger.info(f"📁 Original file_path: {file_info.file_path}")
        
        # Get file path - file_info is a File model object
        file_path = file_info.file_path
        if not file_path:
            logger.error(f"❌ File path is empty for file: {file_id}")
            raise HTTPException(status_code=404, detail="File content not found")
        
        # Check if file exists
        import os
        if not os.path.exists(file_path):
            logger.error(f"❌ File not found on disk: {file_path}")
            raise HTTPException(status_code=404, detail=f"File not found on disk: {file_path}")
        
        logger.info(f"✅ File exists on disk, serving content")
        
        # Return file content based on type
        from fastapi.responses import FileResponse
        
        # For PDFs, set proper headers for iframe display
        if file_info.file_type == 'application/pdf':
            from fastapi.responses import Response
            with open(file_path, 'rb') as f:
                content = f.read()
            return Response(
                content=content,
                media_type='application/pdf',
                headers={
                    'Content-Disposition': 'inline',
                    'X-Frame-Options': 'SAMEORIGIN',
                    'Access-Control-Allow-Origin': '*'
                }
            )
        else:
            return FileResponse(
                path=file_path,
                media_type=file_info.file_type or 'application/octet-stream',
                filename=file_info.filename
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error getting file content for file {file_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Health and Status Routes
@enhanced_router.get("/health/enhanced")
async def enhanced_health_check():
    """Enhanced health check for the enhanced DataFin system."""
    try:
        # Check database connectivity
        clients_count = len(await client_service.get_clients(limit=1))
        folders_count = len(await folder_service.get_folders(limit=1))
        batches_count = len(await batch_service.get_batch_jobs(limit=1))
        
        return {
            "status": "healthy",
            "enhanced_features": {
                "clients": "available",
                "folders": "available",
                "batch_processing": "available",
                "file_management": "available"
            },
            "counts": {
                "clients": clients_count,
                "folders": folders_count,
                "batches": batches_count
            }
        }
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )
