#!/usr/bin/env python
import os
import sys
import sqlite3

# Database file path
DB_FILE = os.path.abspath('./backend/omniquery.db')

def check_database():
    """Check the SQLite database tables and contents"""
    if not os.path.exists(DB_FILE):
        print(f"❌ Database file not found at: {DB_FILE}")
        sys.exit(1)
        
    print(f"Database file found at: {DB_FILE}")
    
    # Connect to SQLite database
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Get list of tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("\nDatabase Tables:")
    print("================")
    for table in tables:
        print(f"- {table[0]}")
    
    # Check users table
    print("\nUsers Table:")
    print("===========")
    cursor.execute("SELECT id, email, name, role FROM users")
    users = cursor.fetchall()
    
    for user in users:
        print(f"ID: {user[0]}")
        print(f"Email: {user[1]}")
        print(f"Name: {user[2]}")
        print(f"Role: {user[3]}")
        print("-" * 30)
    
    # Check chat sessions
    print("\nChat Sessions:")
    print("=============")
    cursor.execute("SELECT id, user_id, title FROM chat_sessions")
    sessions = cursor.fetchall()
    
    for session in sessions:
        print(f"Session ID: {session[0]}")
        print(f"User ID: {session[1]}")
        print(f"Title: {session[2]}")
        print("-" * 30)
        
        # Get messages for this session
        cursor.execute("SELECT role, content FROM chat_messages WHERE session_id = ?", (session[0],))
        messages = cursor.fetchall()
        
        print("Messages:")
        for message in messages:
            print(f"  [{message[0]}]: {message[1][:50]}..." if len(message[1]) > 50 else f"  [{message[0]}]: {message[1]}")
        
        print("-" * 30)
    
    # Close connection
    conn.close()
    
    print("\n✅ Database verification complete!")
    print("\nFor development with SQLite:")
    print("  cd backend")
    print("  set DATABASE_URL=sqlite:///./omniquery.db")
    print("  uvicorn app.main:app --reload")

if __name__ == "__main__":
    print("Checking SQLite database...")
    check_database() 