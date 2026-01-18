"""
Document Classifier to identify document types
"""
import re

class DocumentClassifier:
    def __init__(self):
        """Initialize classifier with keywords for each document type"""
        self.document_keywords = {
            'invoice': [
                'invoice', 'bill', 'receipt', 'tax invoice', 'commercial invoice',
                'proforma invoice', 'purchase order', 'sales invoice', 'gst', 'vat',
                'subtotal', 'total amount', 'amount due', 'payment terms', 'due date'
            ],
            'bank_statement': [
                'bank statement', 'account statement', 'transaction history',
                'opening balance', 'closing balance', 'debit', 'credit',
                'account number', 'ifsc', 'bank', 'branch', 'statement period',
                'transactions', 'deposits', 'withdrawals'
            ],
            'loan_form': [
                'loan application', 'loan agreement', 'borrower', 'lender',
                'principal amount', 'interest rate', 'emi', 'tenure', 'loan',
                'repayment', 'collateral', 'guarantor', 'disbursement'
            ],
            'kyc_document': [
                'kyc', 'know your customer', 'identity proof', 'address proof',
                'pan card', 'aadhar', 'passport', 'driving license', 'voter id',
                'utility bill', 'verification', 'customer verification'
            ],
            'cheque': [
                'cheque', 'check', 'pay to the order of', 'micr', 'payee',
                'date', 'amount in words', 'authorized signatory', 'bearer'
            ],
            'pay_slip': [
                'salary slip', 'pay slip', 'payslip', 'earnings', 'deductions',
                'gross salary', 'net salary', 'employee id', 'employer',
                'pf', 'provident fund', 'esi', 'tds', 'month'
            ]
        }
    
    def classify(self, text):
        """
        Classify document based on text content
        Returns: (document_type, confidence_score, matched_keywords)
        """
        text_lower = text.lower()
        
        scores = {}
        matched_keywords = {}
        
        for doc_type, keywords in self.document_keywords.items():
            score = 0
            matches = []
            
            for keyword in keywords:
                # Count occurrences of each keyword
                count = len(re.findall(r'\b' + re.escape(keyword) + r'\b', text_lower))
                if count > 0:
                    score += count
                    matches.append(keyword)
            
            scores[doc_type] = score
            matched_keywords[doc_type] = matches
        
        # Get document type with highest score
        if not scores or max(scores.values()) == 0:
            return {
                'document_type': 'unknown',
                'confidence': 0.0,
                'matched_keywords': [],
                'all_scores': scores
            }
        
        best_type = max(scores, key=scores.get)
        best_score = scores[best_type]
        
        # Calculate confidence (0-100)
        max_possible = len(self.document_keywords[best_type])
        confidence = min(100, (best_score / max_possible) * 100)
        
        return {
            'document_type': best_type,
            'confidence': round(confidence, 2),
            'matched_keywords': matched_keywords[best_type],
            'all_scores': scores
        }
    
    def get_extraction_template(self, document_type):
        """
        Get extraction template based on document type
        """
        templates = {
            'invoice': {
                'required_fields': ['invoice_number', 'date', 'total_amount', 'vendor_name'],
                'optional_fields': ['tax', 'subtotal', 'due_date', 'items', 'customer_name']
            },
            'bank_statement': {
                'required_fields': ['account_number', 'statement_period', 'opening_balance', 'closing_balance'],
                'optional_fields': ['transactions', 'bank_name', 'branch', 'ifsc']
            },
            'loan_form': {
                'required_fields': ['borrower_name', 'loan_amount', 'interest_rate', 'tenure'],
                'optional_fields': ['loan_type', 'emi', 'guarantor', 'collateral']
            },
            'kyc_document': {
                'required_fields': ['name', 'document_type', 'document_number'],
                'optional_fields': ['address', 'dob', 'phone', 'email']
            },
            'cheque': {
                'required_fields': ['date', 'payee', 'amount'],
                'optional_fields': ['cheque_number', 'bank_name', 'micr', 'ifsc']
            },
            'pay_slip': {
                'required_fields': ['employee_name', 'employee_id', 'month', 'net_salary'],
                'optional_fields': ['gross_salary', 'deductions', 'employer_name']
            },
            'unknown': {
                'required_fields': ['date', 'amount', 'name'],
                'optional_fields': []
            }
        }
        
        return templates.get(document_type, templates['unknown'])
