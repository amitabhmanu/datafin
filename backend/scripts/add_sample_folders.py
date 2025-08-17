#!/usr/bin/env python3
"""
Script to add sample folder data to the SQLite database for testing.
"""

import sqlite3
import json
import uuid
from datetime import datetime, timedelta
import os
import sys

# Add the parent directory to the path so we can import the database service
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def add_sample_folders():
    """Add sample folder data to the database."""
    
    # Connect to the database
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'datafin.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # First, get existing clients to associate folders with
        cursor.execute("SELECT id, name FROM clients")
        clients = cursor.fetchall()
        
        if not clients:
            print("No clients found in database. Please add clients first.")
            return
        
        print(f"Found {len(clients)} clients: {[client[1] for client in clients]}")
        
        # Sample folder data
        sample_folders = [
            {
                "name": "Tax Documents 2024",
                "description": "Annual tax documents and returns for 2024",
                "status": "active",
                "total_files": 15,
                "processed_files": 8
            },
            {
                "name": "Bank Statements",
                "description": "Monthly bank statements and transaction records",
                "status": "active",
                "total_files": 12,
                "processed_files": 12
            },
            {
                "name": "Investment Portfolio",
                "description": "Investment documents, certificates, and portfolio statements",
                "status": "active",
                "total_files": 8,
                "processed_files": 3
            },
            {
                "name": "Insurance Policies",
                "description": "Life, health, and property insurance policies",
                "status": "active",
                "total_files": 6,
                "processed_files": 0
            },
            {
                "name": "Property Documents",
                "description": "Property ownership, mortgage, and maintenance documents",
                "status": "active",
                "total_files": 20,
                "processed_files": 15
            },
            {
                "name": "Business Records",
                "description": "Business licenses, permits, and operational documents",
                "status": "active",
                "total_files": 10,
                "processed_files": 7
            },
            {
                "name": "Medical Records",
                "description": "Health records, prescriptions, and medical bills",
                "status": "active",
                "total_files": 5,
                "processed_files": 2
            },
            {
                "name": "Legal Documents",
                "description": "Contracts, agreements, and legal correspondence",
                "status": "active",
                "total_files": 7,
                "processed_files": 4
            }
        ]
        
        # Add folders for each client
        folders_added = 0
        for client_id, client_name in clients:
            print(f"\nAdding folders for client: {client_name}")
            
            for i, folder_data in enumerate(sample_folders):
                folder_id = str(uuid.uuid4())
                created_at = datetime.now() - timedelta(days=30 + i * 3)
                updated_at = datetime.now() - timedelta(days=i * 2)
                
                cursor.execute("""
                    INSERT INTO folders (id, name, client_id, description, status, total_files, processed_files, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    folder_id,
                    folder_data["name"],
                    client_id,
                    folder_data["description"],
                    folder_data["status"],
                    folder_data["total_files"],
                    folder_data["processed_files"],
                    created_at.isoformat(),
                    updated_at.isoformat()
                ))
                
                folders_added += 1
                print(f"  - Added folder: {folder_data['name']} ({folder_data['total_files']} files, {folder_data['processed_files']} processed)")
        
        # Commit the changes
        conn.commit()
        print(f"\nSuccessfully added {folders_added} folders to the database.")
        
        # Verify the data
        cursor.execute("SELECT COUNT(*) FROM folders")
        total_folders = cursor.fetchone()[0]
        print(f"Total folders in database: {total_folders}")
        
        # Show folders by client
        cursor.execute("""
            SELECT c.name, COUNT(f.id) as folder_count, 
                   SUM(f.total_files) as total_files, 
                   SUM(f.processed_files) as processed_files
            FROM clients c
            LEFT JOIN folders f ON c.id = f.client_id
            GROUP BY c.id, c.name
        """)
        
        print("\nFolders by client:")
        for client_name, folder_count, total_files, processed_files in cursor.fetchall():
            print(f"  {client_name}: {folder_count} folders, {total_files or 0} total files, {processed_files or 0} processed")
        
    except Exception as e:
        print(f"Error adding sample folders: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    print("Adding sample folder data to the database...")
    add_sample_folders()
    print("Done!")
