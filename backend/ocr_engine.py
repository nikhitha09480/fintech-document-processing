"""
OCR Engine for extracting text from images and PDFs
"""
import pytesseract
from PIL import Image
import cv2
import numpy as np
import os
from pdf2image import convert_from_path
import platform

class OCREngine:
    def __init__(self):
        """Initialize OCR engine with Tesseract configuration"""
        # Set Tesseract path for Windows (adjust if needed)
        if platform.system() == 'Windows':
            # Common Tesseract installation paths on Windows
            possible_paths = [
                r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
                r'C:\Users\{}\AppData\Local\Programs\Tesseract-OCR\tesseract.exe'.format(os.getenv('USERNAME'))
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    pytesseract.pytesseract.tesseract_cmd = path
                    break
        
        # Tesseract configuration for better accuracy
        self.config = r'--oem 3 --psm 6'  # OCR Engine Mode 3, Page Segmentation Mode 6
    
    def preprocess_image(self, image_path):
        """
        Preprocess image for better OCR accuracy
        
        Args:
            image_path: Path to image file
            
        Returns:
            Preprocessed image (numpy array)
        """
        # Read image
        img = cv2.imread(image_path)
        
        if img is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Noise removal
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Thresholding (binary image)
        _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Dilation and erosion to remove noise
        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.dilate(thresh, kernel, iterations=1)
        processed = cv2.erode(processed, kernel, iterations=1)
        
        return processed
    
    def extract_text_from_image(self, image_path):
        """
        Extract text from image file
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary with extracted text and confidence
        """
        try:
            # Preprocess image
            processed_img = self.preprocess_image(image_path)
            
            # Extract text with confidence data
            data = pytesseract.image_to_data(processed_img, config=self.config, output_type=pytesseract.Output.DICT)
            
            # Extract text
            text = pytesseract.image_to_string(processed_img, config=self.config)
            
            # Calculate average confidence
            confidences = [int(conf) for conf in data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            return {
                'success': True,
                'text': text,
                'confidence': round(avg_confidence, 2),
                'word_count': len(text.split()),
                'file_type': 'image'
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'text': '',
                'confidence': 0
            }
    
    def extract_text_from_pdf(self, pdf_path):
        """
        Extract text from PDF file
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary with extracted text and confidence
        """
        try:
            # Convert PDF to images
            images = convert_from_path(pdf_path, dpi=300)
            
            all_text = []
            all_confidences = []
            
            # Process each page
            for i, image in enumerate(images):
                # Save temporary image
                temp_image_path = f"temp_page_{i}.png"
                image.save(temp_image_path, 'PNG')
                
                # Extract text from image
                result = self.extract_text_from_image(temp_image_path)
                
                if result['success']:
                    all_text.append(result['text'])
                    all_confidences.append(result['confidence'])
                
                # Clean up temp file
                if os.path.exists(temp_image_path):
                    os.remove(temp_image_path)
            
            # Combine all pages
            combined_text = '\n\n'.join(all_text)
            avg_confidence = sum(all_confidences) / len(all_confidences) if all_confidences else 0
            
            return {
                'success': True,
                'text': combined_text,
                'confidence': round(avg_confidence, 2),
                'word_count': len(combined_text.split()),
                'page_count': len(images),
                'file_type': 'pdf'
            }
        
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'text': '',
                'confidence': 0
            }
    
    def process_document(self, file_path):
        """
        Process document (auto-detect PDF or image)
        
        Args:
            file_path: Path to document
            
        Returns:
            Dictionary with extracted text and metadata
        """
        if not os.path.exists(file_path):
            return {
                'success': False,
                'error': 'File not found',
                'text': '',
                'confidence': 0
            }
        
        # Check file extension
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_ext in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
            return self.extract_text_from_image(file_path)
        else:
            return {
                'success': False,
                'error': f'Unsupported file type: {file_ext}',
                'text': '',
                'confidence': 0
            }
    
    def extract_regions(self, image_path):
        """
        Extract text regions from image (for layout analysis)
        
        Args:
            image_path: Path to image
            
        Returns:
            List of text regions with coordinates
        """
        try:
            processed_img = self.preprocess_image(image_path)
            
            # Get bounding boxes and text
            data = pytesseract.image_to_data(processed_img, config=self.config, output_type=pytesseract.Output.DICT)
            
            regions = []
            n_boxes = len(data['text'])
            
            for i in range(n_boxes):
                if int(data['conf'][i]) > 60:  # Only confident detections
                    regions.append({
                        'text': data['text'][i],
                        'confidence': data['conf'][i],
                        'x': data['left'][i],
                        'y': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i]
                    })
            
            return regions
        
        except Exception as e:
            print(f"Error extracting regions: {str(e)}")
            return []

