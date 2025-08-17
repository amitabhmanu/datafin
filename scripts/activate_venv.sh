#!/bin/bash

echo "🔧 Activating DataFin Virtual Environment for Git Bash"

# Check if virtual environment exists
if [ ! -f "venv/Scripts/python.exe" ]; then
    echo "❌ Virtual environment not found. Please run setup_environment.sh first."
    exit 1
fi

# Set environment variables for Git Bash
export VIRTUAL_ENV="$(pwd)/venv"
export PATH="$VIRTUAL_ENV/Scripts:$PATH"

# Create a function to use the virtual environment Python
venv_python() {
    "$VIRTUAL_ENV/Scripts/python.exe" "$@"
}

# Create a function to use the virtual environment pip
venv_pip() {
    "$VIRTUAL_ENV/Scripts/python.exe" -m pip "$@"
}

# Create a function to use the virtual environment uvicorn
venv_uvicorn() {
    "$VIRTUAL_ENV/Scripts/python.exe" -m uvicorn "$@"
}

# Export the functions so they can be used
export -f venv_python
export -f venv_pip
export -f venv_uvicorn

echo "✅ Virtual environment activated!"
echo ""
echo "Available commands:"
echo "  venv_python <script>  - Run Python script with virtual environment"
echo "  venv_pip <command>    - Run pip with virtual environment"
echo "  venv_uvicorn <args>   - Run uvicorn with virtual environment"
echo ""
echo "Current Python: $(venv_python --version)"
echo "Current pip: $(venv_pip --version)"
echo ""
echo "To deactivate, run: deactivate"
echo ""

# Add deactivate function
deactivate() {
    unset VIRTUAL_ENV
    unset PATH
    unset -f venv_python
    unset -f venv_pip
    unset -f venv_uvicorn
    unset -f deactivate
    echo "Virtual environment deactivated."
}
export -f deactivate
