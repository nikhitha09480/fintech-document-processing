#!/bin/bash

echo "========================================"
echo "FinTech Document Processing Setup"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    exit 1
fi

echo "[1/4] Creating virtual environment..."
python3 -m venv venv

echo "[2/4] Activating virtual environment..."
source venv/bin/activate

echo "[3/4] Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "[4/4] Downloading spaCy language model..."
python -m spacy download en_core_web_sm

echo ""
echo "========================================"
echo "Setup complete!"
echo "========================================"
echo ""
echo "IMPORTANT: You need to install Tesseract OCR"
echo "  Ubuntu/Debian: sudo apt-get install tesseract-ocr"
echo "  macOS: brew install tesseract"
echo ""
echo "After installing Tesseract, run the server with:"
echo "  source venv/bin/activate"
echo "  python app.py"
echo "========================================"
