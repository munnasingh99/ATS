"""
Unit tests for Document Parser
Tests PDF, DOCX extraction and validation
"""

import pytest
from pathlib import Path
import tempfile
from docx import Document

from src.parser import DocumentParser, extract_text_from_file


@pytest.fixture
def parser():
    """Create parser instance."""
    return DocumentParser()


@pytest.fixture
def sample_docx(tmp_path):
    """Create a sample DOCX file for testing."""
    doc_path = tmp_path / "sample.docx"
    doc = Document()
    doc.add_paragraph("Senior Python Developer")
    doc.add_paragraph("Requirements:")
    doc.add_paragraph("- 5+ years Python experience")
    doc.add_paragraph("- Django or Flask framework")
    doc.add_paragraph("- PostgreSQL database")
    doc.save(str(doc_path))
    return doc_path


class TestDocumentParser:
    """Test suite for DocumentParser class."""
    
    def test_parser_initialization(self, parser):
        """Test parser initializes correctly."""
        assert parser is not None
        assert hasattr(parser, 'enable_ocr')
        assert hasattr(parser, 'ocr_threshold')
    
    def test_extract_docx(self, parser, sample_docx):
        """Test DOCX extraction."""
        text, metadata = parser.extract_text(str(sample_docx))
        
        assert len(text) > 0
        assert "Python Developer" in text
        assert "Django" in text
        assert metadata['method'] == 'python-docx'
        assert metadata['paragraphs'] > 0
    
    def test_file_not_found(self, parser):
        """Test handling of non-existent file."""
        with pytest.raises(FileNotFoundError):
            parser.extract_text("nonexistent_file.pdf")
    
    def test_unsupported_format(self, parser, tmp_path):
        """Test handling of unsupported file format."""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("Test content")
        
        with pytest.raises(ValueError, match="Unsupported file format"):
            parser.extract_text(str(txt_file))
    
    def test_validate_file_success(self, parser, sample_docx):
        """Test file validation with valid file."""
        is_valid, error = parser.validate_file(str(sample_docx))
        
        assert is_valid is True
        assert error == ""
    
    def test_validate_file_not_exists(self, parser):
        """Test validation of non-existent file."""
        is_valid, error = parser.validate_file("nonexistent.pdf")
        
        assert is_valid is False
        assert "does not exist" in error
    
    def test_validate_file_wrong_extension(self, parser, tmp_path):
        """Test validation of wrong file extension."""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("Test")
        
        is_valid, error = parser.validate_file(str(txt_file))
        
        assert is_valid is False
        assert "Unsupported file format" in error
    
    def test_extract_text_from_file_helper(self, sample_docx):
        """Test convenience function."""
        text = extract_text_from_file(str(sample_docx))
        
        assert len(text) > 0
        assert "Python" in text


class TestTextCleaning:
    """Test text cleaning functionality."""
    
    def test_clean_text_removes_extra_whitespace(self, parser, sample_docx):
        """Test that extra whitespace is removed."""
        text, _ = parser.extract_text(str(sample_docx))
        
        # Should not have multiple consecutive spaces
        assert "  " not in text


# Integration test
def test_end_to_end_docx_parsing(sample_docx):
    """Test complete parsing pipeline."""
    parser = DocumentParser()
    
    # Validate
    is_valid, error = parser.validate_file(str(sample_docx))
    assert is_valid
    
    # Extract
    text, metadata = parser.extract_text(str(sample_docx))
    assert len(text) > 50
    assert "Python" in text
    
    # Check metadata
    assert 'method' in metadata
    assert 'paragraphs' in metadata
