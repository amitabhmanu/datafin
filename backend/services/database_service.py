"""
Database service for Enhanced DataFin system using SQLite.
"""

import sqlite3
import json
import logging
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from uuid import uuid4

from ..models.enhanced_models import (
    Client, Folder, File, BatchJob, AgentWorkflow,
    ClientList, FolderList, FileList, BatchList
)

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for managing SQLite database operations."""
    
    def __init__(self, db_path: str = "data/datafin.db"):
        """Initialize database service."""
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize database tables."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("PRAGMA foreign_keys = ON")
                
                # Create clients table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS clients (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        gstin TEXT,
                        pan TEXT,
                        address TEXT,
                        contact_info TEXT,
                        created_at TIMESTAMP NOT NULL,
                        updated_at TIMESTAMP NOT NULL,
                        source_document_id TEXT,
                        extracted_metadata TEXT
                    )
                """)
                
                # Create folders table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS folders (
                        id TEXT PRIMARY KEY,
                        name TEXT NOT NULL,
                        client_id TEXT NOT NULL,
                        description TEXT,
                        created_at TIMESTAMP NOT NULL,
                        updated_at TIMESTAMP NOT NULL,
                        status TEXT NOT NULL DEFAULT 'active',
                        total_files INTEGER DEFAULT 0,
                        processed_files INTEGER DEFAULT 0,
                        FOREIGN KEY (client_id) REFERENCES clients(id)
                    )
                """)
                
                # Create files table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS files (
                        id TEXT PRIMARY KEY,
                        filename TEXT NOT NULL,
                        folder_id TEXT NOT NULL,
                        client_id TEXT NOT NULL,
                        file_path TEXT NOT NULL,
                        file_size INTEGER NOT NULL,
                        file_type TEXT NOT NULL,
                        is_password_protected BOOLEAN DEFAULT FALSE,
                        password TEXT,
                        upload_timestamp TIMESTAMP NOT NULL,
                        processing_status TEXT NOT NULL DEFAULT 'pending',
                        extracted_data TEXT,
                        chunks TEXT,
                        metadata TEXT,
                        FOREIGN KEY (folder_id) REFERENCES folders(id),
                        FOREIGN KEY (client_id) REFERENCES clients(id)
                    )
                """)
                
                # Create batch_jobs table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS batch_jobs (
                        id TEXT PRIMARY KEY,
                        folder_id TEXT NOT NULL,
                        client_id TEXT NOT NULL,
                        status TEXT NOT NULL DEFAULT 'pending',
                        total_files INTEGER NOT NULL,
                        processed_files INTEGER DEFAULT 0,
                        failed_files INTEGER DEFAULT 0,
                        created_at TIMESTAMP NOT NULL,
                        started_at TIMESTAMP,
                        completed_at TIMESTAMP,
                        agent_workflow TEXT,
                        logs TEXT,
                        errors TEXT,
                        FOREIGN KEY (folder_id) REFERENCES folders(id),
                        FOREIGN KEY (client_id) REFERENCES clients(id)
                    )
                """)
                
                # Create agent_workflows table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS agent_workflows (
                        id TEXT PRIMARY KEY,
                        batch_id TEXT NOT NULL,
                        workflow_id TEXT NOT NULL,
                        nodes TEXT NOT NULL,
                        edges TEXT NOT NULL,
                        current_node TEXT,
                        node_statuses TEXT,
                        execution_log TEXT,
                        FOREIGN KEY (batch_id) REFERENCES batch_jobs(id)
                    )
                """)
                
                # Create processing_logs table
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS processing_logs (
                        id TEXT PRIMARY KEY,
                        job_id TEXT NOT NULL,
                        file_id TEXT NOT NULL,
                        log_level TEXT NOT NULL,
                        message TEXT NOT NULL,
                        step TEXT,
                        chunk_index INTEGER,
                        metadata TEXT,
                        timestamp DATETIME NOT NULL,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (job_id) REFERENCES batch_jobs(id),
                        FOREIGN KEY (file_id) REFERENCES files(id)
                    )
                """)
                
                # Create indexes for better performance
                conn.execute("CREATE INDEX IF NOT EXISTS idx_clients_name ON clients(name)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_folders_client_id ON folders(client_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_files_folder_id ON files(folder_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_files_client_id ON files(client_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_batch_jobs_folder_id ON batch_jobs(folder_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_batch_jobs_status ON batch_jobs(status)")
                
                # Create indexes for processing_logs table
                conn.execute("CREATE INDEX IF NOT EXISTS idx_processing_logs_file_id ON processing_logs(file_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_processing_logs_job_id ON processing_logs(job_id)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_processing_logs_timestamp ON processing_logs(timestamp)")
                
                conn.commit()
                logger.info("✅ Database initialized successfully")
                
        except Exception as e:
            logger.error(f"❌ Failed to initialize database: {e}")
            raise
    
    def _get_connection(self):
        """Get database connection."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _json_serialize(self, obj):
        """Serialize object to JSON string."""
        if isinstance(obj, (dict, list)):
            return json.dumps(obj)
        return obj
    
    def _json_deserialize(self, json_str):
        """Deserialize JSON string to object."""
        if json_str:
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                return {}
        return {}
    
    # Client operations
    def create_client(self, client: Client) -> Client:
        """Create a new client."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO clients (id, name, gstin, pan, address, contact_info, 
                                      created_at, updated_at, source_document_id, extracted_metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    client.id, client.name, client.gstin, client.pan, client.address,
                    self._json_serialize(client.contact_info), client.created_at, client.updated_at,
                    client.source_document_id, self._json_serialize(client.extracted_metadata)
                ))
                conn.commit()
                logger.info(f"✅ Client created: {client.name}")
                return client
        except Exception as e:
            logger.error(f"❌ Failed to create client: {e}")
            raise
    
    def get_client(self, client_id: str) -> Optional[Client]:
        """Get client by ID."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
                row = cursor.fetchone()
                if row:
                    return Client(
                        id=row['id'],
                        name=row['name'],
                        gstin=row['gstin'],
                        pan=row['pan'],
                        address=row['address'],
                        contact_info=self._json_deserialize(row['contact_info']),
                        created_at=datetime.fromisoformat(row['created_at']),
                        updated_at=datetime.fromisoformat(row['updated_at']),
                        source_document_id=row['source_document_id'],
                        extracted_metadata=self._json_deserialize(row['extracted_metadata'])
                    )
                return None
        except Exception as e:
            logger.error(f"❌ Failed to get client: {e}")
            raise
    
    def get_clients(self, skip: int = 0, limit: int = 100) -> ClientList:
        """Get list of clients."""
        try:
            with self._get_connection() as conn:
                # Get total count
                cursor = conn.execute("SELECT COUNT(*) FROM clients")
                total = cursor.fetchone()[0]
                
                # Get clients
                cursor = conn.execute("""
                    SELECT * FROM clients 
                    ORDER BY created_at DESC 
                    LIMIT ? OFFSET ?
                """, (limit, skip))
                
                clients = []
                for row in cursor.fetchall():
                    clients.append(Client(
                        id=row['id'],
                        name=row['name'],
                        gstin=row['gstin'],
                        pan=row['pan'],
                        address=row['address'],
                        contact_info=self._json_deserialize(row['contact_info']),
                        created_at=datetime.fromisoformat(row['created_at']),
                        updated_at=datetime.fromisoformat(row['updated_at']),
                        source_document_id=row['source_document_id'],
                        extracted_metadata=self._json_deserialize(row['extracted_metadata'])
                    ))
                
                return ClientList(clients=clients, total=total)
        except Exception as e:
            logger.error(f"❌ Failed to get clients: {e}")
            raise
    
    def update_client(self, client_id: str, **kwargs) -> Optional[Client]:
        """Update client."""
        try:
            with self._get_connection() as conn:
                # Build update query dynamically
                update_fields = []
                values = []
                
                for key, value in kwargs.items():
                    if key in ['contact_info', 'extracted_metadata']:
                        update_fields.append(f"{key} = ?")
                        values.append(self._json_serialize(value))
                    elif key in ['name', 'gstin', 'pan', 'address', 'source_document_id']:
                        update_fields.append(f"{key} = ?")
                        values.append(value)
                
                if not update_fields:
                    return None
                
                update_fields.append("updated_at = ?")
                values.append(datetime.utcnow())
                values.append(client_id)
                
                query = f"UPDATE clients SET {', '.join(update_fields)} WHERE id = ?"
                conn.execute(query, values)
                conn.commit()
                
                logger.info(f"✅ Client updated: {client_id}")
                return self.get_client(client_id)
        except Exception as e:
            logger.error(f"❌ Failed to update client: {e}")
            raise
    
    def delete_client(self, client_id: str) -> bool:
        """Delete client and all related data (cascade deletion)."""
        try:
            with self._get_connection() as conn:
                # Delete related batch jobs first
                conn.execute("DELETE FROM batch_jobs WHERE client_id = ?", (client_id,))
                
                # Delete related files
                conn.execute("DELETE FROM files WHERE client_id = ?", (client_id,))
                
                # Delete related folders
                conn.execute("DELETE FROM folders WHERE client_id = ?", (client_id,))
                
                # Finally delete the client
                conn.execute("DELETE FROM clients WHERE id = ?", (client_id,))
                
                conn.commit()
                logger.info(f"✅ Client and all related data deleted: {client_id}")
                return True
        except Exception as e:
            logger.error(f"❌ Failed to delete client: {e}")
            raise
    
    # Folder operations
    def create_folder(self, folder: Folder) -> Folder:
        """Create a new folder."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO folders (id, name, client_id, description, created_at, updated_at, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    folder.id, folder.name, folder.client_id, folder.description,
                    folder.created_at, folder.updated_at, folder.status
                ))
                conn.commit()
                logger.info(f"✅ Folder created: {folder.name}")
                return folder
        except Exception as e:
            logger.error(f"❌ Failed to create folder: {e}")
            raise
    
    def get_folder(self, folder_id: str) -> Optional[Folder]:
        """Get folder by ID."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT * FROM folders WHERE id = ?", (folder_id,))
                row = cursor.fetchone()
                if row:
                    return Folder(
                        id=row['id'],
                        name=row['name'],
                        client_id=row['client_id'],
                        description=row['description'],
                        created_at=datetime.fromisoformat(row['created_at']),
                        updated_at=datetime.fromisoformat(row['updated_at']),
                        status=row['status'],
                        total_files=row['total_files'],
                        processed_files=row['processed_files']
                    )
                return None
        except Exception as e:
            logger.error(f"❌ Failed to get folder: {e}")
            raise
    
    def get_folders(self, client_id: Optional[str] = None, skip: int = 0, limit: int = 100) -> FolderList:
        """Get list of folders."""
        try:
            with self._get_connection() as conn:
                # Build query
                where_clause = "WHERE 1=1"
                params = []
                
                if client_id:
                    where_clause += " AND client_id = ?"
                    params.append(client_id)
                
                # Get total count
                cursor = conn.execute(f"SELECT COUNT(*) FROM folders {where_clause}", params)
                total = cursor.fetchone()[0]
                
                # Get folders
                cursor = conn.execute(f"""
                    SELECT * FROM folders 
                    {where_clause}
                    ORDER BY created_at DESC 
                    LIMIT ? OFFSET ?
                """, params + [limit, skip])
                
                folders = []
                for row in cursor.fetchall():
                    folders.append(Folder(
                        id=row['id'],
                        name=row['name'],
                        client_id=row['client_id'],
                        description=row['description'],
                        created_at=datetime.fromisoformat(row['created_at']),
                        updated_at=datetime.fromisoformat(row['updated_at']),
                        status=row['status'],
                        total_files=row['total_files'],
                        processed_files=row['processed_files']
                    ))
                
                return FolderList(folders=folders, total=total)
        except Exception as e:
            logger.error(f"❌ Failed to get folders: {e}")
            raise
    
    def update_folder_stats(self, folder_id: str, total_files: int, processed_files: int):
        """Update folder file statistics."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    UPDATE folders 
                    SET total_files = ?, processed_files = ?, updated_at = ?
                    WHERE id = ?
                """, (total_files, processed_files, datetime.utcnow(), folder_id))
                conn.commit()
        except Exception as e:
            logger.error(f"❌ Failed to update folder stats: {e}")
            raise
    
    def update_folder(self, folder_id: str, update_data: Dict[str, Any]) -> Optional[Folder]:
        """Update folder information."""
        try:
            with self._get_connection() as conn:
                # Build dynamic update query
                set_clauses = []
                values = []
                
                for key, value in update_data.items():
                    if key in ['name', 'description']:  # Only allow updating these fields
                        set_clauses.append(f"{key} = ?")
                        values.append(value)
                
                if not set_clauses:
                    logger.warning(f"⚠️ No valid fields to update for folder: {folder_id}")
                    return None
                
                # Add updated_at timestamp
                set_clauses.append("updated_at = ?")
                values.append(datetime.utcnow())
                
                # Add folder_id for WHERE clause
                values.append(folder_id)
                
                query = f"""
                    UPDATE folders 
                    SET {', '.join(set_clauses)}
                    WHERE id = ?
                """
                
                conn.execute(query, values)
                conn.commit()
                
                # Return updated folder
                return self.get_folder(folder_id)
                
        except Exception as e:
            logger.error(f"❌ Failed to update folder: {e}")
            raise
    
    def delete_folder(self, folder_id: str) -> bool:
        """Delete folder and all associated files."""
        try:
            with self._get_connection() as conn:
                # First, delete all files in the folder
                conn.execute("DELETE FROM files WHERE folder_id = ?", (folder_id,))
                
                # Then delete the folder
                conn.execute("DELETE FROM folders WHERE id = ?", (folder_id,))
                
                conn.commit()
                logger.info(f"✅ Folder and associated files deleted: {folder_id}")
                return True
                
        except Exception as e:
            logger.error(f"❌ Failed to delete folder: {e}")
            raise
    
    # File operations
    def create_file(self, file: File) -> File:
        """Create a new file record."""
        try:
            # Check for duplicate files before insertion
            if self._file_exists(file.filename, file.folder_id, file.file_size):
                raise ValueError(f"File '{file.filename}' already exists in this folder with the same size. Duplicate uploads are not allowed.")
            
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO files (id, filename, folder_id, client_id, file_path, file_size, 
                                    file_type, is_password_protected, password, upload_timestamp,
                                    processing_status, extracted_data, chunks, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    file.id, file.filename, file.folder_id, file.client_id, file.file_path,
                    file.file_size, file.file_type, file.is_password_protected, file.password,
                    file.upload_timestamp, file.processing_status,
                    self._json_serialize(file.extracted_data),
                    self._json_serialize(file.chunks),
                    self._json_serialize(file.metadata)
                ))
                conn.commit()
                
                # Update folder stats
                self.update_folder_stats(file.folder_id, 
                                      self._get_folder_file_count(file.folder_id),
                                      self._get_folder_processed_count(file.folder_id))
                
                logger.info(f"✅ File created: {file.filename}")
                return file
        except Exception as e:
            logger.error(f"❌ Failed to create file: {e}")
            raise
    
    def get_file(self, file_id: str) -> Optional[File]:
        """Get file by ID."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT * FROM files WHERE id = ?", (file_id,))
                row = cursor.fetchone()
                if row:
                    return File(
                        id=row['id'],
                        filename=row['filename'],
                        folder_id=row['folder_id'],
                        client_id=row['client_id'],
                        file_path=row['file_path'],
                        file_size=row['file_size'],
                        file_type=row['file_type'],
                        is_password_protected=bool(row['is_password_protected']),
                        password=row['password'],
                        upload_timestamp=datetime.fromisoformat(row['upload_timestamp']),
                        processing_status=row['processing_status'],
                        extracted_data=self._json_deserialize(row['extracted_data']),
                        chunks=self._json_deserialize(row['chunks']),
                        metadata=self._json_deserialize(row['metadata'])
                    )
                return None
        except Exception as e:
            logger.error(f"❌ Failed to get file: {e}")
            raise
    
    def get_files(self, folder_id: str, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """Get files in a folder."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT f.*, 
                           c.name as client_name,
                           fo.name as folder_name
                    FROM files f
                    JOIN clients c ON f.client_id = c.id
                    JOIN folders fo ON f.folder_id = fo.id
                    WHERE f.folder_id = ?
                    ORDER BY f.upload_timestamp DESC
                    LIMIT ? OFFSET ?
                """, (folder_id, limit, skip))
                
                files = []
                for row in cursor.fetchall():
                    file_dict = dict(row)
                    # Parse JSON fields
                    if file_dict.get('extracted_data'):
                        file_dict['extracted_data'] = json.loads(file_dict['extracted_data'])
                    if file_dict.get('chunks'):
                        file_dict['chunks'] = json.loads(file_dict['chunks'])
                    if file_dict.get('metadata'):
                        file_dict['metadata'] = json.loads(file_dict['metadata'])
                    if file_dict.get('processing_logs'):
                        file_dict['processing_logs'] = json.loads(file_dict['processing_logs'])
                    
                    files.append(file_dict)
                
                return files
        except Exception as e:
            logger.error(f"❌ Failed to get files: {e}")
            raise

    def get_all_files(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """Get all files across all folders."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT f.*, 
                           c.name as client_name,
                           fo.name as folder_name
                    FROM files f
                    JOIN clients c ON f.client_id = c.id
                    JOIN folders fo ON f.folder_id = fo.id
                    ORDER BY f.upload_timestamp DESC
                    LIMIT ? OFFSET ?
                """, (limit, skip))
                
                files = []
                for row in cursor.fetchall():
                    file_dict = dict(row)
                    # Parse JSON fields
                    if file_dict.get('extracted_data'):
                        file_dict['extracted_data'] = json.loads(file_dict['extracted_data'])
                    if file_dict.get('chunks'):
                        file_dict['chunks'] = json.loads(file_dict['chunks'])
                    if file_dict.get('metadata'):
                        file_dict['metadata'] = json.loads(file_dict['metadata'])
                    if file_dict.get('processing_logs'):
                        file_dict['processing_logs'] = json.loads(file_dict['processing_logs'])
                    
                    files.append(file_dict)
                
                return files
        except Exception as e:
            logger.error(f"❌ Failed to get all files: {e}")
            raise
    
    def update_file_status(self, file_id: str, status: str, extracted_data: Optional[Dict] = None):
        """Update file processing status."""
        try:
            with self._get_connection() as conn:
                if extracted_data:
                    conn.execute("""
                        UPDATE files 
                        SET processing_status = ?, extracted_data = ?, updated_at = ?
                        WHERE id = ?
                    """, (status, self._json_serialize(extracted_data), datetime.utcnow(), file_id))
                else:
                    conn.execute("""
                        UPDATE files 
                        SET processing_status = ?
                        WHERE id = ?
                    """, (status, file_id))
                conn.commit()
                
                # Update folder stats
                file = self.get_file(file_id)
                if file:
                    self.update_folder_stats(file.folder_id,
                                          self._get_folder_file_count(file.folder_id),
                                          self._get_folder_processed_count(file.folder_id))
        except Exception as e:
            logger.error(f"❌ Failed to update file status: {e}")
            raise
    
    def update_file_path(self, file_id: str, new_file_path: str) -> bool:
        """Update file path in database."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    UPDATE files 
                    SET file_path = ?
                    WHERE id = ?
                """, (new_file_path, file_id))
                conn.commit()
                
                logger.info(f"✅ File path updated successfully: {file_id} -> {new_file_path}")
                return True
        except Exception as e:
            logger.error(f"❌ Failed to update file path: {e}")
            raise
    
    def delete_file(self, file_id: str) -> bool:
        """Delete file from database."""
        try:
            with self._get_connection() as conn:
                # Get file info before deletion for folder stats update
                file = self.get_file(file_id)
                if not file:
                    logger.warning(f"File not found for deletion: {file_id}")
                    return False
                
                logger.info(f"Deleting file: {file.filename} (ID: {file_id})")
                
                # Delete file record
                result = conn.execute("DELETE FROM files WHERE id = ?", (file_id,))
                deleted_rows = result.rowcount
                logger.info(f"DELETE query affected {deleted_rows} rows")
                
                conn.commit()
                
                # Verify deletion
                remaining = conn.execute("SELECT COUNT(*) FROM files WHERE id = ?", (file_id,)).fetchone()[0]
                logger.info(f"Files remaining with ID {file_id}: {remaining}")
                
                # Update folder stats
                self.update_folder_stats(file.folder_id,
                                      self._get_folder_file_count(file.folder_id),
                                      self._get_folder_processed_count(file.folder_id))
                
                logger.info(f"✅ File deleted from database: {file.filename}")
                return True
        except Exception as e:
            logger.error(f"❌ Failed to delete file: {e}")
            raise
    
    def _get_folder_file_count(self, folder_id: str) -> int:
        """Get total file count for a folder."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM files WHERE folder_id = ?", (folder_id,))
                return cursor.fetchone()[0]
        except Exception:
            return 0
    
    def _get_folder_processed_count(self, folder_id: str) -> int:
        """Get processed file count for a folder."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT COUNT(*) FROM files 
                    WHERE folder_id = ? AND processing_status = 'completed'
                """, (folder_id,))
                return cursor.fetchone()[0]
        except Exception:
            return 0
    
    # Batch job operations
    def create_batch_job(self, batch: BatchJob) -> BatchJob:
        """Create a new batch job."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO batch_jobs (id, folder_id, client_id, status, total_files,
                                          processed_files, failed_files, created_at, agent_workflow, logs, errors)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    batch.id, batch.folder_id, batch.client_id, batch.status, batch.total_files,
                    batch.processed_files, batch.failed_files, batch.created_at,
                    self._json_serialize(batch.agent_workflow),
                    self._json_serialize(batch.logs),
                    self._json_serialize(batch.errors)
                ))
                conn.commit()
                logger.info(f"✅ Batch job created: {batch.id}")
                return batch
        except Exception as e:
            logger.error(f"❌ Failed to create batch job: {e}")
            raise
    
    def get_batch_job(self, batch_id: str) -> Optional[BatchJob]:
        """Get batch job by ID."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT * FROM batch_jobs WHERE id = ?", (batch_id,))
                row = cursor.fetchone()
                if row:
                    return BatchJob(
                        id=row['id'],
                        folder_id=row['folder_id'],
                        client_id=row['client_id'],
                        status=row['status'],
                        total_files=row['total_files'],
                        processed_files=row['processed_files'],
                        failed_files=row['failed_files'],
                        created_at=datetime.fromisoformat(row['created_at']),
                        started_at=datetime.fromisoformat(row['started_at']) if row['started_at'] else None,
                        completed_at=datetime.fromisoformat(row['completed_at']) if row['completed_at'] else None,
                        agent_workflow=self._json_deserialize(row['agent_workflow']),
                        logs=self._json_deserialize(row['logs']),
                        errors=self._json_deserialize(row['errors'])
                    )
                return None
        except Exception as e:
            logger.error(f"❌ Failed to get batch job: {e}")
            raise
    
    def get_batch_jobs(self, skip: int = 0, limit: int = 100) -> BatchList:
        """Get list of batch jobs."""
        try:
            with self._get_connection() as conn:
                # Get total count
                cursor = conn.execute("SELECT COUNT(*) FROM batch_jobs")
                total = cursor.fetchone()[0]
                
                # Get batch jobs
                cursor = conn.execute("""
                    SELECT * FROM batch_jobs 
                    ORDER BY created_at DESC 
                    LIMIT ? OFFSET ?
                """, (limit, skip))
                
                batches = []
                for row in cursor.fetchall():
                    batches.append(BatchJob(
                        id=row['id'],
                        folder_id=row['folder_id'],
                        client_id=row['client_id'],
                        status=row['status'],
                        total_files=row['total_files'],
                        processed_files=row['processed_files'],
                        failed_files=row['failed_files'],
                        created_at=datetime.fromisoformat(row['created_at']),
                        started_at=datetime.fromisoformat(row['started_at']) if row['started_at'] else None,
                        completed_at=datetime.fromisoformat(row['completed_at']) if row['completed_at'] else None,
                        agent_workflow=self._json_deserialize(row['agent_workflow']),
                        logs=self._json_deserialize(row['logs']),
                        errors=self._json_deserialize(row['errors'])
                    ))
                
                return BatchList(batches=batches, total=total)
        except Exception as e:
            logger.error(f"❌ Failed to get batch jobs: {e}")
            raise
    
    def update_batch_job(self, batch_id: str, updates: Dict[str, Any]) -> Optional[BatchJob]:
        """Update batch job with new values."""
        try:
            with self._get_connection() as conn:
                # Build dynamic update query
                set_clauses = []
                values = []
                
                # Define allowed update fields
                allowed_fields = [
                    'status', 'processed_files', 'failed_files', 'started_at', 
                    'completed_at', 'agent_workflow', 'logs', 'errors'
                ]
                
                for key, value in updates.items():
                    if key in allowed_fields:
                        if key in ['started_at', 'completed_at'] and value:
                            # Handle datetime fields
                            if isinstance(value, datetime):
                                value = value.isoformat()
                            elif isinstance(value, str):
                                # Validate datetime string
                                datetime.fromisoformat(value)
                        
                        set_clauses.append(f"{key} = ?")
                        values.append(value)
                
                if not set_clauses:
                    logger.warning(f"⚠️ No valid fields to update for batch job: {batch_id}")
                    return None
                
                # Add batch_id for WHERE clause
                values.append(batch_id)
                
                query = f"""
                    UPDATE batch_jobs 
                    SET {', '.join(set_clauses)}
                    WHERE id = ?
                """
                
                conn.execute(query, values)
                conn.commit()
                
                # Return updated batch job
                return self.get_batch_job(batch_id)
                
        except Exception as e:
            logger.error(f"❌ Failed to update batch job: {e}")
            raise
    
    def update_batch_status(self, batch_id: str, status: str, processed_files: int = None, failed_files: int = None):
        """Update batch job status."""
        try:
            with self._get_connection() as conn:
                if processed_files is not None and failed_files is not None:
                    conn.execute("""
                        UPDATE batch_jobs 
                        SET status = ?, processed_files = ?, failed_files = ?, updated_at = ?
                        WHERE id = ?
                    """, (status, processed_files, failed_files, datetime.utcnow(), batch_id))
                else:
                    conn.execute("""
                        UPDATE batch_jobs 
                        SET status = ?, updated_at = ?
                        WHERE id = ?
                    """, (status, datetime.utcnow(), batch_id))
                conn.commit()
                logger.info(f"✅ Batch job status updated: {batch_id}")
                return True
        except Exception as e:
            logger.error(f"❌ Failed to update batch status: {e}")
            return False

    # Processing Logs Methods
    def store_processing_log(self, job_id: str, file_id: str, log_level: str, message: str, 
                           step: str = None, chunk_index: int = None, metadata: dict = None) -> str:
        """Store a processing log entry."""
        try:
            logger.info(f"🔍 Storing processing log:")
            logger.info(f"   - job_id: {job_id}")
            logger.info(f"   - file_id: {file_id}")
            logger.info(f"   - log_level: {log_level}")
            logger.info(f"   - message: {message}")
            logger.info(f"   - step: {step}")
            logger.info(f"   - chunk_index: {chunk_index}")
            
            with self._get_connection() as conn:
                log_id = str(uuid4())
                
                metadata_json = json.dumps(metadata) if metadata else None
                
                conn.execute("""
                    INSERT INTO processing_logs (id, job_id, file_id, log_level, message, step, chunk_index, metadata, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (log_id, job_id, file_id, log_level, message, step, chunk_index, metadata_json, datetime.utcnow()))
                
                conn.commit()
                logger.info(f"✅ Processing log stored: {log_id}")
                return log_id
        except Exception as e:
            logger.error(f"❌ Failed to store processing log: {e}")
            raise
    
    def get_file_processing_logs(self, file_id: str, limit: int = 1000) -> List[Dict[str, Any]]:
        """Get processing logs for a specific file."""
        try:
            logger.info(f"🔍 Retrieving processing logs for file_id: {file_id}")
            logger.info(f"🔍 Limit: {limit}")
            
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT id, job_id, log_level, message, step, chunk_index, metadata, timestamp
                    FROM processing_logs 
                    WHERE file_id = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                """, (file_id, limit))
                
                logs = []
                for row in cursor.fetchall():
                    log = {
                        "id": row[0],
                        "job_id": row[1],
                        "level": row[2],
                        "message": row[3],
                        "step": row[4],
                        "chunk_index": row[5],
                        "metadata": json.loads(row[6]) if row[6] else None,
                        "timestamp": row[7]
                    }
                    logs.append(log)
                
                logger.info(f"✅ Retrieved {len(logs)} logs for file_id: {file_id}")
                for i, log in enumerate(logs):
                    logger.info(f"   - Log {i+1}: {log['level']} - {log['message']} (step: {log['step']})")
                
                return logs
        except Exception as e:
            logger.error(f"❌ Failed to get file processing logs: {e}")
            raise
    
    def get_job_processing_logs(self, job_id: str) -> List[Dict[str, Any]]:
        """Get processing logs for a specific job."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT id, file_id, log_level, message, step, chunk_index, metadata, timestamp
                    FROM processing_logs 
                    WHERE job_id = ? 
                    ORDER BY timestamp ASC
                """, (job_id,))
                
                logs = []
                for row in cursor.fetchall():
                    log = {
                        "id": row[0],
                        "file_id": row[1],
                        "level": row[2],
                        "message": row[3],
                        "step": row[4],
                        "chunk_index": row[5],
                        "metadata": json.loads(row[6]) if row[6] else None,
                        "timestamp": row[7]
                    }
                    logs.append(log)
                
                return logs
        except Exception as e:
            logger.error(f"❌ Failed to get job processing logs: {e}")
            raise
    
    def delete_old_logs(self, days_to_keep: int = 90) -> int:
        """Delete processing logs older than specified days."""
        try:
            with self._get_connection() as conn:
                cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
                
                cursor = conn.execute("""
                    DELETE FROM processing_logs 
                    WHERE timestamp < ?
                """, (cutoff_date,))
                
                deleted_count = cursor.rowcount
                conn.commit()
                logger.info(f"✅ Deleted {deleted_count} old processing logs.")
                return deleted_count
        except Exception as e:
            logger.error(f"❌ Failed to delete old logs: {e}")
            raise
    
    def find_duplicate_files(self) -> List[Dict[str, Any]]:
        """Find files with duplicate filenames and sizes."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT filename, file_size, COUNT(*) as count, 
                           GROUP_CONCAT(id) as file_ids,
                           GROUP_CONCAT(file_path) as file_paths
                    FROM files 
                    GROUP BY filename, file_size 
                    HAVING COUNT(*) > 1
                    ORDER BY filename, file_size
                """)
                
                duplicates = []
                for row in cursor.fetchall():
                    file_ids = row['file_ids'].split(',')
                    file_paths = row['file_paths'].split(',')
                    duplicates.append({
                        'filename': row['filename'],
                        'file_size': row['file_size'],
                        'count': row['count'],
                        'file_ids': file_ids,
                        'file_paths': file_paths
                    })
                
                return duplicates
        except Exception as e:
            logger.error(f"❌ Failed to find duplicate files: {e}")
            raise
    
    def remove_duplicate_files(self, keep_file_id: str, duplicate_file_ids: List[str]) -> bool:
        """Remove duplicate files, keeping only the specified file."""
        try:
            with self._get_connection() as conn:
                # Get file paths for deletion
                placeholders = ','.join(['?' for _ in duplicate_file_ids])
                cursor = conn.execute(f"""
                    SELECT id, file_path FROM files 
                    WHERE id IN ({placeholders})
                """, duplicate_file_ids)
                
                files_to_delete = cursor.fetchall()
                
                # Delete from database
                conn.execute(f"""
                    DELETE FROM files 
                    WHERE id IN ({placeholders})
                """, duplicate_file_ids)
                
                conn.commit()
                
                # Return file paths for physical deletion
                return [file['file_path'] for file in files_to_delete]
        except Exception as e:
            logger.error(f"❌ Failed to remove duplicate files: {e}")
            raise
    
    def _file_exists(self, filename: str, folder_id: str, file_size: int) -> bool:
        """Check if a file with the same name, folder, and size already exists."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT COUNT(*) FROM files 
                    WHERE filename = ? AND folder_id = ? AND file_size = ?
                """, (filename, folder_id, file_size))
                count = cursor.fetchone()[0]
                return count > 0
        except Exception as e:
            logger.error(f"❌ Failed to check if file exists: {e}")
            raise
    
    def update_file_password_protection(self, file_id: str, is_password_protected: bool) -> bool:
        """Update file password protection status."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    UPDATE files 
                    SET is_password_protected = ?
                    WHERE id = ?
                """, (is_password_protected, file_id))
                conn.commit()
                logger.info(f"✅ Updated password protection for file {file_id}: {is_password_protected}")
                return True
        except Exception as e:
            logger.error(f"❌ Failed to update password protection for file {file_id}: {e}")
            return False
    
    def update_file_password(self, file_id: str, password: str) -> bool:
        """Update file password."""
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    UPDATE files 
                    SET password = ?
                    WHERE id = ?
                """, (password, file_id))
                conn.commit()
                logger.info(f"✅ Updated password for file {file_id}")
                return True
        except Exception as e:
            logger.error(f"❌ Failed to update password for file {file_id}: {e}")
            return False


# Global database service instance
db_service = DatabaseService()
