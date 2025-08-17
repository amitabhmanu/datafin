#!/usr/bin/env python3
"""
Script to add sample clients to the DataFin database.
Run this script to populate the database with sample client data.
"""

import sys
import os
import sqlite3
import json
from pathlib import Path
from datetime import datetime
import uuid

# Database path
DB_PATH = Path(__file__).parent.parent / "data" / "datafin.db"


def add_sample_clients():
    """Add sample clients to the database."""
    
    # Sample client data
    sample_clients = [
        {
            "name": "ABC Corporation Ltd.",
            "gstin": "27AABCA1234A1Z5",
            "pan": "AABCA1234A",
            "address": "123 Business Park, Andheri East, Mumbai, Maharashtra 400069",
            "contact_info": {
                "email": "accounts@abccorp.com",
                "phone": "+91-22-1234-5678",
                "contact_person": "Mr. Rajesh Kumar"
            }
        },
        {
            "name": "XYZ Manufacturing Pvt. Ltd.",
            "gstin": "29BXYZM5678B2Z9",
            "pan": "BXYZM5678B",
            "address": "456 Industrial Area, Electronic City, Bangalore, Karnataka 560100",
            "contact_info": {
                "email": "finance@xyzmanufacturing.com",
                "phone": "+91-80-9876-5432",
                "contact_person": "Ms. Priya Sharma"
            }
        },
        {
            "name": "Global Trading Solutions",
            "gstin": "33CGLBT9012C3Z1",
            "pan": "CGLBT9012C",
            "address": "789 Trade Center, T Nagar, Chennai, Tamil Nadu 600017",
            "contact_info": {
                "email": "info@globaltrading.com",
                "phone": "+91-44-4567-8901",
                "contact_person": "Mr. Amit Patel"
            }
        },
        {
            "name": "Tech Innovations India",
            "gstin": "12DTECH3456D4Z7",
            "pan": "DTECH3456D",
            "address": "321 Tech Park, Sector 62, Noida, Uttar Pradesh 201301",
            "contact_info": {
                "email": "accounts@techinnovations.in",
                "phone": "+91-120-2345-6789",
                "contact_person": "Ms. Neha Singh"
            }
        },
        {
            "name": "Metro Retail Chain",
            "gstin": "07EMETR7890E5Z3",
            "pan": "EMETR7890E",
            "address": "654 Mall Road, Connaught Place, New Delhi, Delhi 110001",
            "contact_info": {
                "email": "finance@metroretail.com",
                "phone": "+91-11-3456-7890",
                "contact_person": "Mr. Sanjay Verma"
            }
        }
    ]
    
    print("🚀 Adding sample clients to DataFin database...")
    print(f"📁 Database path: {DB_PATH}")
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            
            # Check if clients table exists
            cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clients'")
            if not cursor.fetchone():
                print("❌ Clients table does not exist. Please run the backend first to initialize the database.")
                return
            
            # Check if clients already exist
            cursor = conn.execute("SELECT COUNT(*) FROM clients")
            existing_count = cursor.fetchone()[0]
            
            if existing_count > 0:
                print(f"⚠️ Database already contains {existing_count} clients.")
                response = input("Do you want to add more sample clients? (y/N): ")
                if response.lower() != 'y':
                    print("Operation cancelled.")
                    return
            
            # Add sample clients
            for i, client_data in enumerate(sample_clients, 1):
                try:
                    client_id = str(uuid.uuid4())
                    now = datetime.utcnow().isoformat()
                    
                    conn.execute("""
                        INSERT INTO clients (id, name, gstin, pan, address, contact_info, 
                                          created_at, updated_at, source_document_id, extracted_metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        client_id,
                        client_data["name"],
                        client_data["gstin"],
                        client_data["pan"],
                        client_data["address"],
                        json.dumps(client_data["contact_info"]),
                        now,
                        now,
                        None,
                        json.dumps({})
                    ))
                    
                    print(f"✅ Added client {i}: {client_data['name']}")
                    
                except Exception as e:
                    print(f"❌ Failed to add client {i} ({client_data['name']}): {e}")
            
            conn.commit()
            print("\n🎉 Sample clients added successfully!")
            
            # Display total clients
            cursor = conn.execute("SELECT COUNT(*) FROM clients")
            total = cursor.fetchone()[0]
            print(f"📊 Total clients in database: {total}")
            
    except Exception as e:
        print(f"❌ Database error: {e}")


if __name__ == "__main__":
    add_sample_clients()
