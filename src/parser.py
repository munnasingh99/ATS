"""
Document Parser Module for ATS Scanner
Handles extraction of text from PDF and DOCX files with OCR fallback
"""

import os
from pathlib import Path
from typing import Optional, Tuple
import pdfplumber
from docx import Document
from PIL import Image
import pytesseract
from loguru import logger

from src.config import config
from src.utils import clean_text


class DocumentParser:
    """
    Parser for extracting text from PDF and DOCX documents.
    
    Supports multiple parsing strategies:
    1. pdfplumber for PDFs (primary)
    2. pytesseract OCR for scanned PDFs (fallback)
    3. python-docx for DOCX files
    """
    
    def __init__(self):
        """Initialize document parser with configuration."""
        self.enable_ocr = config.get('parsing.enable_ocr', True)
        self.ocr_threshold = config.get('parsing.ocr_threshold', 50)
        
        # Set Tesseract path if specified
        tesseract_path = config.get('parsing.tesseract_path')
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        logger.info("DocumentParser initialized")
    
    def extract_text(self, file_path: str) -> Tuple[str, dict]:
        """
        Extract text from document (PDF or DOCX).
        
        Args:
            file_path: Path to document file
            
        Returns:
            Tuple of (extracted_text, metadata)
            
        Raises:
            ValueError: If file format is not supported
            FileNotFoundError: If file doesn't exist
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        extension = file_path.suffix.lower()
        
        logger.info(f"Extracting text from {file_path.name}")
        
        if extension == '.pdf':
            text, metadata = self._extract_pdf(file_path)
        elif extension == '.docx':
            text, metadata = self._extract_docx(file_path)
        else:
            raise ValueError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: .pdf, .docx"
            )
        
        # Clean text
        if config.get('parsing.remove_extra_whitespace', True):
            text = clean_text(text)
        
        logger.info(
            f"Extracted {len(text)} characters using {metadata['method']}"
        )
        
        return text, metadata
    
    def _extract_pdf(self, file_path: Path) -> Tuple[str, dict]:
        """
        Extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Tuple of (text, metadata)
        """
        text = ""
        metadata = {
            'method': 'pdfplumber',
            'pages': 0,
            'ocr_used': False
        }
        
        try:
            with pdfplumber.open(file_path) as pdf:
                metadata['pages'] = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    
                    if page_text:
                        text += page_text + "\n"
                    
                    logger.debug(
                        f"Page {page_num}: extracted {len(page_text or '')} chars"
                    )
        
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {e}")
            text = ""
        
        # Check if OCR fallback is needed
        word_count = len(text.split())
        
        if self.enable_ocr and word_count < self.ocr_threshold:
            logger.warning(
                f"Low word count ({word_count}), attempting OCR fallback"
            )
            ocr_text = self._extract_pdf_ocr(file_path)
            
            if len(ocr_text) > len(text):
                text = ocr_text
                metadata['method'] = 'tesseract_ocr'
                metadata['ocr_used'] = True
        
        return text, metadata
    
    def _extract_pdf_ocr(self, file_path: Path) -> str:
        """
        Extract text from PDF using OCR (for scanned documents).
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        text = ""
        
        try:
            # Check if Tesseract is available
            pytesseract.get_tesseract_version()
        except Exception as e:
            logger.error(f"Tesseract not available: {e}")
            return text
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    # Convert page to image
                    img = page.to_image(resolution=300)
                    
                    # Convert to PIL Image
                    pil_image = img.original
                    
                    # Perform OCR
                    page_text = pytesseract.image_to_string(
                        pil_image,
                        lang='eng',
                        config='--psm 1'  # Automatic page segmentation
                    )
                    
                    text += page_text + "\n"
                    
                    logger.debug(
                        f"OCR Page {page_num}: extracted {len(page_text)} chars"
                    )
        
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
        
        return text
    
    def _extract_docx(self, file_path: Path) -> Tuple[str, dict]:
        """
        Extract text from DOCX file.
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            Tuple of (text, metadata)
        """
        text = ""
        metadata = {
            'method': 'python-docx',
            'paragraphs': 0
        }
        
        try:
            doc = Document(file_path)
            
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            text = "\n".join(paragraphs)
            metadata['paragraphs'] = len(paragraphs)
            
            logger.debug(f"Extracted {len(paragraphs)} paragraphs from DOCX")
        
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
        
        return text, metadata
    
    def validate_file(
        self,
        file_path: str,
        max_size_mb: Optional[float] = None
    ) -> Tuple[bool, str]:
        """
        Validate document file.
        
        Args:
            file_path: Path to file
            max_size_mb: Maximum file size in MB (None = use config)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        file_path = Path(file_path)
        
        # Check if file exists
        if not file_path.exists():
            return False, "File does not exist"
        
        # Check extension
        extension = file_path.suffix.lower()
        allowed = config.get('files.allowed_extensions', ['pdf', 'docx'])
        
        if extension.lstrip('.') not in allowed:
            return False, f"Unsupported file format: {extension}"
        
        # Check file size
        if max_size_mb is None:
            max_size_mb = config.get('files.max_size_mb', 10)
        
        size_mb = file_path.stat().st_size / (1024 * 1024)
        
        if size_mb > max_size_mb:
            return False, f"File too large: {size_mb:.1f}MB (max: {max_size_mb}MB)"
        
        return True, ""


# Convenience function for quick text extraction
def extract_text_from_file(file_path: str) -> str:
    """
    Quick helper to extract text from a file.
    
    Args:
        file_path: Path to document
        
    Returns:
        Extracted text
    """
    parser = DocumentParser()
    text, _ = parser.extract_text(file_path)
    return text
