#!/usr/bin/env python
import os
import sys
import time

# Use SQLite for local development to avoid authentication issues
os.environ["DATABASE_URL"] = "sqlite:///./backend/omniquery.db"

# Add the backend directory to the Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(os.path.dirname(current_dir), 'backend')
sys.path.append(backend_dir)

def initialize_database():
    """
    Initialize the database by creating all tables and adding initial data.
    """
    print("Initializing database with SQLite (for development)...")
    print(f"Database will be created at: {os.path.abspath('./backend/omniquery.db')}")
    
    try:
        # Import here to avoid importing before setting DATABASE_URL
        from app.db.init_db import init_db, create_initial_data
        from app.db.session import SessionLocal
        
        # Create tables
        init_db()
        
        # Create initial data
        db = SessionLocal()
        try:
            create_initial_data(db)
        finally:
            db.close()
        
        print("✅ Database initialization complete!")
        print("\nFor production, use PostgreSQL with Docker:")
        print("  docker-compose up -d db")
        print("\nFor development, you can use the SQLite database directly:")
        print("  cd backend && uvicorn app.main:app --reload")
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("Starting database initialization...")
    initialize_database() 