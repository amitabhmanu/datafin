"""
Job management service for PDF processing.
"""

import uuid
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
from pathlib import Path

from ..models.job_models import ProcessingJob, JobStatus, JobResult, JobList
from ..utils.websocket_utils import (
    send_log_update, send_progress_update, send_chunk_update, 
    send_error_update, send_completion_update
)

logger = logging.getLogger(__name__)


class JobService:
    """Service for managing PDF processing jobs."""
    
    def __init__(self):
        self.jobs: Dict[str, Dict[str, Any]] = {}
        self.db = None  # Will be set by dependency injection
    
    def set_database(self, db_service):
        """Set the database service."""
        self.db = db_service
    
    def create_job(self, file_path: str, password: Optional[str] = None) -> str:
        """Create a new processing job."""
        job_id = str(uuid.uuid4())
        
        job_data = {
            "id": job_id,
            "file_path": file_path,
            "password": password,
            "status": "pending",
            "progress": 0,
            "current_step": "Job created",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "completed_at": None,
            "result": None,
            "error": None,
            "chunks": [],
            "metadata": {}
        }
        
        self.jobs[job_id] = job_data
        logger.info(f"Created new job {job_id} for file {file_path}")
        
        return job_id
    
    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get a job by ID from memory or database."""
        # First check in-memory jobs
        if job_id in self.jobs:
            return self.jobs[job_id]
        
        # If not in memory and database is available, try database
        if self.db:
            try:
                with self.db._get_connection() as conn:
                    cursor = conn.execute("""
                        SELECT * FROM jobs WHERE id = ?
                    """, (job_id,))
                    
                    row = cursor.fetchone()
                    if row:
                        return dict(row)
                    return None
            except Exception as e:
                logger.error(f"❌ Failed to get job {job_id} from database: {e}")
                return None
        
        return None

    def get_current_job_for_file(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get the current active job for a file."""
        try:
            with self.db._get_connection() as conn:
                cursor = conn.execute("""
                    SELECT * FROM jobs 
                    WHERE file_id = ? AND status IN ('pending', 'processing')
                    ORDER BY created_at DESC
                    LIMIT 1
                """, (file_id,))
                
                row = cursor.fetchone()
                if row:
                    return dict(row)
                return None
        except Exception as e:
            logger.error(f"❌ Failed to get current job for file {file_id}: {e}")
            return None
    
    def update_job_status(self, job_id: str, status: str, step: str = None, progress: int = None):
        """Update job status and progress."""
        if job_id in self.jobs:
            job = self.jobs[job_id]
            job["status"] = status
            
            if step:
                job["current_step"] = step
            
            if progress is not None:
                job["progress"] = max(0, min(100, progress))  # Ensure progress is 0-100
            
            logger.info(f"Updated job {job_id}: {status} - {step or 'No step'}")
    
    def update_job_progress(self, job_id: str, progress: int, step: str):
        """Update job progress and step."""
        self.update_job_status(job_id, "processing", step, progress)
    
    def complete_job(self, job_id: str, result: Dict[str, Any], success: bool = True):
        """Mark a job as completed."""
        if job_id in self.jobs:
            job = self.jobs[job_id]
            job["status"] = "completed" if success else "failed"
            job["progress"] = 100 if success else job["progress"]
            job["completed_at"] = datetime.now(timezone.utc).isoformat()
            job["result"] = result if success else None
            job["current_step"] = "Job completed" if success else "Job failed"
            
            if not success:
                job["error"] = result.get("error", "Unknown error")
            
            logger.info(f"Job {job_id} completed with status: {job['status']}")
    
    def fail_job(self, job_id: str, error_message: str):
        """Mark a job as failed."""
        if job_id in self.jobs:
            job = self.jobs[job_id]
            job["status"] = "failed"
            job["completed_at"] = datetime.now(timezone.utc).isoformat()
            job["error"] = error_message
            job["current_step"] = "Job failed"
            
            logger.error(f"Job {job_id} failed: {error_message}")
    
    def add_chunk_data(self, job_id: str, chunk_data: Dict[str, Any]):
        """Add chunk processing data to a job."""
        if job_id in self.jobs:
            if "chunks" not in self.jobs[job_id]:
                self.jobs[job_id]["chunks"] = []
            
            self.jobs[job_id]["chunks"].append(chunk_data)
    
    def get_job_status(self, job_id: str) -> Optional[JobStatus]:
        """Get job status for API response."""
        job = self.get_job(job_id)
        if not job:
            return None
        
        return JobStatus(
            job_id=job["id"],
            status=job["status"],
            progress=job["progress"],
            current_step=job["current_step"],
            created_at=datetime.fromisoformat(job["created_at"]),
            completed_at=datetime.fromisoformat(job["completed_at"]) if job.get("completed_at") else None
        )
    
    def get_job_result(self, job_id: str) -> Optional[JobResult]:
        """Get job result for API response."""
        job = self.get_job(job_id)
        if not job:
            return None
        
        return JobResult(
            job_id=job["id"],
            status=job["status"],
            result=job.get("result"),
            error=job.get("error"),
            created_at=datetime.fromisoformat(job["created_at"]),
            completed_at=datetime.fromisoformat(job["completed_at"]) if job.get("completed_at") else None
        )
    
    def list_jobs(self) -> JobList:
        """Get list of all jobs."""
        job_statuses = []
        
        for job in self.jobs.values():
            try:
                job_status = JobStatus(
                    job_id=job["id"],
                    status=job["status"],
                    progress=job["progress"],
                    current_step=job["current_step"],
                    created_at=datetime.fromisoformat(job["created_at"]),
                    completed_at=datetime.fromisoformat(job["completed_at"]) if job.get("completed_at") else None
                )
                job_statuses.append(job_status)
            except Exception as e:
                logger.error(f"Error creating job status for job {job.get('id', 'unknown')}: {e}")
        
        return JobList(
            jobs=job_statuses,
            total=len(job_statuses)
        )
    
    def cleanup_completed_jobs(self, max_age_hours: int = 24):
        """Clean up old completed jobs to prevent memory bloat."""
        cutoff_time = datetime.now(timezone.utc).timestamp() - (max_age_hours * 3600)
        jobs_to_remove = []
        
        for job_id, job in self.jobs.items():
            if job.get("completed_at"):
                try:
                    job_time = datetime.fromisoformat(job["completed_at"]).timestamp()
                    if job_time < cutoff_time:
                        jobs_to_remove.append(job_id)
                except Exception as e:
                    logger.warning(f"Error parsing completion time for job {job_id}: {e}")
        
        for job_id in jobs_to_remove:
            del self.jobs[job_id]
            logger.info(f"Cleaned up old job {job_id}")
        
        return len(jobs_to_remove)
    
    def get_job_count(self) -> int:
        """Get total number of jobs."""
        return len(self.jobs)
    
    def get_jobs_by_status(self, status: str) -> List[Dict[str, Any]]:
        """Get all jobs with a specific status."""
        return [job for job in self.jobs.values() if job["status"] == status]
    
    def delete_job(self, job_id: str) -> bool:
        """Delete a job by ID."""
        if job_id in self.jobs:
            del self.jobs[job_id]
            logger.info(f"Deleted job {job_id}")
            return True
        return False
    
    def get_job_statistics(self) -> Dict[str, Any]:
        """Get job statistics."""
        total_jobs = len(self.jobs)
        pending_jobs = len([j for j in self.jobs.values() if j["status"] == "pending"])
        processing_jobs = len([j for j in self.jobs.values() if j["status"] == "processing"])
        completed_jobs = len([j for j in self.jobs.values() if j["status"] == "completed"])
        failed_jobs = len([j for j in self.jobs.values() if j["status"] == "failed"])
        
        # Calculate success rate based on finished jobs (completed + failed)
        finished_jobs = completed_jobs + failed_jobs
        success_rate = (completed_jobs / finished_jobs * 100) if finished_jobs > 0 else 0
        
        return {
            "total_jobs": total_jobs,
            "pending_jobs": pending_jobs,
            "processing_jobs": processing_jobs,
            "completed_jobs": completed_jobs,
            "failed_jobs": failed_jobs,
            "success_rate": success_rate
        }


# Global job service instance
job_service = JobService()
