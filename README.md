# 🏦 FinTech Intelligent Document Processing System

## 📌 Project Overview
An AI-powered document processing system that automates the extraction of financial data from documents like invoices, bank statements, and loan forms using OCR and NLP.

## ✨ Features
- ✅ **User Authentication** - Login/Register system with session management
- ✅ **Document Upload** - Drag-and-drop or browse (PDF/Images)
- ✅ **OCR Processing** - Tesseract-based text extraction with preprocessing
- ✅ **NLP Analysis** - spaCy-powered entity and data extraction
- ✅ **Auto Classification** - Identifies 6 document types automatically
- ✅ **Data Extraction** - Specialized extractors for each document type
- ✅ **Validation** - Comprehensive data validation with scoring
- ✅ **Database Integration** - SQLite for persistent storage
- ✅ **Analytics Dashboard** - Statistics and processing trends
- ✅ **Export Functionality** - Download as CSV or Excel
- ✅ **Batch Processing** - Upload multiple documents at once
- ✅ **History Tracking** - View all processed documents
- ✅ **Dark/Light Theme** - Beautiful UI with theme toggle
- ✅ **Responsive Design** - Works on all devices

## 🛠️ Technology Stack

### Backend
- **Python 3.8+**
- **Flask** - REST API
- **Tesseract OCR** - Text extraction
- **spaCy** - NLP processing
- **pytesseract** - OCR wrapper
- **pdf2image** - PDF processing
- **Pillow** - Image processing
- **pandas** - Data handling
- **SQLite/MongoDB** - Data storage

### Frontend
- **HTML5/CSS3/JavaScript**
- **Modern UI with animations**
- **Responsive design**

## 📁 Project Structure
```
fintech/
├── backend/
│   ├── app.py                    # Flask REST API
│   ├── ocr_engine.py             # OCR processing (Tesseract + OpenCV)
│   ├── nlp_processor.py          # NLP extraction (spaCy)
│   ├── document_classifier.py    # Document type classification
│   ├── data_extractor.py         # Specialized data extraction
│   ├── validator.py              # Data validation & scoring
│   ├── database.py               # SQLite database manager
│   ├── requirements.txt          # Python dependencies
│   ├── setup.bat                 # Windows setup script
│   └── setup.sh                  # Linux/Mac setup script
├── frontend/
│   ├── index.html                # Main application
│   ├── login.html                # Login page
│   ├── register.html             # Registration page
│   ├── css/
│   │   ├── style.css             # Main styles
│   │   └── auth.css              # Authentication styles
│   └── js/
│       ├── app.js                # Main application logic
│       └── auth.js               # Authentication logic
├── uploads/                      # Uploaded documents
├── processed/                    # Processed JSON files
├── fintech_data.db              # SQLite database
└── README.md
```

## 🚀 Installation & Setup

### Prerequisites
1. Python 3.8 or higher
2. Tesseract OCR installed on your system

### Installing Tesseract OCR
**Windows:**
```bash
# Download installer from: https://github.com/UB-Mannheim/tesseract/wiki
# Add Tesseract to PATH
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**Mac:**
```bash
brew install tesseract
```

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python app.py
```

### Frontend Setup
Simply open `frontend/index.html` in a browser or use:
```bash
cd frontend
python -m http.server 8000
```

## 📊 Domains Covered
1. **FinTech** - Financial document understanding
2. **AI** - Intelligent automation
3. **NLP** - Text understanding and extraction
4. **ML** - Document classification
5. **OCR** - Text extraction from images/PDFs
6. **Python** - Backend development
7. **Database** - Structured data storage

## 🔄 System Flow
```
User Authentication → Document Upload → OCR Processing → NLP Analysis → 
Classification → Data Extraction → Validation → Database Storage →
Structured Output (JSON/CSV/Excel)
```

## 🌐 API Endpoints

### Core Endpoints
- `GET /` - API status
- `GET /api/status` - Health check
- `POST /api/process` - Process single document
- `GET /api/history` - Get processing history
- `GET /api/document/<filename>` - Get specific document

### Analytics & Export
- `GET /api/analytics?days=30` - Get statistics and trends
- `GET /api/export/csv?user_email=<email>` - Export to CSV
- `GET /api/export/excel?user_email=<email>` - Export to Excel

### Batch Processing
- `POST /api/batch/process` - Process multiple documents

## 📊 Domains Covered
1. **FinTech** - Financial document understanding
2. **AI** - Intelligent automation
3. **NLP** - Text understanding and extraction
4. **ML** - Document classification
5. **OCR** - Text extraction from images/PDFs
6. **Python** - Backend development
7. **Database** - SQLite data persistence
8. **Web Development** - Modern frontend with authentication

## 🎯 Document Types Supported
1. **Invoices** - Invoice number, vendor, amounts, dates, tax info
2. **Bank Statements** - Account number, transactions, balances
3. **Loan Forms** - Borrower info, loan amount, terms
4. **KYC Documents** - Identity verification, PAN, Aadhar
5. **Cheques** - Payee, amount, date, bank details
6. **Pay Slips** - Employee info, salary breakdown

## 📈 Future Enhancements
- Multi-language support
- Advanced ML models for better accuracy
- Blockchain integration for document verification
- Real-time collaboration
- API integration with accounting software

## 👥 Authors
Nikhitha

## 📄 License
MIT License
