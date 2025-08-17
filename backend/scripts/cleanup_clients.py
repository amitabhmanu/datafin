#!/usr/bin/env python3
"""
Client Database Cleanup Script

This script removes invalid and duplicate client records from the database.
- Invalid clients: those with empty names or "invalid" GSTIN
- Duplicate clients: keeps only the first occurrence of each unique client
"""

import sqlite3
import json
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "data" / "datafin.db"

def cleanup_clients():
    print("🧹 Starting client database cleanup...")
    print(f"📁 Database path: {DB_PATH}")
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Check if clients table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='clients'")
            if not cursor.fetchone():
                print("❌ Clients table does not exist.")
                return
            
            # Get current client count
            cursor.execute("SELECT COUNT(*) FROM clients")
            initial_count = cursor.fetchone()[0]
            print(f"📊 Initial client count: {initial_count}")
            
            # Remove invalid clients (empty names or "invalid" GSTIN)
            print("\n🔍 Removing invalid clients...")
            cursor.execute("""
                DELETE FROM clients 
                WHERE name IS NULL OR name = '' OR gstin = 'invalid'
            """)
            invalid_deleted = cursor.rowcount
            print(f"✅ Removed {invalid_deleted} invalid clients")
            
            # Get remaining clients to identify duplicates
            cursor.execute("SELECT id, name, gstin, pan, address, created_at FROM clients ORDER BY created_at")
            remaining_clients = cursor.fetchall()
            
            # Find duplicates based on name, GSTIN, and PAN combination
            seen_clients = set()
            duplicates_to_remove = []
            
            for client in remaining_clients:
                # Create a unique key for each client
                client_key = (client['name'], client['gstin'], client['pan'])
                
                if client_key in seen_clients:
                    duplicates_to_remove.append(client['id'])
                else:
                    seen_clients.add(client_key)
            
            # Remove duplicate clients (keep the first occurrence)
            if duplicates_to_remove:
                print(f"\n🔍 Removing {len(duplicates_to_remove)} duplicate clients...")
                placeholders = ','.join(['?' for _ in duplicates_to_remove])
                cursor.execute(f"DELETE FROM clients WHERE id IN ({placeholders})", duplicates_to_remove)
                print(f"✅ Removed {len(duplicates_to_remove)} duplicate clients")
            
            # Commit changes
            conn.commit()
            
            # Get final client count
            cursor.execute("SELECT COUNT(*) FROM clients")
            final_count = cursor.fetchone()[0]
            
            print(f"\n📊 Cleanup Summary:")
            print(f"   Initial clients: {initial_count}")
            print(f"   Invalid clients removed: {invalid_deleted}")
            print(f"   Duplicate clients removed: {len(duplicates_to_remove)}")
            print(f"   Final clients: {final_count}")
            print(f"   Total removed: {initial_count - final_count}")
            
            # Show remaining clients
            print(f"\n📋 Remaining clients:")
            cursor.execute("SELECT name, gstin, pan, created_at FROM clients ORDER BY created_at")
            remaining = cursor.fetchall()
            for i, client in enumerate(remaining, 1):
                created_date = datetime.fromisoformat(client['created_at'].replace('Z', '+00:00')).strftime('%Y-%m-%d %H:%M:%S')
                print(f"   {i}. {client['name']} | GSTIN: {client['gstin']} | PAN: {client['pan']} | Created: {created_date}")
            
            print(f"\n✨ Database cleanup completed successfully!")
            
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        return False
    
    return True

if __name__ == "__main__":
    cleanup_clients()
