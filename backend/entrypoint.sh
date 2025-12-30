#!/bin/sh

# Set the python path
export PYTHONPATH=/app

# Initialize the database
python /app/scripts/init_db.py

# Start the main application
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 