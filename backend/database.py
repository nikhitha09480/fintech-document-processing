"""
Database Manager for storing processed documents
"""
import sqlite3
import json
from datetime import datetime
import os

class DatabaseManager:
    def __init__(self, db_path='fintech_data.db'):
        """Initialize database connection"""
        self.db_path = os.path.join(os.path.dirname(__file__), '..', db_path)
        self.init_database()
    
    def init_database(self):
        """Create tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                first_name TEXT,
                last_name TEXT,
                organization TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Documents table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                document_type TEXT,
                file_path TEXT,
                processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_email TEXT,
                ocr_confidence REAL,
                classification_confidence REAL,
                validation_score REAL,
                completeness REAL,
                extracted_data TEXT,
                raw_text TEXT,
                FOREIGN KEY (user_email) REFERENCES users(email)
            )
        ''')
        
        # Processing stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS processing_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                total_processed INTEGER DEFAULT 0,
                total_invoices INTEGER DEFAULT 0,
                total_bank_statements INTEGER DEFAULT 0,
                total_loan_forms INTEGER DEFAULT 0,
                total_kyc_documents INTEGER DEFAULT 0,
                average_confidence REAL DEFAULT 0,
                UNIQUE(date)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, email, first_name=None, last_name=None, organization=None):
        """Add or update user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (email, first_name, last_name, organization)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(email) DO UPDATE SET
                    first_name = excluded.first_name,
                    last_name = excluded.last_name,
                    organization = excluded.organization
            ''', (email, first_name, last_name, organization))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding user: {e}")
            return False
        finally:
            conn.close()
    
    def save_document(self, filename, document_type, file_path, user_email, 
                      ocr_confidence, classification_confidence, validation_score,
                      completeness, extracted_data, raw_text):
        """Save processed document to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Convert extracted_data dict to JSON string
            extracted_json = json.dumps(extracted_data)
            
            cursor.execute('''
                INSERT INTO documents 
                (filename, document_type, file_path, user_email, ocr_confidence,
                 classification_confidence, validation_score, completeness,
                 extracted_data, raw_text)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (filename, document_type, file_path, user_email, ocr_confidence,
                  classification_confidence, validation_score, completeness,
                  extracted_json, raw_text))
            
            doc_id = cursor.lastrowid
            
            # Update daily stats
            today = datetime.now().date()
            cursor.execute('''
                INSERT INTO processing_stats (date, total_processed)
                VALUES (?, 1)
                ON CONFLICT(date) DO UPDATE SET
                    total_processed = total_processed + 1
            ''', (today,))
            
            # Update document type count
            type_column = f"total_{document_type}s" if document_type != 'unknown' else None
            if type_column:
                cursor.execute(f'''
                    UPDATE processing_stats
                    SET {type_column} = {type_column} + 1
                    WHERE date = ?
                ''', (today,))
            
            conn.commit()
            return doc_id
        except Exception as e:
            print(f"Error saving document: {e}")
            return None
        finally:
            conn.close()
    
    def get_user_documents(self, user_email, limit=50):
        """Get documents for a specific user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, filename, document_type, processed_at, 
                   validation_score, extracted_data
            FROM documents
            WHERE user_email = ?
            ORDER BY processed_at DESC
            LIMIT ?
        ''', (user_email, limit))
        
        documents = []
        for row in cursor.fetchall():
            documents.append({
                'id': row[0],
                'filename': row[1],
                'document_type': row[2],
                'processed_at': row[3],
                'validation_score': row[4],
                'extracted_data': json.loads(row[5]) if row[5] else {}
            })
        
        conn.close()
        return documents
    
    def get_all_documents(self, limit=100):
        """Get all documents"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, filename, document_type, processed_at, 
                   validation_score, user_email
            FROM documents
            ORDER BY processed_at DESC
            LIMIT ?
        ''', (limit,))
        
        documents = []
        for row in cursor.fetchall():
            documents.append({
                'id': row[0],
                'filename': row[1],
                'document_type': row[2],
                'processed_at': row[3],
                'validation_score': row[4],
                'user_email': row[5]
            })
        
        conn.close()
        return documents
    
    def get_document_by_id(self, doc_id):
        """Get full document data by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT filename, document_type, processed_at, ocr_confidence,
                   classification_confidence, validation_score, completeness,
                   extracted_data, raw_text
            FROM documents
            WHERE id = ?
        ''', (doc_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'filename': row[0],
                'document_type': row[1],
                'processed_at': row[2],
                'ocr_confidence': row[3],
                'classification_confidence': row[4],
                'validation_score': row[5],
                'completeness': row[6],
                'extracted_data': json.loads(row[7]) if row[7] else {},
                'raw_text': row[8]
            }
        return None
    
    def get_analytics(self, days=30):
        """Get analytics data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total documents
        cursor.execute('SELECT COUNT(*) FROM documents')
        total_docs = cursor.fetchone()[0]
        
        # Documents by type
        cursor.execute('''
            SELECT document_type, COUNT(*) as count
            FROM documents
            GROUP BY document_type
        ''')
        docs_by_type = {row[0]: row[1] for row in cursor.fetchall()}
        
        # Average scores
        cursor.execute('''
            SELECT 
                AVG(ocr_confidence) as avg_ocr,
                AVG(classification_confidence) as avg_classification,
                AVG(validation_score) as avg_validation,
                AVG(completeness) as avg_completeness
            FROM documents
        ''')
        row = cursor.fetchone()
        avg_scores = {
            'ocr': round(row[0], 2) if row[0] else 0,
            'classification': round(row[1], 2) if row[1] else 0,
            'validation': round(row[2], 2) if row[2] else 0,
            'completeness': round(row[3], 2) if row[3] else 0
        }
        
        # Daily stats
        cursor.execute('''
            SELECT date, total_processed
            FROM processing_stats
            ORDER BY date DESC
            LIMIT ?
        ''', (days,))
        daily_stats = [{'date': row[0], 'count': row[1]} for row in cursor.fetchall()]
        
        # Total users
        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_documents': total_docs,
            'total_users': total_users,
            'documents_by_type': docs_by_type,
            'average_scores': avg_scores,
            'daily_stats': daily_stats
        }
    
    def export_to_csv(self, user_email=None):
        """Export documents to CSV format"""
        import csv
        import io
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if user_email:
            cursor.execute('''
                SELECT filename, document_type, processed_at, 
                       validation_score, extracted_data
                FROM documents
                WHERE user_email = ?
                ORDER BY processed_at DESC
            ''', (user_email,))
        else:
            cursor.execute('''
                SELECT filename, document_type, processed_at, 
                       validation_score, extracted_data
                FROM documents
                ORDER BY processed_at DESC
            ''')
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Filename', 'Document Type', 'Processed At', 
                        'Validation Score', 'Extracted Data'])
        
        # Write data
        for row in cursor.fetchall():
            writer.writerow([
                row[0], row[1], row[2], row[3],
                json.dumps(json.loads(row[4]) if row[4] else {})
            ])
        
        conn.close()
        return output.getvalue()
