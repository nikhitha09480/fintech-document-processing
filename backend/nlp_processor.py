"""
NLP Processor for extracting entities and analyzing text
"""
import spacy
import re
from datetime import datetime
import pandas as pd

class NLPProcessor:
    def __init__(self):
        """Initialize NLP processor with spaCy model"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except:
            print("Downloading spaCy model...")
            import os
            os.system("python -m spacy download en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
    
    def extract_entities(self, text):
        """
        Extract named entities from text
        """
        doc = self.nlp(text)
        
        entities = {
            'persons': [],
            'organizations': [],
            'dates': [],
            'money': [],
            'locations': []
        }
        
        for ent in doc.ents:
            if ent.label_ == 'PERSON':
                entities['persons'].append(ent.text)
            elif ent.label_ == 'ORG':
                entities['organizations'].append(ent.text)
            elif ent.label_ == 'DATE':
                entities['dates'].append(ent.text)
            elif ent.label_ == 'MONEY':
                entities['money'].append(ent.text)
            elif ent.label_ in ['GPE', 'LOC']:
                entities['locations'].append(ent.text)
        
        return entities
    
    def extract_amounts(self, text):
        """
        Extract monetary amounts from text
        """
        # Pattern for currency amounts
        patterns = [
            r'\$\s*[\d,]+\.?\d*',  # $1,234.56
            r'USD\s*[\d,]+\.?\d*',  # USD 1234.56
            r'INR\s*[\d,]+\.?\d*',  # INR 1234.56
            r'Rs\.?\s*[\d,]+\.?\d*',  # Rs. 1234.56
            r'₹\s*[\d,]+\.?\d*',  # ₹1234.56
            r'[\d,]+\.?\d*\s*(?:dollars|USD|INR|rupees)',  # 1234.56 dollars
        ]
        
        amounts = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            amounts.extend(matches)
        
        # Clean and normalize amounts
        cleaned_amounts = []
        for amount in amounts:
            # Remove currency symbols and text
            num = re.sub(r'[^\d,.]', '', amount)
            if num:
                cleaned_amounts.append(num.replace(',', ''))
        
        return list(set(cleaned_amounts))  # Remove duplicates
    
    def extract_dates(self, text):
        """
        Extract dates from text
        """
        date_patterns = [
            r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}',  # DD-MM-YYYY or MM/DD/YYYY
            r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',  # YYYY-MM-DD
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}',  # DD Month YYYY
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{2,4}',  # Month DD, YYYY
        ]
        
        dates = []
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        
        return list(set(dates))
    
    def extract_account_numbers(self, text):
        """
        Extract account numbers (various formats)
        """
        patterns = [
            r'\b\d{9,18}\b',  # Account numbers (9-18 digits)
            r'A/C\s*(?:No\.?|Number)?\s*:?\s*(\d{9,18})',  # A/C No: 123456789
            r'Account\s*(?:No\.?|Number)?\s*:?\s*(\d{9,18})',  # Account Number: 123456789
        ]
        
        account_numbers = []
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            account_numbers.extend(matches)
        
        return list(set(account_numbers))
    
    def extract_emails(self, text):
        """
        Extract email addresses
        """
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.findall(pattern, text)
    
    def extract_phone_numbers(self, text):
        """
        Extract phone numbers (international format)
        """
        patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}',
            r'\b\d{10}\b',  # 10-digit numbers
        ]
        
        phones = []
        for pattern in patterns:
            matches = re.findall(pattern, text)
            phones.extend(matches)
        
        return list(set(phones))
    
    def extract_pan_numbers(self, text):
        """
        Extract PAN numbers (Indian format: ABCDE1234F)
        """
        pattern = r'\b[A-Z]{5}\d{4}[A-Z]\b'
        return re.findall(pattern, text)
    
    def extract_gstin(self, text):
        """
        Extract GSTIN numbers (Indian tax format)
        """
        pattern = r'\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}\b'
        return re.findall(pattern, text)
    
    def process_document(self, text):
        """
        Process document and extract all relevant information
        """
        entities = self.extract_entities(text)
        
        result = {
            'entities': entities,
            'amounts': self.extract_amounts(text),
            'dates': self.extract_dates(text),
            'account_numbers': self.extract_account_numbers(text),
            'emails': self.extract_emails(text),
            'phone_numbers': self.extract_phone_numbers(text),
            'pan_numbers': self.extract_pan_numbers(text),
            'gstin': self.extract_gstin(text),
            'keywords': self.extract_keywords(text)
        }
        
        return result
    
    def extract_keywords(self, text, top_n=10):
        """
        Extract important keywords from text
        """
        doc = self.nlp(text.lower())
        
        # Get important words (nouns, proper nouns, verbs)
        keywords = []
        for token in doc:
            if token.pos_ in ['NOUN', 'PROPN', 'VERB'] and not token.is_stop and len(token.text) > 3:
                keywords.append(token.text)
        
        # Count frequency
        from collections import Counter
        keyword_freq = Counter(keywords)
        
        return [word for word, freq in keyword_freq.most_common(top_n)]
