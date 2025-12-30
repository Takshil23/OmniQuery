import os
import subprocess
import sys
import shutil
from pathlib import Path

def create_env_file():
    """Create .env file if it doesn't exist"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        shutil.copy(env_example, env_file)
        print("Created .env file from .env.example")
    elif not env_file.exists():
        # Create default env file
        with open(env_file, "w") as f:
            f.write("""# Server settings
PORT=8000

# Database settings
DATABASE_URL=sqlite:///./omniquery.db

# JWT Authentication
SECRET_KEY=omniquery-dev-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# LLM API Keys - Replace with your actual API keys if available
# For development, the application will use simulated responses if keys are not provided
OPENAI_API_KEY=dummy-key-for-development
GEMINI_API_KEY=dummy-key-for-development
CLAUDE_API_KEY=dummy-key-for-development
GROQ_API_KEY=dummy-key-for-development

# Cors settings
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Logging
LOG_LEVEL=INFO
""")
        print("Created default .env file")
    else:
        print(".env file already exists")

def create_venv():
    """Create virtual environment if it doesn't exist"""
    venv_path = Path("venv")
    
    if not venv_path.exists():
        print("Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", "venv"])
        print("Virtual environment created at ./venv")
    else:
        print("Virtual environment already exists at ./venv")

def install_dependencies():
    """Install dependencies from requirements.txt"""
    if os.name == "nt":  # Windows
        pip_path = Path("venv") / "Scripts" / "pip"
    else:  # Unix-like
        pip_path = Path("venv") / "bin" / "pip"
    
    requirements_path = Path("requirements.txt")
    
    if requirements_path.exists():
        print("Installing dependencies from requirements.txt...")
        subprocess.run([str(pip_path), "install", "-r", "requirements.txt"])
        print("Dependencies installed")
    else:
        print("Error: requirements.txt not found")
        return False
    
    return True

def initialize_database():
    """Initialize the database"""
    if os.name == "nt":  # Windows
        python_path = Path("venv") / "Scripts" / "python"
    else:  # Unix-like
        python_path = Path("venv") / "bin" / "python"
    
    scripts_dir = Path("scripts")
    if not scripts_dir.exists():
        os.makedirs(scripts_dir)
    
    init_db_script = scripts_dir / "init_database.py"
    
    if not init_db_script.exists():
        print("Database initialization script not found")
        return False
    
    print("Initializing database...")
    subprocess.run([str(python_path), str(init_db_script)])
    print("Database initialized")
    
    return True

def main():
    print("Setting up OmniQuery backend...")
    
    # Create .env file
    create_env_file()
    
    # Create virtual environment
    create_venv()
    
    # Install dependencies
    if not install_dependencies():
        print("Failed to install dependencies")
        return
    
    # Initialize database
    if not initialize_database():
        print("Failed to initialize database")
        return
    
    print("\nSetup complete! You can now run the server with:")
    if os.name == "nt":  # Windows
        print("venv\\Scripts\\python run.py")
    else:  # Unix-like
        print("venv/bin/python run.py")

if __name__ == "__main__":
    main() 