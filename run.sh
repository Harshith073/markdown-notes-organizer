#!/bin/bash

# Markdown Notes Organizer - Quick Start Script

echo "╔═══════════════════════════════════════════════════════╗"
echo "║   Markdown Notes Organizer - Quick Start             ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "Error: Failed to create virtual environment"
        exit 1
    fi
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

# Run the application
echo ""
echo "Starting application..."
python app.py
