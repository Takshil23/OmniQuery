import os
import sys

# Add the parent directory to the Python path so we can import from the app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.init_db import init_db, create_initial_data
from app.db.session import SessionLocal

def initialize_database():
    """
    Initialize the database by creating all tables and adding initial data.
    """
    print("Initializing database...")
    # Create tables
    init_db()
    
    # Create initial data
    db = SessionLocal()
    try:
        create_initial_data(db)
    finally:
        db.close()
    
    print("Database initialization complete!")

if __name__ == "__main__":
    initialize_database() 