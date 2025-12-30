#!/usr/bin/env python
import os
import sys
import sqlite3
import uuid
import datetime

# Database file path
DB_FILE = os.path.abspath('./backend/omniquery.db')

def create_database():
    """Create a simplified SQLite database for development"""
    # Remove existing database file if it exists
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    
    # Connect to SQLite database
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    print(f"Creating SQLite database at: {DB_FILE}")
    
    # Create users table
    cursor.execute('''
    CREATE TABLE users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        name TEXT,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'user',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Create chat_sessions table
    cursor.execute('''
    CREATE TABLE chat_sessions (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        title TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create chat_messages table
    cursor.execute('''
    CREATE TABLE chat_messages (
        id TEXT PRIMARY KEY,
        session_id TEXT NOT NULL,
        user_id TEXT,
        content TEXT NOT NULL,
        role TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES chat_sessions (id),
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Create files table
    cursor.execute('''
    CREATE TABLE user_files (
        id TEXT PRIMARY KEY,
        user_id TEXT NOT NULL,
        filename TEXT NOT NULL,
        file_type TEXT,
        url TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')
    
    # Insert sample data
    # Create admin and test users
    admin_id = str(uuid.uuid4())
    test_id = str(uuid.uuid4())
    
    # Simple password hashing for development (this is not secure)
    # In real implementation, use proper password hashing
    admin_password = "pbkdf2:sha256:260000$rqAzPzZ2S0fcidaa$1f0a9d91770c9e95bdcd09e4c6e5f1397ff15ef83e772c7deb8d4c4a29a0e805"
    test_password = "pbkdf2:sha256:260000$XtUXjAHK2lLcFvmv$ee4cdb6fce49cdf1c32441a9e33196bb8a8a0bf07b7e372cb32f2eab574a5f62"
    
    # Insert users
    cursor.execute("INSERT INTO users (id, email, name, password_hash, role) VALUES (?, ?, ?, ?, ?)",
                   (admin_id, "admin@example.com", "Admin User", admin_password, "admin"))
    
    cursor.execute("INSERT INTO users (id, email, name, password_hash, role) VALUES (?, ?, ?, ?, ?)",
                   (test_id, "test@example.com", "Test User", test_password, "user"))
    
    conn.commit()
    
    # Create chat session
    session_id = str(uuid.uuid4())
    cursor.execute("INSERT INTO chat_sessions (id, user_id, title) VALUES (?, ?, ?)",
                   (session_id, test_id, "Getting Started"))
    
    conn.commit()
    
    # Create chat messages
    message1_id = str(uuid.uuid4())
    message2_id = str(uuid.uuid4())
    
    cursor.execute("INSERT INTO chat_messages (id, session_id, user_id, content, role) VALUES (?, ?, ?, ?, ?)",
                   (message1_id, session_id, test_id, 
                    "Hello, I'm new to OmniQuery. What can you help me with?", "user"))
    
    cursor.execute("INSERT INTO chat_messages (id, session_id, user_id, content, role) VALUES (?, ?, ?, ?, ?)",
                   (message2_id, session_id, None, 
                    "Welcome to OmniQuery! I can help you with document analysis, create summaries, and much more. What would you like to explore today?", 
                    "assistant"))
    
    # Create sample files
    file1_id = str(uuid.uuid4())
    file2_id = str(uuid.uuid4())
    
    cursor.execute("INSERT INTO user_files (id, user_id, filename, file_type, url) VALUES (?, ?, ?, ?, ?)",
                   (file1_id, test_id, "sample_resume.pdf", "pdf", "https://example.com/files/sample_resume.pdf"))
    
    cursor.execute("INSERT INTO user_files (id, user_id, filename, file_type, url) VALUES (?, ?, ?, ?, ?)",
                   (file2_id, admin_id, "company_report.pdf", "pdf", "https://example.com/files/company_report.pdf"))
    
    # Commit changes and close connection
    conn.commit()
    conn.close()
    
    print("✅ Database initialization complete!")
    print("\nFor development, you can run the backend directly:")
    print("  cd backend && uvicorn app.main:app --reload")
    print("\nMake sure to set the DATABASE_URL environment variable:")
    print(f"  DATABASE_URL=sqlite:///{DB_FILE}")

if __name__ == "__main__":
    print("Starting SQLite database initialization...")
    create_database() 