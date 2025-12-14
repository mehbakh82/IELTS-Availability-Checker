#!/bin/bash
# Quick start script for IELTS Monitor

echo "Starting IELTS Exam Availability Monitor..."
echo "Press Ctrl+C to stop"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
else
    echo "Virtual environment not found. Creating one..."
    python3 -m venv venv
    source venv/bin/activate
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if dependencies are installed
if ! python -c "import requests" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if config exists
if [ ! -f "config.json" ]; then
    echo "Config file not found. Running setup..."
    python setup.py
fi

# Run the monitor
python ielts_monitor.py


