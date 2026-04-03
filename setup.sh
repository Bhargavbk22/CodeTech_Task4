#!/bin/bash
# Quick start script for Linux/Mac

echo ""
echo "=========================================="
echo "  Recommendation Engine - Quick Start"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed"
    echo "Please install Python 3.8+ first"
    exit 1
fi

echo "[1/4] Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to create virtual environment"
        exit 1
    fi
    echo "[OK] Virtual environment created"
else
    echo "[OK] Virtual environment already exists"
fi

echo ""
echo "[2/4] Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to activate virtual environment"
    exit 1
fi
echo "[OK] Virtual environment activated"

echo ""
echo "[3/4] Installing dependencies..."
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "[ERROR] Failed to install dependencies"
    exit 1
fi
echo "[OK] Dependencies installed"

echo ""
echo "[4/4] Training ML models..."
python train.py
if [ $? -ne 0 ]; then
    echo "[WARNING] Model training had issues"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
fi

echo ""
echo "=========================================="
echo "  Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Run the server:"
echo "     uvicorn app.main:app --reload"
echo ""
echo "  2. Access API:"
echo "     - Swagger UI: http://localhost:8000/docs"
echo "     - API: http://localhost:8000/api/v1/"
echo ""
echo "  3. Test endpoints:"
echo "     curl http://localhost:8000/api/v1/health"
echo "     curl 'http://localhost:8000/api/v1/recommend/1'"
echo ""
echo "=========================================="
echo ""
