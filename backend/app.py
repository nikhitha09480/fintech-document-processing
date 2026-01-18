"""
Flask API for FinTech Document Processing System
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import json
from datetime import datetime
import traceback

# Import our modules
from ocr_engine import OCREngine
from nlp_processor import NLPProcessor
from document_classifier import DocumentClassifier
from data_extractor import DataExtractor
from validator import DataValidator
from database import DatabaseManager

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'uploads')
PROCESSED_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'processed')
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_FOLDER'] = PROCESSED_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create directories if they don't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

# Initialize processors
ocr_engine = OCREngine()
nlp_processor = NLPProcessor()
document_classifier = DocumentClassifier()
db_manager = DatabaseManager()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """API status endpoint"""
    return jsonify({
        'status': 'running',
        'message': 'FinTech Document Processing API',
        'version': '1.0.0',
        'endpoints': {
            'process': '/api/process',
            'status': '/api/status',
            'history': '/api/history'
        }
    })

@app.route('/api/status', methods=['GET'])
def status():
    """Check API and system status"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'upload_folder': app.config['UPLOAD_FOLDER'],
        'processed_folder': app.config['PROCESSED_FOLDER']
    })

@app.route('/api/process', methods=['POST'])
def process_document():
    """
    Main endpoint to process uploaded documents
    
    Accepts: multipart/form-data with 'file' field
    Returns: JSON with processed data
    """
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No file uploaded'
            }), 400
        
        file = request.files['file']
        
        # Check if filename is empty
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        # Check if file type is allowed
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'File type not allowed. Allowed types: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Step 1: OCR Processing
        print(f"Processing file: {unique_filename}")
        ocr_result = ocr_engine.process_document(filepath)
        
        if not ocr_result.get('success'):
            return jsonify({
                'success': False,
                'error': f"OCR failed: {ocr_result.get('error', 'Unknown error')}",
                'stage': 'OCR'
            }), 500
        
        extracted_text = ocr_result.get('text', '')
        
        if not extracted_text or len(extracted_text) < 10:
            return jsonify({
                'success': False,
                'error': 'Insufficient text extracted from document',
                'stage': 'OCR'
            }), 400
        
        # Step 2: Document Classification
        classification = document_classifier.classify(extracted_text)
        document_type = classification['document_type']
        
        # Step 3: NLP Processing
        nlp_data = nlp_processor.process_document(extracted_text)
        
        # Step 4: Data Extraction
        data_extractor = DataExtractor(nlp_data, document_type)
        extracted_data = data_extractor.extract()
        
        # Step 5: Validation
        validator = DataValidator(extracted_data, document_type)
        validation_result = validator.validate()
        
        # Prepare response
        response_data = {
            'success': True,
            'filename': unique_filename,
            'timestamp': timestamp,
            'processing_stages': {
                'ocr': {
                    'confidence': ocr_result.get('confidence', 0),
                    'word_count': ocr_result.get('word_count', 0),
                    'file_type': ocr_result.get('file_type', '')
                },
                'classification': classification,
                'nlp': {
                    'entities_found': sum(len(v) for v in nlp_data['entities'].values()),
                    'amounts_found': len(nlp_data['amounts']),
                    'dates_found': len(nlp_data['dates'])
                },
                'validation': validation_result
            },
            'extracted_data': extracted_data,
            'raw_text': extracted_text[:500] + '...' if len(extracted_text) > 500 else extracted_text  # Truncate for response
        }
        
        # Save processed data to JSON
        processed_filename = f"processed_{timestamp}_{filename}.json"
        processed_filepath = os.path.join(app.config['PROCESSED_FOLDER'], processed_filename)
        
        with open(processed_filepath, 'w') as f:
            json.dump(response_data, f, indent=2)
        
        # Save to database
        user_email = request.form.get('user_email', 'guest@fintech.ai')
        db_manager.save_document(
            filename=unique_filename,
            document_type=document_type,
            file_path=filepath,
            user_email=user_email,
            ocr_confidence=ocr_result.get('confidence', 0),
            classification_confidence=classification['confidence'],
            validation_score=validation_result['validation_score'],
            completeness=validation_result['completeness'],
            extracted_data=extracted_data,
            raw_text=extracted_text
        )
        
        return jsonify(response_data)
    
    except Exception as e:
        print(f"Error processing document: {str(e)}")
        print(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}',
            'stage': 'Processing'
        }), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """
    Get processing history (list of processed files)
    """
    try:
        processed_files = []
        
        if os.path.exists(app.config['PROCESSED_FOLDER']):
            for filename in os.listdir(app.config['PROCESSED_FOLDER']):
                if filename.endswith('.json'):
                    filepath = os.path.join(app.config['PROCESSED_FOLDER'], filename)
                    
                    try:
                        with open(filepath, 'r') as f:
                            data = json.load(f)
                            processed_files.append({
                                'filename': data.get('filename', filename),
                                'timestamp': data.get('timestamp', ''),
                                'document_type': data.get('processing_stages', {}).get('classification', {}).get('document_type', 'unknown'),
                                'validation_score': data.get('processing_stages', {}).get('validation', {}).get('validation_score', 0)
                            })
                    except:
                        continue
        
        # Sort by timestamp (newest first)
        processed_files.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        return jsonify({
            'success': True,
            'count': len(processed_files),
            'files': processed_files
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/document/<filename>', methods=['GET'])
def get_document(filename):
    """
    Get processed document data by filename
    """
    try:
        filepath = os.path.join(app.config['PROCESSED_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({
                'success': False,
                'error': 'Document not found'
            }), 404
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        return jsonify(data)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """
    Get analytics and statistics
    """
    try:
        days = request.args.get('days', 30, type=int)
        analytics = db_manager.get_analytics(days=days)
        
        return jsonify({
            'success': True,
            'analytics': analytics
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export/csv', methods=['GET'])
def export_csv():
    """
    Export documents to CSV
    """
    try:
        user_email = request.args.get('user_email')
        csv_data = db_manager.export_to_csv(user_email=user_email)
        
        from flask import Response
        return Response(
            csv_data,
            mimetype='text/csv',
            headers={'Content-Disposition': 'attachment;filename=documents_export.csv'}
        )
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/export/excel', methods=['GET'])
def export_excel():
    """
    Export documents to Excel
    """
    try:
        from openpyxl import Workbook
        from flask import send_file
        import io
        
        user_email = request.args.get('user_email')
        documents = db_manager.get_user_documents(user_email) if user_email else db_manager.get_all_documents()
        
        # Create workbook
        wb = Workbook()
        ws = wb.active
        ws.title = "Documents"
        
        # Headers
        headers = ['ID', 'Filename', 'Document Type', 'Processed At', 'Validation Score']
        ws.append(headers)
        
        # Data
        for doc in documents:
            ws.append([
                doc['id'],
                doc['filename'],
                doc['document_type'],
                doc['processed_at'],
                doc['validation_score']
            ])
        
        # Save to bytes
        excel_file = io.BytesIO()
        wb.save(excel_file)
        excel_file.seek(0)
        
        return send_file(
            excel_file,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='documents_export.xlsx'
        )
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/batch/process', methods=['POST'])
def batch_process():
    """
    Process multiple documents at once
    """
    try:
        if 'files' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No files uploaded'
            }), 400
        
        files = request.files.getlist('files')
        results = []
        
        for file in files:
            if file and allowed_file(file.filename):
                # Process each file (simplified version)
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                unique_filename = f"{timestamp}_{filename}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                file.save(filepath)
                
                results.append({
                    'filename': filename,
                    'status': 'queued',
                    'message': 'File uploaded successfully'
                })
        
        return jsonify({
            'success': True,
            'total_files': len(files),
            'processed': len(results),
            'results': results
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🏦 FinTech Document Processing API")
    print("=" * 60)
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Processed folder: {PROCESSED_FOLDER}")
    print("Server starting on http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
