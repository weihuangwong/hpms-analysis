#!/bin/bash
#
# HPMS ETL Pipeline - Setup Script
# Installs Python dependencies required for the ETL pipeline and web app.
#

set -e

echo "=============================================="
echo "HPMS ETL Pipeline - Setup"
echo "=============================================="
echo

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is required but not found."
    echo "Please install Python 3.8 or later."
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1)
echo "Found: $PYTHON_VERSION"

# Check for pip
if ! command -v pip3 &> /dev/null && ! python3 -m pip --version &> /dev/null; then
    echo "ERROR: pip is required but not found."
    echo "Please install pip: https://pip.pypa.io/en/stable/installation/"
    exit 1
fi

echo
echo "Installing dependencies from requirements.txt..."
echo

# Determine pip command
if command -v pip3 &> /dev/null; then
    PIP_CMD="pip3"
else
    PIP_CMD="python3 -m pip"
fi

# Install dependencies
$PIP_CMD install -r requirements.txt

echo
echo "=============================================="
echo "Setup complete!"
echo "=============================================="
echo
echo "Next steps:"
echo "  1. Download HPMS2023.gdb and extract to data/HPMS2023.gdb/"
echo "  2. Run the ETL: python code/06_run_etl.py"
echo "  3. Validate output: python code/07_validate_output.py"
echo
