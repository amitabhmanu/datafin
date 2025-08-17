"""
Processing Artifact Service for DataFin

This service manages the storage and retrieval of processing artifacts
including PDF chunks, extracted JSON data, and consolidated results.
"""

import os
import json
import logging
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from uuid import uuid4

from ..models.enhanced_models import ProcessingArtifact, ProcessingStep

logger = logging.getLogger(__name__)


class ProcessingArtifactService:
    """Service for managing processing artifacts."""
    
    def __init__(self, base_storage_path: str = "storage/processing"):
        self.base_storage_path = Path(base_storage_path)
        self.chunks_dir = self.base_storage_path / "chunks"
        self.extracted_data_dir = self.base_storage_path / "extracted_data"
        self.consolidated_dir = self.base_storage_path / "consolidated"
        self.temp_dir = self.base_storage_path / "temp"
        
        # Create directories if they don't exist
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure all required directories exist."""
        for directory in [self.chunks_dir, self.extracted_data_dir, self.consolidated_dir, self.temp_dir]:
            directory.mkdir(parents=True, exist_ok=True)
    
    def create_file_processing_directories(self, file_id: str) -> Dict[str, str]:
        """Create processing directories for a specific file."""
        file_chunks_dir = self.chunks_dir / file_id
        file_extracted_dir = self.extracted_data_dir / file_id
        file_consolidated_dir = self.consolidated_dir / file_id
        
        # Create directories
        file_chunks_dir.mkdir(exist_ok=True)
        file_extracted_dir.mkdir(exist_ok=True)
        file_consolidated_dir.mkdir(exist_ok=True)
        
        return {
            "chunks_directory": str(file_chunks_dir),
            "extracted_data_directory": str(file_extracted_dir),
            "consolidated_data_directory": str(file_consolidated_dir)
        }
    
    def store_pdf_chunk(self, file_id: str, chunk_index: int, chunk_content: bytes, 
                        chunk_metadata: Dict[str, Any]) -> ProcessingArtifact:
        """Store a PDF chunk."""
        file_chunks_dir = self.chunks_dir / file_id
        chunk_filename = f"chunk_{chunk_index:03d}.pdf"
        chunk_path = file_chunks_dir / chunk_filename
        
        # Write chunk to file
        with open(chunk_path, 'wb') as f:
            f.write(chunk_content)
        
        # Create artifact record
        artifact = ProcessingArtifact(
            id=str(uuid4()),
            file_id=file_id,
            artifact_type="chunk",
            file_path=str(chunk_path),
            file_size=len(chunk_content),
            metadata=chunk_metadata,
            processing_step="chunking",
            chunk_index=chunk_index
        )
        
        logger.info(f"Stored PDF chunk {chunk_index} for file {file_id}: {chunk_path}")
        return artifact
    
    def store_extracted_data(self, file_id: str, chunk_index: int, extracted_json: Dict[str, Any],
                           confidence_score: Optional[float] = None) -> ProcessingArtifact:
        """Store extracted JSON data from a chunk."""
        file_extracted_dir = self.extracted_data_dir / file_id
        json_filename = f"chunk_{chunk_index:03d}_extracted.json"
        json_path = file_extracted_dir / json_filename
        
        # Write JSON to file
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(extracted_json, f, indent=2, ensure_ascii=False)
        
        # Create artifact record
        artifact = ProcessingArtifact(
            id=str(uuid4()),
            file_id=file_id,
            artifact_type="extracted_data",
            file_path=str(json_path),
            file_size=os.path.getsize(json_path),
            metadata={"chunk_index": chunk_index, "extraction_timestamp": datetime.utcnow().isoformat()},
            processing_step="data_extraction",
            chunk_index=chunk_index,
            extraction_confidence=confidence_score
        )
        
        logger.info(f"Stored extracted data for chunk {chunk_index} of file {file_id}: {json_path}")
        return artifact
    
    def store_consolidated_data(self, file_id: str, consolidated_json: Dict[str, Any],
                              consolidation_metadata: Dict[str, Any]) -> ProcessingArtifact:
        """Store the final consolidated JSON data."""
        file_consolidated_dir = self.consolidated_dir / file_id
        consolidated_filename = "consolidated_data.json"
        consolidated_path = file_consolidated_dir / consolidated_filename
        
        # Write consolidated JSON to file
        with open(consolidated_path, 'w', encoding='utf-8') as f:
            json.dump(consolidated_json, f, indent=2, ensure_ascii=False)
        
        # Create artifact record
        artifact = ProcessingArtifact(
            id=str(uuid4()),
            file_id=file_id,
            artifact_type="consolidated",
            file_path=str(consolidated_path),
            file_size=os.path.getsize(consolidated_path),
            metadata=consolidation_metadata,
            processing_step="consolidation"
        )
        
        logger.info(f"Stored consolidated data for file {file_id}: {consolidated_path}")
        return artifact
    
    def get_file_artifacts(self, file_id: str, artifact_type: Optional[str] = None) -> List[ProcessingArtifact]:
        """Get all artifacts for a specific file."""
        # This would typically query a database
        # For now, we'll scan the file system
        artifacts = []
        
        if artifact_type is None or artifact_type == "chunk":
            chunks_dir = self.chunks_dir / file_id
            if chunks_dir.exists():
                for chunk_file in chunks_dir.glob("chunk_*.pdf"):
                    # Extract chunk index from filename
                    chunk_index = int(chunk_file.stem.split('_')[1])
                    artifacts.append(ProcessingArtifact(
                        id=str(uuid4()),
                        file_id=file_id,
                        artifact_type="chunk",
                        file_path=str(chunk_file),
                        file_size=chunk_file.stat().st_size,
                        metadata={"chunk_index": chunk_index},
                        processing_step="chunking",
                        chunk_index=chunk_index
                    ))
        
        if artifact_type is None or artifact_type == "extracted_data":
            extracted_dir = self.extracted_data_dir / file_id
            if extracted_dir.exists():
                for json_file in extracted_dir.glob("chunk_*_extracted.json"):
                    # Extract chunk index from filename
                    chunk_index = int(json_file.stem.split('_')[1])
                    artifacts.append(ProcessingArtifact(
                        id=str(uuid4()),
                        file_id=file_id,
                        artifact_type="extracted_data",
                        file_path=str(json_file),
                        file_size=json_file.stat().st_size,
                        metadata={"chunk_index": chunk_index},
                        processing_step="data_extraction",
                        chunk_index=chunk_index
                    ))
        
        if artifact_type is None or artifact_type == "consolidated":
            consolidated_dir = self.consolidated_dir / file_id
            consolidated_file = consolidated_dir / "consolidated_data.json"
            if consolidated_file.exists():
                artifacts.append(ProcessingArtifact(
                    id=str(uuid4()),
                    file_id=file_id,
                    artifact_type="consolidated",
                    file_path=str(consolidated_file),
                    file_size=consolidated_file.stat().st_size,
                    metadata={},
                    processing_step="consolidation"
                ))
        
        return artifacts
    
    def get_artifact_content(self, artifact: ProcessingArtifact) -> Any:
        """Get the content of an artifact."""
        if artifact.artifact_type == "chunk":
            # Return PDF chunk as bytes
            with open(artifact.file_path, 'rb') as f:
                return f.read()
        elif artifact.artifact_type in ["extracted_data", "consolidated"]:
            # Return JSON content
            with open(artifact.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            raise ValueError(f"Unknown artifact type: {artifact.artifact_type}")
    
    def cleanup_file_artifacts(self, file_id: str):
        """Clean up all artifacts for a specific file."""
        try:
            # Remove chunks
            chunks_dir = self.chunks_dir / file_id
            if chunks_dir.exists():
                shutil.rmtree(chunks_dir)
            
            # Remove extracted data
            extracted_dir = self.extracted_data_dir / file_id
            if extracted_dir.exists():
                shutil.rmtree(extracted_dir)
            
            # Remove consolidated data
            consolidated_dir = self.consolidated_dir / file_id
            if consolidated_dir.exists():
                shutil.rmtree(consolidated_dir)
            
            logger.info(f"Cleaned up all artifacts for file {file_id}")
        except Exception as e:
            logger.error(f"Failed to cleanup artifacts for file {file_id}: {e}")
    
    def get_processing_summary(self, file_id: str) -> Dict[str, Any]:
        """Get a summary of processing artifacts for a file."""
        artifacts = self.get_file_artifacts(file_id)
        
        summary = {
            "file_id": file_id,
            "total_artifacts": len(artifacts),
            "chunks": [],
            "extracted_data": [],
            "consolidated_data": None,
            "total_size_bytes": 0
        }
        
        for artifact in artifacts:
            summary["total_size_bytes"] += artifact.file_size
            
            if artifact.artifact_type == "chunk":
                summary["chunks"].append({
                    "chunk_index": artifact.chunk_index,
                    "file_path": artifact.file_path,
                    "file_size": artifact.file_size,
                    "created_at": artifact.created_at.isoformat()
                })
            elif artifact.artifact_type == "extracted_data":
                summary["extracted_data"].append({
                    "chunk_index": artifact.chunk_index,
                    "file_path": artifact.file_path,
                    "file_size": artifact.file_size,
                    "confidence": artifact.extraction_confidence,
                    "created_at": artifact.created_at.isoformat()
                })
            elif artifact.artifact_type == "consolidated":
                summary["consolidated_data"] = {
                    "file_path": artifact.file_path,
                    "file_size": artifact.file_size,
                    "created_at": artifact.created_at.isoformat()
                }
        
        # Sort chunks and extracted data by index
        summary["chunks"].sort(key=lambda x: x["chunk_index"])
        summary["extracted_data"].sort(key=lambda x: x["chunk_index"])
        
        return summary


# Create global instance
processing_artifact_service = ProcessingArtifactService()
