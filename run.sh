#!/usr/bin/env bash
# Bash script to set up virtual environment and run the PI WebAPI Simulator
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

VENV_DIR="$SCRIPT_DIR/venv"
REQ_FILE="$SCRIPT_DIR/requirements.txt"
APP_FILE="$SCRIPT_DIR/app.py"
PYTHON_EXE="$VENV_DIR/bin/python"
PIP_EXE="$VENV_DIR/bin/pip"

GRAY='\033[0;90m'
CYAN='\033[0;36m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
RESET='\033[0m'

# Check if Python is installed (prefer python3, fall back to python)
if command -v python3 >/dev/null 2>&1; then
    SYSTEM_PYTHON="python3"
elif command -v python >/dev/null 2>&1; then
    SYSTEM_PYTHON="python"
else
    echo -e "${RED}Python is not installed or not in system PATH. Please install Python.${RESET}" >&2
    exit 1
fi
echo -e "${GRAY}Found Python: $("$SYSTEM_PYTHON" --version 2>&1)${RESET}"

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo -e "${CYAN}Creating Python virtual environment in $VENV_DIR...${RESET}"
    "$SYSTEM_PYTHON" -m venv "$VENV_DIR"
fi

# Install requirements
echo -e "${CYAN}Installing requirements from requirements.txt...${RESET}"
"$PYTHON_EXE" -m pip install --upgrade pip
"$PIP_EXE" install -r "$REQ_FILE"

# Start the simulator
echo -e "${GREEN}Starting PI WebAPI Simulator on http://localhost:5000...${RESET}"
echo -e "${YELLOW}Press Ctrl+C to stop.${RESET}"
exec "$PYTHON_EXE" "$APP_FILE"
