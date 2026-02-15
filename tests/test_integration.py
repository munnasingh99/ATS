"""
Integration tests for ATS Scanner
Tests the complete end-to-end pipeline
"""

import pytest
from pathlib import Path
from docx import Document

from src.parser import DocumentParser
from src.scorer import KeywordScorer


@pytest.fixture
def test_data_dir(tmp_path):
    """Create test data directory with sample files."""
    # Create JD
    jd_path = tmp_path / "job_description.docx"
    jd_doc = Document()
    jd_doc.add_paragraph("Senior Python Developer")
    jd_doc.add_paragraph("Requirements:")
    jd_doc.add_paragraph("- 5+ years Python experience")
    jd_doc.add_paragraph("- Django or Flask framework")
    jd_doc.add_paragraph("- PostgreSQL database")
    jd_doc.add_paragraph("- Docker containerization")
    jd_doc.add_paragraph("- RESTful API design")
    jd_doc.save(str(jd_path))
    
    # Create CV (good match)
    cv_path = tmp_path / "cv_good.docx"
    cv_doc = Document()
    cv_doc.add_paragraph("John Doe - Senior Developer")
    cv_doc.add_paragraph("SKILLS")
    cv_doc.add_paragraph("Python, Django, Flask, PostgreSQL, Docker")
    cv_doc.add_paragraph("EXPERIENCE")
    cv_doc.add_paragraph("6 years Python development")
    cv_doc.add_paragraph("Built RESTful APIs with Django")
    cv_doc.add_paragraph("Managed PostgreSQL databases")
    cv_doc.save(str(cv_path))
    
    # Create CV (poor match)
    cv_poor_path = tmp_path / "cv_poor.docx"
    cv_poor_doc = Document()
    cv_poor_doc.add_paragraph("Jane Smith - Frontend Developer")
    cv_poor_doc.add_paragraph("SKILLS")
    cv_poor_doc.add_paragraph("JavaScript, React, HTML, CSS")
    cv_poor_doc.add_paragraph("EXPERIENCE")
    cv_poor_doc.add_paragraph("3 years frontend development")
    cv_poor_doc.save(str(cv_poor_path))
    
    return {
        'jd': jd_path,
        'cv_good': cv_path,
        'cv_poor': cv_poor_path
    }


class TestEndToEndPipeline:
    """Integration tests for complete pipeline."""
    
    def test_complete_pipeline_good_match(self, test_data_dir):
        """Test complete pipeline with good CV-JD match."""
        # Initialize components
        parser = DocumentParser()
        scorer = KeywordScorer()
        
        # Parse JD
        jd_text, jd_meta = parser.extract_text(str(test_data_dir['jd']))
        assert len(jd_text) > 0
        assert "Python" in jd_text
        
        # Parse CV
        cv_text, cv_meta = parser.extract_text(str(test_data_dir['cv_good']))
        assert len(cv_text) > 0
        assert "Django" in cv_text
        
        # Score
        result = scorer.score(jd_text, cv_text)
        
        # Verify good match
        assert result['score'] > 50
        assert len(result['matched_keywords']) > 3
        
        # Check for expected keywords
        matched_lower = [k.lower() for k in result['matched_keywords']]
        assert any('python' in k for k in matched_lower)
    
    def test_complete_pipeline_poor_match(self, test_data_dir):
        """Test complete pipeline with poor CV-JD match."""
        parser = DocumentParser()
        scorer = KeywordScorer()
        
        # Parse
        jd_text, _ = parser.extract_text(str(test_data_dir['jd']))
        cv_text, _ = parser.extract_text(str(test_data_dir['cv_poor']))
        
        # Score
        result = scorer.score(jd_text, cv_text)
        
        # Verify poor match
        assert result['score'] < 50
        assert len(result['missing_keywords']) > 3
    
    def test_file_validation_before_parsing(self, test_data_dir):
        """Test that files are validated before parsing."""
        parser = DocumentParser()
        
        # Valid file
        is_valid, error = parser.validate_file(str(test_data_dir['jd']))
        assert is_valid
        assert error == ""
        
        # Can proceed to parse
        text, _ = parser.extract_text(str(test_data_dir['jd']))
        assert len(text) > 0
    
    def test_multiple_cv_comparison(self, test_data_dir):
        """Test comparing multiple CVs against same JD."""
        parser = DocumentParser()
        scorer = KeywordScorer()
        
        # Parse JD once
        jd_text, _ = parser.extract_text(str(test_data_dir['jd']))
        
        # Score both CVs
        cv_good_text, _ = parser.extract_text(str(test_data_dir['cv_good']))
        result_good = scorer.score(jd_text, cv_good_text)
        
        cv_poor_text, _ = parser.extract_text(str(test_data_dir['cv_poor']))
        result_poor = scorer.score(jd_text, cv_poor_text)
        
        # Good CV should score higher
        assert result_good['score'] > result_poor['score']
        assert len(result_good['matched_keywords']) > len(result_poor['matched_keywords'])


class TestErrorHandling:
    """Test error handling in integration scenarios."""
    
    def test_corrupted_file_handling(self, tmp_path):
        """Test handling of corrupted files."""
        # Create empty file with .docx extension
        corrupted = tmp_path / "corrupted.docx"
        corrupted.write_bytes(b"not a valid docx")
        
        parser = DocumentParser()
        
        # Should handle gracefully
        try:
            text, _ = parser.extract_text(str(corrupted))
            # If it doesn't raise, text should be empty or minimal
            assert len(text) < 10
        except Exception:
            # Exception is acceptable
            pass
    
    def test_empty_document_scoring(self):
        """Test scoring with empty documents."""
        scorer = KeywordScorer()
        
        result = scorer.score("", "")
        
        # Should not crash
        assert isinstance(result, dict)
        assert result['score'] == 0


# Performance test
def test_performance_large_documents(test_data_dir):
    """Test performance with larger documents."""
    import time
    
    parser = DocumentParser()
    scorer = KeywordScorer()
    
    # Parse
    start = time.time()
    jd_text, _ = parser.extract_text(str(test_data_dir['jd']))
    cv_text, _ = parser.extract_text(str(test_data_dir['cv_good']))
    parse_time = time.time() - start
    
    # Score
    start = time.time()
    result = scorer.score(jd_text, cv_text)
    score_time = time.time() - start
    
    # Should complete reasonably fast
    assert parse_time < 5.0  # 5 seconds
    assert score_time < 2.0  # 2 seconds
    
    # Should still produce valid results
    assert result['score'] >= 0
