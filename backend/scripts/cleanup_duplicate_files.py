#!/usr/bin/env python3
"""
Cleanup script to remove duplicate files from the database and storage.

This script:
1. Identifies files with duplicate filenames and sizes
2. Keeps only the first occurrence of each duplicate
3. Removes duplicate records from the database
4. Deletes duplicate physical files from storage
"""

import os
import sys
import logging
from pathlib import Path

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from services.database_service import db_service

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def cleanup_duplicate_files():
    """Remove duplicate files from database and storage."""
    try:
        logger.info("🔍 Starting duplicate file cleanup...")
        
        # Find duplicate files manually since SQLite GROUP_CONCAT might not work as expected
        try:
            import sqlite3
            conn = sqlite3.connect('backend/backend/data/datafin.db')
            cursor = conn.execute("""
                SELECT filename, file_size, COUNT(*) as count
                FROM files 
                GROUP BY filename, file_size 
                HAVING COUNT(*) > 1
                ORDER BY filename, file_size
            """)
            
            duplicate_groups = cursor.fetchall()
            
            if not duplicate_groups:
                logger.info("✅ No duplicate files found")
                return
            
            logger.info(f"📁 Found {len(duplicate_groups)} groups of duplicate files")
            
            total_removed = 0
            total_files_removed = 0
            
            for dup_group in duplicate_groups:
                filename = dup_group[0]
                file_size = dup_group[1]
                count = dup_group[2]
                
                logger.info(f"📄 Processing duplicates for: {filename} (count: {count})")
                
                # Get all files with this filename and size
                cursor = conn.execute("""
                    SELECT id, file_path, upload_timestamp 
                    FROM files 
                    WHERE filename = ? AND file_size = ?
                    ORDER BY upload_timestamp ASC
                """, (filename, file_size))
                
                files = cursor.fetchall()
                
                # Keep the first file (oldest), remove the rest
                keep_file = files[0]
                duplicate_files = files[1:]
                
                logger.info(f"   Keeping: {keep_file[0]} (uploaded: {keep_file[2]})")
                logger.info(f"   Removing: {len(duplicate_files)} duplicates")
                
                # Remove duplicates from database
                for dup_file in duplicate_files:
                    try:
                        # Delete from database
                        conn.execute("DELETE FROM files WHERE id = ?", (dup_file[0],))
                        
                        # Delete physical file
                        file_path = Path(dup_file[1])
                        if file_path.exists():
                            file_path.unlink()
                            logger.info(f"   🗑️ Deleted physical file: {dup_file[1]}")
                        else:
                            logger.warning(f"   ⚠️ Physical file not found: {dup_file[1]}")
                        
                        total_files_removed += 1
                        
                    except Exception as e:
                        logger.error(f"   ❌ Failed to remove duplicate {dup_file[0]}: {e}")
                
                conn.commit()
                total_removed += 1
                
            conn.close()
            
        except Exception as e:
            logger.error(f"❌ Failed to find duplicates: {e}")
            raise
        
        logger.info(f"✅ Cleanup completed!")
        logger.info(f"   Groups processed: {total_removed}")
        logger.info(f"   Total files removed: {total_files_removed}")
        
    except Exception as e:
        logger.error(f"❌ Cleanup failed: {e}")
        raise

def main():
    """Main function."""
    try:
        cleanup_duplicate_files()
    except KeyboardInterrupt:
        logger.info("⏹️ Cleanup interrupted by user")
    except Exception as e:
        logger.error(f"❌ Cleanup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
