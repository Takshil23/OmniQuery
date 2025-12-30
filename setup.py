#!/usr/bin/env python
import os
import subprocess
import sys
import time

def print_section(title):
    """Print a section title with a visual separator"""
    print("\n" + "=" * 60)
    print(f" {title} ".center(60, "-"))
    print("=" * 60)

def run_command(command, cwd=None):
    """Run a shell command and print its output in real-time"""
    print(f"Running: {' '.join(command)}")
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        cwd=cwd
    )
    
    # Print output in real-time
    for line in iter(process.stdout.readline, ''):
        print(line, end='')
    
    # Wait for process to complete
    process.wait()
    return process.returncode

def setup_backend():
    """Set up the backend environment and dependencies"""
    print_section("Backend Setup")
    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
    
    # Check if backend directory exists
    if not os.path.isdir(backend_dir):
        print(f"Error: Backend directory not found at {backend_dir}")
        return False
    
    # Install backend dependencies
    print("Installing backend dependencies...")
    if os.name == 'nt':  # Windows
        result = run_command(["pip", "install", "-r", "requirements.txt"], cwd=backend_dir)
    else:  # Unix-like
        result = run_command(["pip3", "install", "-r", "requirements.txt"], cwd=backend_dir)
    
    if result != 0:
        print("Error: Failed to install backend dependencies")
        return False
    
    print("✅ Backend dependencies installed successfully")
    return True

def setup_database():
    """Initialize the database with required tables and initial data"""
    print_section("Database Setup")
    scripts_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scripts')
    
    # Run the database initialization script
    print("Initializing SQLite database for development...")
    if os.name == 'nt':  # Windows
        result = run_command(["python", "init_database_sqlite.py"], cwd=scripts_dir)
    else:  # Unix-like
        result = run_command(["python3", "init_database_sqlite.py"], cwd=scripts_dir)
    
    if result != 0:
        print("Error: Failed to initialize database")
        return False
    
    print("✅ Database initialized successfully")
    return True

def main():
    """Main setup function"""
    print_section("OmniQuery Setup")
    print("This script will set up the OmniQuery application.")
    
    start_time = time.time()
    
    # Set up the backend
    if not setup_backend():
        print("Setup failed. Please check the errors above.")
        sys.exit(1)
    
    # Set up the database
    if not setup_database():
        print("Database setup failed. Please check the errors above.")
        sys.exit(1)
    
    # Setup complete
    elapsed_time = time.time() - start_time
    print_section("Setup Complete")
    print(f"Setup completed in {elapsed_time:.2f} seconds.")
    print("\nFor development with SQLite:")
    print("  cd backend")
    print("  set DATABASE_URL=sqlite:///./omniquery.db")
    print("  uvicorn app.main:app --reload")
    print("\nFor production with Docker:")
    print("  docker-compose up")

if __name__ == "__main__":
    main() 