"""
Unit tests for Keyword Scorer
Tests TF-IDF scoring and keyword extraction
"""

import pytest
from src.scorer import KeywordScorer, calculate_compatibility


@pytest.fixture
def scorer():
    """Create scorer instance."""
    return KeywordScorer()


@pytest.fixture
def sample_jd():
    """Sample job description."""
    return """
    Senior Python Developer
    
    We are seeking an experienced Python developer with expertise in:
    - Python 3.x development
    - Django or Flask frameworks
    - RESTful API design
    - PostgreSQL or MySQL databases
    - Docker and containerization
    - Git version control
    - Agile methodologies
    
    Requirements:
    - 5+ years of Python development experience
    - Strong understanding of OOP principles
    - Experience with cloud platforms (AWS, GCP, or Azure)
    - Excellent problem-solving skills
    """


@pytest.fixture
def sample_cv_good_match():
    """Sample CV with good match."""
    return """
    John Doe
    Senior Software Engineer
    
    SUMMARY
    Experienced Python developer with 6 years of building scalable web applications.
    
    SKILLS
    - Python, Django, Flask
    - PostgreSQL, MongoDB
    - Docker, Kubernetes
    - AWS, Git
    - RESTful APIs
    
    EXPERIENCE
    Senior Python Developer | Tech Corp | 2020-Present
    - Developed microservices using Django and Flask
    - Implemented CI/CD pipelines
    - Managed PostgreSQL databases
    - Worked with Docker containers
    
    Python Developer | StartupXYZ | 2018-2020
    - Built RESTful APIs
    - Collaborated using Agile methodologies
    """


@pytest.fixture
def sample_cv_poor_match():
    """Sample CV with poor match."""
    return """
    Jane Smith
    Frontend Developer
    
    SKILLS
    - JavaScript, React, Vue.js
    - HTML5, CSS3
    - TypeScript
    - Node.js
    
    EXPERIENCE
    Frontend Developer | WebCo | 2020-Present
    - Built responsive web applications
    - Implemented React components
    """


class TestKeywordScorer:
    """Test suite for KeywordScorer class."""
    
    def test_scorer_initialization(self, scorer):
        """Test scorer initializes correctly."""
        assert scorer is not None
        assert hasattr(scorer, 'vectorizer')
        assert hasattr(scorer, 'max_features')
    
    def test_preprocess_text(self, scorer):
        """Test text preprocessing."""
        text = "This is a TEST with UPPERCASE and lowercase"
        processed = scorer.preprocess_text(text)
        
        # Should be lowercase
        assert processed.islower() or processed == ""
        # Should not contain stopwords like 'this', 'is', 'a'
        assert 'test' in processed or 'uppercase' in processed
    
    def test_score_good_match(self, scorer, sample_jd, sample_cv_good_match):
        """Test scoring with good match."""
        result = scorer.score(sample_jd, sample_cv_good_match)
        
        assert result['score'] > 50  # Should be decent match
        assert len(result['matched_keywords']) > 0
        assert 'python' in [k.lower() for k in result['matched_keywords']]
    
    def test_score_poor_match(self, scorer, sample_jd, sample_cv_poor_match):
        """Test scoring with poor match."""
        result = scorer.score(sample_jd, sample_cv_poor_match)
        
        assert result['score'] < 50  # Should be poor match
        assert len(result['missing_keywords']) > 0
    
    def test_score_structure(self, scorer, sample_jd, sample_cv_good_match):
        """Test result structure."""
        result = scorer.score(sample_jd, sample_cv_good_match)
        
        # Check all required keys
        assert 'score' in result
        assert 'similarity' in result
        assert 'matched_keywords' in result
        assert 'missing_keywords' in result
        assert 'cv_keywords' in result
        assert 'jd_keywords' in result
        assert 'match_percentage' in result
        
        # Check types
        assert isinstance(result['score'], int)
        assert isinstance(result['similarity'], float)
        assert isinstance(result['matched_keywords'], list)
        assert 0 <= result['score'] <= 100
        assert 0 <= result['similarity'] <= 1
    
    def test_get_score_interpretation(self, scorer):
        """Test score interpretation."""
        # Excellent
        category, desc = scorer.get_score_interpretation(85)
        assert category == "Excellent Match"
        
        # Good
        category, desc = scorer.get_score_interpretation(65)
        assert category == "Good Match"
        
        # Moderate
        category, desc = scorer.get_score_interpretation(45)
        assert category == "Moderate Match"
        
        # Weak
        category, desc = scorer.get_score_interpretation(25)
        assert category == "Weak Match"
        
        # Poor
        category, desc = scorer.get_score_interpretation(10)
        assert category == "Poor Match"
    
    def test_identical_texts(self, scorer):
        """Test scoring identical texts."""
        text = "Python developer with Django experience"
        result = scorer.score(text, text)
        
        # Should be perfect or near-perfect match
        assert result['score'] >= 95
    
    def test_empty_text_handling(self, scorer):
        """Test handling of empty texts."""
        result = scorer.score("", "Some text")
        
        # Should not crash, should return low score
        assert result['score'] >= 0
        assert isinstance(result, dict)
    
    def test_calculate_compatibility_helper(self, sample_jd, sample_cv_good_match):
        """Test convenience function."""
        result = calculate_compatibility(sample_jd, sample_cv_good_match)
        
        assert 'score' in result
        assert result['score'] > 0


class TestKeywordExtraction:
    """Test keyword extraction functionality."""
    
    def test_matched_keywords_relevant(
        self, scorer, sample_jd, sample_cv_good_match
    ):
        """Test that matched keywords are relevant."""
        result = scorer.score(sample_jd, sample_cv_good_match)
        
        matched_lower = [k.lower() for k in result['matched_keywords']]
        
        # Should contain relevant technical terms
        relevant_terms = ['python', 'django', 'flask', 'postgresql', 'docker']
        found_relevant = any(term in matched_lower for term in relevant_terms)
        
        assert found_relevant
    
    def test_missing_keywords_identified(
        self, scorer, sample_jd, sample_cv_poor_match
    ):
        """Test that missing keywords are identified."""
        result = scorer.score(sample_jd, sample_cv_poor_match)
        
        # Should have many missing keywords for poor match
        assert len(result['missing_keywords']) > 5


# Integration test
def test_end_to_end_scoring(sample_jd, sample_cv_good_match):
    """Test complete scoring pipeline."""
    scorer = KeywordScorer()
    
    # Score
    result = scorer.score(sample_jd, sample_cv_good_match)
    
    # Verify result
    assert result['score'] > 40
    assert len(result['matched_keywords']) > 0
    
    # Get interpretation
    category, description = scorer.get_score_interpretation(result['score'])
    assert len(category) > 0
    assert len(description) > 0
