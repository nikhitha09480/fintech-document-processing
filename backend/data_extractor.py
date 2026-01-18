"""
Data Extractor - Extracts structured data based on document type
"""
import re
from datetime import datetime

class DataExtractor:
    def __init__(self, nlp_data, document_type):
        """
        Initialize data extractor
        
        Args:
            nlp_data: Processed NLP data
            document_type: Type of document
        """
        self.nlp_data = nlp_data
        self.document_type = document_type
    
    def extract_invoice_data(self):
        """Extract data from invoice"""
        data = {
            'document_type': 'invoice',
            'invoice_number': self._extract_invoice_number(),
            'vendor_name': self._get_first_or_none(self.nlp_data['entities']['organizations']),
            'customer_name': self._get_first_or_none(self.nlp_data['entities']['persons']),
            'date': self._get_first_or_none(self.nlp_data['dates']),
            'amounts': self.nlp_data['amounts'],
            'total_amount': self._get_largest_amount(self.nlp_data['amounts']),
            'tax_number': self._get_first_or_none(self.nlp_data['gstin']),
            'pan': self._get_first_or_none(self.nlp_data['pan_numbers']),
            'email': self._get_first_or_none(self.nlp_data['emails']),
            'phone': self._get_first_or_none(self.nlp_data['phone_numbers'])
        }
        return data
    
    def extract_bank_statement_data(self):
        """Extract data from bank statement"""
        data = {
            'document_type': 'bank_statement',
            'account_number': self._get_first_or_none(self.nlp_data['account_numbers']),
            'account_holder': self._get_first_or_none(self.nlp_data['entities']['persons']),
            'bank_name': self._get_first_or_none(self.nlp_data['entities']['organizations']),
            'statement_period': self._extract_period(),
            'dates': self.nlp_data['dates'],
            'amounts': self.nlp_data['amounts'],
            'opening_balance': None,  # Requires more context
            'closing_balance': None,  # Requires more context
            'email': self._get_first_or_none(self.nlp_data['emails']),
            'phone': self._get_first_or_none(self.nlp_data['phone_numbers'])
        }
        return data
    
    def extract_loan_data(self):
        """Extract data from loan document"""
        data = {
            'document_type': 'loan_form',
            'borrower_name': self._get_first_or_none(self.nlp_data['entities']['persons']),
            'lender_name': self._get_first_or_none(self.nlp_data['entities']['organizations']),
            'loan_amount': self._get_largest_amount(self.nlp_data['amounts']),
            'all_amounts': self.nlp_data['amounts'],
            'dates': self.nlp_data['dates'],
            'account_number': self._get_first_or_none(self.nlp_data['account_numbers']),
            'pan': self._get_first_or_none(self.nlp_data['pan_numbers']),
            'email': self._get_first_or_none(self.nlp_data['emails']),
            'phone': self._get_first_or_none(self.nlp_data['phone_numbers'])
        }
        return data
    
    def extract_kyc_data(self):
        """Extract data from KYC document"""
        data = {
            'document_type': 'kyc_document',
            'name': self._get_first_or_none(self.nlp_data['entities']['persons']),
            'address': self._get_first_or_none(self.nlp_data['entities']['locations']),
            'dates': self.nlp_data['dates'],
            'pan': self._get_first_or_none(self.nlp_data['pan_numbers']),
            'email': self._get_first_or_none(self.nlp_data['emails']),
            'phone': self._get_first_or_none(self.nlp_data['phone_numbers']),
            'account_number': self._get_first_or_none(self.nlp_data['account_numbers'])
        }
        return data
    
    def extract_cheque_data(self):
        """Extract data from cheque"""
        data = {
            'document_type': 'cheque',
            'payee': self._get_first_or_none(self.nlp_data['entities']['persons']),
            'date': self._get_first_or_none(self.nlp_data['dates']),
            'amount': self._get_first_or_none(self.nlp_data['amounts']),
            'bank_name': self._get_first_or_none(self.nlp_data['entities']['organizations']),
            'account_number': self._get_first_or_none(self.nlp_data['account_numbers'])
        }
        return data
    
    def extract_payslip_data(self):
        """Extract data from pay slip"""
        data = {
            'document_type': 'pay_slip',
            'employee_name': self._get_first_or_none(self.nlp_data['entities']['persons']),
            'employer_name': self._get_first_or_none(self.nlp_data['entities']['organizations']),
            'amounts': self.nlp_data['amounts'],
            'net_salary': self._get_largest_amount(self.nlp_data['amounts']),
            'dates': self.nlp_data['dates'],
            'month': self._extract_month(),
            'pan': self._get_first_or_none(self.nlp_data['pan_numbers']),
            'email': self._get_first_or_none(self.nlp_data['emails'])
        }
        return data
    
    def extract(self):
        """
        Extract data based on document type
        
        Returns:
            Structured data dictionary
        """
        extractors = {
            'invoice': self.extract_invoice_data,
            'bank_statement': self.extract_bank_statement_data,
            'loan_form': self.extract_loan_data,
            'kyc_document': self.extract_kyc_data,
            'cheque': self.extract_cheque_data,
            'pay_slip': self.extract_payslip_data
        }
        
        extractor = extractors.get(self.document_type, self.extract_generic_data)
        return extractor()
    
    def extract_generic_data(self):
        """Extract generic data for unknown document types"""
        return {
            'document_type': 'unknown',
            'names': self.nlp_data['entities']['persons'],
            'organizations': self.nlp_data['entities']['organizations'],
            'dates': self.nlp_data['dates'],
            'amounts': self.nlp_data['amounts'],
            'account_numbers': self.nlp_data['account_numbers'],
            'emails': self.nlp_data['emails'],
            'phone_numbers': self.nlp_data['phone_numbers'],
            'pan_numbers': self.nlp_data['pan_numbers'],
            'gstin': self.nlp_data['gstin']
        }
    
    # Helper methods
    def _get_first_or_none(self, items):
        """Get first item from list or None"""
        return items[0] if items and len(items) > 0 else None
    
    def _get_largest_amount(self, amounts):
        """Get largest amount from list"""
        if not amounts:
            return None
        
        try:
            numeric_amounts = [float(amt.replace(',', '')) for amt in amounts if amt]
            return str(max(numeric_amounts)) if numeric_amounts else None
        except:
            return self._get_first_or_none(amounts)
    
    def _extract_invoice_number(self):
        """Extract invoice number patterns"""
        keywords = self.nlp_data.get('keywords', [])
        
        # Look for patterns like INV-001, Invoice#123, etc.
        patterns = [
            r'INV-?\d+',
            r'Invoice\s*#?\s*\d+',
            r'Bill\s*#?\s*\d+',
            r'\b[A-Z]{2,4}-?\d{3,}\b'
        ]
        
        # Search in keywords or return None
        for keyword in keywords:
            for pattern in patterns:
                match = re.search(pattern, keyword, re.IGNORECASE)
                if match:
                    return match.group()
        
        return None
    
    def _extract_period(self):
        """Extract statement period from dates"""
        dates = self.nlp_data['dates']
        if len(dates) >= 2:
            return f"{dates[0]} to {dates[-1]}"
        elif len(dates) == 1:
            return dates[0]
        return None
    
    def _extract_month(self):
        """Extract month from dates"""
        dates = self.nlp_data['dates']
        if dates:
            # Try to parse month from first date
            for date in dates:
                months = ['january', 'february', 'march', 'april', 'may', 'june',
                         'july', 'august', 'september', 'october', 'november', 'december']
                for month in months:
                    if month in date.lower():
                        return month.capitalize()
        return None
