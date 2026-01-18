"""
Data Validator - Validates extracted data for completeness and accuracy
"""
import re
from datetime import datetime

class DataValidator:
    def __init__(self, extracted_data, document_type):
        """
        Initialize validator
        
        Args:
            extracted_data: Extracted data dictionary
            document_type: Type of document
        """
        self.data = extracted_data
        self.doc_type = document_type
        self.errors = []
        self.warnings = []
        self.validation_score = 0
    
    def validate(self):
        """
        Validate extracted data
        
        Returns:
            Validation result with errors, warnings, and score
        """
        validators = {
            'invoice': self._validate_invoice,
            'bank_statement': self._validate_bank_statement,
            'loan_form': self._validate_loan,
            'kyc_document': self._validate_kyc,
            'cheque': self._validate_cheque,
            'pay_slip': self._validate_payslip
        }
        
        validator = validators.get(self.doc_type, self._validate_generic)
        validator()
        
        # Calculate validation score (0-100)
        total_checks = len(self.errors) + len(self.warnings) + int(self.validation_score)
        if total_checks == 0:
            score = 0
        else:
            # Higher score = better (fewer errors/warnings)
            score = max(0, 100 - (len(self.errors) * 15) - (len(self.warnings) * 5))
        
        return {
            'is_valid': len(self.errors) == 0,
            'validation_score': score,
            'errors': self.errors,
            'warnings': self.warnings,
            'completeness': self._calculate_completeness()
        }
    
    def _validate_invoice(self):
        """Validate invoice data"""
        # Required fields
        if not self.data.get('vendor_name'):
            self.errors.append("Missing vendor name")
        
        if not self.data.get('total_amount'):
            self.errors.append("Missing total amount")
        else:
            if not self._is_valid_amount(self.data['total_amount']):
                self.errors.append("Invalid total amount format")
        
        if not self.data.get('date'):
            self.warnings.append("Missing invoice date")
        
        # Optional but recommended
        if not self.data.get('invoice_number'):
            self.warnings.append("Missing invoice number")
        
        if not self.data.get('customer_name'):
            self.warnings.append("Missing customer name")
        
        # Validate format
        if self.data.get('pan'):
            if not self._is_valid_pan(self.data['pan']):
                self.errors.append("Invalid PAN format")
        
        if self.data.get('email'):
            if not self._is_valid_email(self.data['email']):
                self.errors.append("Invalid email format")
    
    def _validate_bank_statement(self):
        """Validate bank statement data"""
        if not self.data.get('account_number'):
            self.errors.append("Missing account number")
        else:
            if not self._is_valid_account_number(self.data['account_number']):
                self.errors.append("Invalid account number format")
        
        if not self.data.get('account_holder'):
            self.errors.append("Missing account holder name")
        
        if not self.data.get('bank_name'):
            self.warnings.append("Missing bank name")
        
        if not self.data.get('dates') or len(self.data['dates']) == 0:
            self.warnings.append("Missing transaction dates")
    
    def _validate_loan(self):
        """Validate loan document data"""
        if not self.data.get('borrower_name'):
            self.errors.append("Missing borrower name")
        
        if not self.data.get('loan_amount'):
            self.errors.append("Missing loan amount")
        else:
            if not self._is_valid_amount(self.data['loan_amount']):
                self.errors.append("Invalid loan amount format")
        
        if not self.data.get('lender_name'):
            self.warnings.append("Missing lender name")
        
        if self.data.get('pan'):
            if not self._is_valid_pan(self.data['pan']):
                self.errors.append("Invalid PAN format")
    
    def _validate_kyc(self):
        """Validate KYC document data"""
        if not self.data.get('name'):
            self.errors.append("Missing name")
        
        if not self.data.get('pan') and not self.data.get('account_number'):
            self.errors.append("Missing identification (PAN or Account number)")
        
        if self.data.get('pan'):
            if not self._is_valid_pan(self.data['pan']):
                self.errors.append("Invalid PAN format")
        
        if not self.data.get('address'):
            self.warnings.append("Missing address")
        
        if self.data.get('email'):
            if not self._is_valid_email(self.data['email']):
                self.errors.append("Invalid email format")
        
        if self.data.get('phone'):
            if not self._is_valid_phone(self.data['phone']):
                self.warnings.append("Invalid phone number format")
    
    def _validate_cheque(self):
        """Validate cheque data"""
        if not self.data.get('payee'):
            self.errors.append("Missing payee name")
        
        if not self.data.get('amount'):
            self.errors.append("Missing amount")
        else:
            if not self._is_valid_amount(self.data['amount']):
                self.errors.append("Invalid amount format")
        
        if not self.data.get('date'):
            self.errors.append("Missing cheque date")
    
    def _validate_payslip(self):
        """Validate pay slip data"""
        if not self.data.get('employee_name'):
            self.errors.append("Missing employee name")
        
        if not self.data.get('net_salary'):
            self.errors.append("Missing net salary")
        else:
            if not self._is_valid_amount(self.data['net_salary']):
                self.errors.append("Invalid salary amount format")
        
        if not self.data.get('employer_name'):
            self.warnings.append("Missing employer name")
        
        if not self.data.get('month') and not self.data.get('dates'):
            self.warnings.append("Missing month/date information")
    
    def _validate_generic(self):
        """Validate generic document"""
        if not self.data.get('names') and not self.data.get('organizations'):
            self.warnings.append("No names or organizations found")
        
        if not self.data.get('dates'):
            self.warnings.append("No dates found")
        
        if not self.data.get('amounts'):
            self.warnings.append("No amounts found")
    
    # Validation helper methods
    def _is_valid_amount(self, amount):
        """Check if amount is valid number"""
        if not amount:
            return False
        try:
            float(str(amount).replace(',', ''))
            return True
        except:
            return False
    
    def _is_valid_pan(self, pan):
        """Validate PAN number format (ABCDE1234F)"""
        if not pan:
            return False
        pattern = r'^[A-Z]{5}\d{4}[A-Z]$'
        return bool(re.match(pattern, pan))
    
    def _is_valid_email(self, email):
        """Validate email format"""
        if not email:
            return False
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    def _is_valid_phone(self, phone):
        """Validate phone number (basic check)"""
        if not phone:
            return False
        # Remove spaces, dashes, parentheses
        cleaned = re.sub(r'[\s\-\(\)]', '', phone)
        # Check if 10-13 digits
        return cleaned.isdigit() and 10 <= len(cleaned) <= 13
    
    def _is_valid_account_number(self, account_number):
        """Validate account number (9-18 digits)"""
        if not account_number:
            return False
        cleaned = re.sub(r'[\s\-]', '', str(account_number))
        return cleaned.isdigit() and 9 <= len(cleaned) <= 18
    
    def _calculate_completeness(self):
        """
        Calculate data completeness percentage
        
        Returns:
            Completeness score (0-100)
        """
        # Count non-null fields
        total_fields = len(self.data)
        filled_fields = sum(1 for v in self.data.values() if v)
        
        if total_fields == 0:
            return 0
        
        return round((filled_fields / total_fields) * 100, 2)
