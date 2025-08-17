#!/usr/bin/env python3
"""
Simple script to verify the current state of the clients table
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "data" / "datafin.db"

def verify_clients():
    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM clients")
            count = cursor.fetchone()[0]
            print(f"Total clients in database: {count}")
            
            if count > 0:
                cursor.execute("SELECT name, gstin, pan FROM clients ORDER BY created_at")
                rows = cursor.fetchall()
                print("\nCurrent clients:")
                for i, row in enumerate(rows, 1):
                    print(f"{i}. {row[0]} | GSTIN: {row[1]} | PAN: {row[2]}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    verify_clients()
