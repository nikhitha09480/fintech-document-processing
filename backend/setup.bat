@echo off
echo ========================================
echo FinTech Document Processing Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

echo [1/4] Creating virtual environment...
python -m venv venv

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/4] Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo [4/4] Downloading spaCy language model...
python -m spacy download en_core_web_sm

echo.
echo ========================================
echo Setup complete!
echo ========================================
echo.
echo IMPORTANT: You need to install Tesseract OCR manually
echo Download from: https://github.com/UB-Mannheim/tesseract/wiki
echo.
echo After installing Tesseract, run the server with:
echo   venv\Scripts\activate
echo   python app.py
echo ========================================
pause
