#!/usr/bin/env python3
"""
Script to update existing PDF files' password protection status in the database.

This script:
1. Scans all existing PDF files in the database
2. Analyzes each PDF to detect if it's password protected
3. Updates the database with the correct password protection status
"""

import os
import sys
import logging
from pathlib import Path

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Change to the backend directory to ensure correct database path
os.chdir(os.path.join(os.path.dirname(__file__), '..'))

from services.database_service import db_service

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def detect_pdf_password_protection(file_path: str) -> bool:
    """Detect if a PDF file is password protected."""
    try:
        from PyPDF2 import PdfReader
        with open(file_path, 'rb') as file:
            pdf_reader = PdfReader(file)
            return pdf_reader.is_encrypted
    except ImportError:
        logger.warning("PyPDF2 not available, cannot detect PDF password protection")
        return False
    except Exception as e:
        logger.warning(f"Error detecting PDF password protection for {file_path}: {e}")
        return False

def update_password_protection():
    """Update password protection status for all existing PDF files."""
    try:
        logger.info("🔍 Starting password protection detection for existing PDF files...")
        
        # Get all files from the database
        all_files = db_service.get_all_files()
        
        if not all_files:
            logger.info("✅ No files found in database")
            return
        
        logger.info(f"📁 Found {len(all_files)} files in database")
        
        updated_count = 0
        pdf_count = 0
        
        for file in all_files:
            # Only process PDF files
            if not file.filename.lower().endswith('.pdf'):
                continue
                
            pdf_count += 1
            logger.info(f"🔍 Processing PDF: {file.filename}")
            
            # Check if file exists on disk
            if not os.path.exists(file.file_path):
                logger.warning(f"⚠️ File not found on disk: {file.file_path}")
                continue
            
            # Detect password protection
            is_password_protected = detect_pdf_password_protection(file.file_path)
            
            # Update database if status changed
            if file.is_password_protected != is_password_protected:
                logger.info(f"🔄 Updating {file.filename}: password protected = {is_password_protected}")
                
                # Update the file record
                try:
                    db_service.update_file_password_protection(file.id, is_password_protected)
                    updated_count += 1
                    logger.info(f"✅ Updated {file.filename}")
                except Exception as e:
                    logger.error(f"❌ Failed to update {file.filename}: {e}")
            else:
                logger.info(f"✅ {file.filename} already has correct status: {is_password_protected}")
        
        logger.info(f"🎉 Password protection detection completed!")
        logger.info(f"📊 Processed {pdf_count} PDF files")
        logger.info(f"🔄 Updated {updated_count} files")
        
    except Exception as e:
        logger.error(f"❌ Failed to update password protection: {e}")
        raise

if __name__ == "__main__":
    update_password_protection()
