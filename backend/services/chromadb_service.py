"""
ChromaDB service for Enhanced DataFin system.
"""

import logging
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.config import Settings

logger = logging.getLogger(__name__)


class ChromaDBService:
    """Service for managing ChromaDB vector storage."""
    
    def __init__(self, persist_directory: str = "backend/data/chromadb"):
        """Initialize ChromaDB service."""
        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Initialize collections
        self._init_collections()
    
    def _init_collections(self):
        """Initialize ChromaDB collections."""
        try:
            # Files collection for storing file metadata and content
            self.files_collection = self.client.get_or_create_collection(
                name="files",
                metadata={"description": "File metadata and content storage"}
            )
            
            # Chunks collection for storing document chunks
            self.chunks_collection = self.client.get_or_create_collection(
                name="chunks",
                metadata={"description": "Document chunks for processing"}
            )
            
            # Extracted data collection for storing structured data
            self.extracted_data_collection = self.client.get_or_create_collection(
                name="extracted_data",
                metadata={"description": "Extracted structured data from documents"}
            )
            
            logger.info("✅ ChromaDB collections initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize ChromaDB collections: {e}")
            raise
    
    def store_file(self, file_id: str, filename: str, content: str, metadata: Dict[str, Any]):
        """Store file content and metadata."""
        try:
            # Store file metadata
            self.files_collection.add(
                documents=[content],
                metadatas=[{
                    "file_id": file_id,
                    "filename": filename,
                    "file_type": metadata.get("file_type", "unknown"),
                    "upload_timestamp": metadata.get("upload_timestamp", ""),
                    "processing_status": metadata.get("processing_status", "pending"),
                    **metadata
                }],
                ids=[file_id]
            )
            
            logger.info(f"✅ File stored in ChromaDB: {filename}")
            
        except Exception as e:
            logger.error(f"❌ Failed to store file in ChromaDB: {e}")
            raise
    
    def store_chunks(self, file_id: str, chunks: List[Dict[str, Any]]):
        """Store document chunks."""
        try:
            chunk_ids = []
            chunk_contents = []
            chunk_metadatas = []
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{file_id}_chunk_{i}"
                chunk_ids.append(chunk_id)
                chunk_contents.append(chunk.get("content", ""))
                chunk_metadatas.append({
                    "file_id": file_id,
                    "chunk_number": i,
                    "chunk_type": chunk.get("type", "text"),
                    "chunk_size": len(chunk.get("content", "")),
                    "metadata": json.dumps(chunk.get("metadata", {}))
                })
            
            if chunk_ids:
                self.chunks_collection.add(
                    documents=chunk_contents,
                    metadatas=chunk_metadatas,
                    ids=chunk_ids
                )
                
                logger.info(f"✅ {len(chunks)} chunks stored for file: {file_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to store chunks in ChromaDB: {e}")
            raise
    
    def store_extracted_data(self, file_id: str, extracted_data: Dict[str, Any], confidence_score: float = 1.0):
        """Store extracted structured data."""
        try:
            extraction_id = f"{file_id}_extracted"
            
            self.extracted_data_collection.add(
                documents=[json.dumps(extracted_data, indent=2)],
                metadatas=[{
                    "file_id": file_id,
                    "extraction_type": "financial_statement",
                    "confidence_score": confidence_score,
                    "extraction_timestamp": extracted_data.get("timestamp", ""),
                    "data_structure": json.dumps(extracted_data.get("structure", {}))
                }],
                ids=[extraction_id]
            )
            
            logger.info(f"✅ Extracted data stored for file: {file_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to store extracted data in ChromaDB: {e}")
            raise
    
    def search_files(self, query: str, n_results: int = 10) -> List[Dict[str, Any]]:
        """Search files by content."""
        try:
            results = self.files_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            return [
                {
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                }
                for i in range(len(results["ids"][0]))
            ]
            
        except Exception as e:
            logger.error(f"❌ Failed to search files: {e}")
            return []
    
    def search_chunks(self, query: str, file_id: Optional[str] = None, n_results: int = 10) -> List[Dict[str, Any]]:
        """Search document chunks by content."""
        try:
            where_filter = {}
            if file_id:
                where_filter["file_id"] = file_id
            
            results = self.chunks_collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter if where_filter else None
            )
            
            return [
                {
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                }
                for i in range(len(results["ids"][0]))
            ]
            
        except Exception as e:
            logger.error(f"❌ Failed to search chunks: {e}")
            return []
    
    def search_extracted_data(self, query: str, n_results: int = 10) -> List[Dict[str, Any]]:
        """Search extracted data by content."""
        try:
            results = self.extracted_data_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            return [
                {
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                }
                for i in range(len(results["ids"][0]))
            ]
            
        except Exception as e:
            logger.error(f"❌ Failed to search extracted data: {e}")
            return []
    
    def get_file_by_id(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get file by ID."""
        try:
            results = self.files_collection.get(ids=[file_id])
            
            if results["ids"]:
                return {
                    "id": results["ids"][0],
                    "content": results["documents"][0],
                    "metadata": results["metadatas"][0]
                }
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Failed to get file by ID: {e}")
            return None
    
    def get_chunks_by_file_id(self, file_id: str) -> List[Dict[str, Any]]:
        """Get all chunks for a specific file."""
        try:
            results = self.chunks_collection.get(
                where={"file_id": file_id}
            )
            
            return [
                {
                    "id": results["ids"][i],
                    "content": results["documents"][i],
                    "metadata": results["metadatas"][i]
                }
                for i in range(len(results["ids"]))
            ]
            
        except Exception as e:
            logger.error(f"❌ Failed to get chunks by file ID: {e}")
            return []
    
    def get_extracted_data_by_file_id(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get extracted data for a specific file."""
        try:
            extraction_id = f"{file_id}_extracted"
            results = self.extracted_data_collection.get(ids=[extraction_id])
            
            if results["ids"]:
                return {
                    "id": results["ids"][0],
                    "content": results["documents"][0],
                    "metadata": results["metadatas"][0]
                }
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Failed to get extracted data by file ID: {e}")
            return None
    
    def delete_file_data(self, file_id: str):
        """Delete all data associated with a file."""
        try:
            # Delete file
            self.files_collection.delete(ids=[file_id])
            
            # Delete chunks
            chunk_ids = [f"{file_id}_chunk_{i}" for i in range(1000)]  # Reasonable upper limit
            self.chunks_collection.delete(ids=chunk_ids)
            
            # Delete extracted data
            extraction_id = f"{file_id}_extracted"
            self.extracted_data_collection.delete(ids=[extraction_id])
            
            logger.info(f"✅ File data deleted from ChromaDB: {file_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to delete file data: {e}")
            raise
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics for all collections."""
        try:
            stats = {}
            
            # Files collection stats
            files_count = self.files_collection.count()
            stats["files"] = {
                "total": files_count,
                "collection_name": "files"
            }
            
            # Chunks collection stats
            chunks_count = self.chunks_collection.count()
            stats["chunks"] = {
                "total": chunks_count,
                "collection_name": "chunks"
            }
            
            # Extracted data collection stats
            extracted_count = self.extracted_data_collection.count()
            stats["extracted_data"] = {
                "total": extracted_count,
                "collection_name": "extracted_data"
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"❌ Failed to get collection stats: {e}")
            return {}
    
    def reset_collections(self):
        """Reset all collections (use with caution)."""
        try:
            self.client.reset()
            self._init_collections()
            logger.info("✅ ChromaDB collections reset successfully")
            
        except Exception as e:
            logger.error(f"❌ Failed to reset ChromaDB collections: {e}")
            raise


# Global ChromaDB service instance
chromadb_service = ChromaDBService()
