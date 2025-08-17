#!/bin/bash

# PDF Data Extraction Tool - Environment Setup Script

echo "Setting up PDF Data Extraction Tool environment..."

# Check if Python 3.8+ is installed
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+' | head -1)
if [ -z "$python_version" ]; then
    echo "Error: Python 3.8+ is required but not found."
    exit 1
fi

echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

echo "Environment setup complete!"
echo "To activate the virtual environment, run: source venv/bin/activate"
