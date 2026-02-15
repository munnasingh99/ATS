"""
Unit tests for Semantic Scorer
Tests embedding-based scoring and RAG pipeline
"""

import pytest
import numpy as np

# Try to import semantic components
try:
    from src.embedder import (
        EmbeddingModel,
        CVChunker,
        VectorStore,
        SemanticScorer
    )
    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False
    pytest.skip("Semantic dependencies not installed", allow_module_level=True)


@pytest.fixture
def sample_jd():
    """Sample job description."""
    return """
    Senior Python Developer
    
    We are seeking an experienced Python developer with expertise in:
    - Python 3.x development and Django framework
    - RESTful API design and microservices
    - PostgreSQL database management
    - Docker containerization
    - Machine learning and data science
    - Cloud platforms (AWS preferred)
    """


@pytest.fixture
def sample_cv_good():
    """Sample CV with good semantic match."""
    return """
    John Doe
    Senior Software Engineer
    
    SUMMARY
    Experienced software engineer specializing in Python development
    and building scalable backend systems.
    
    SKILLS
    Programming: Python, Django, Flask
    Databases: PostgreSQL, MongoDB
    DevOps: Docker, Kubernetes, AWS
    Data Science: Machine Learning, TensorFlow
    
    EXPERIENCE
    Senior Backend Developer | Tech Corp | 2020-Present
    - Developed microservices using Django REST framework
    - Implemented ML models for recommendation system
    - Managed PostgreSQL databases with 10M+ records
    - Deployed applications on AWS using Docker
    
    Python Developer | StartupXYZ | 2018-2020
    - Built RESTful APIs serving 1M+ requests/day
    - Worked with data science team on ML pipelines
    """


@pytest.fixture
def sample_cv_poor():
    """Sample CV with poor semantic match."""
    return """
    Jane Smith
    Frontend Developer
    
    SKILLS
    JavaScript, React, Vue.js, TypeScript
    HTML5, CSS3, Sass
    Node.js, Express
    
    EXPERIENCE
    Frontend Developer | WebCo | 2020-Present
    - Built responsive web applications with React
    - Implemented component libraries
    - Optimized frontend performance
    """


class TestEmbeddingModel:
    """Test suite for EmbeddingModel."""
    
    def test_model_initialization(self):
        """Test model loads correctly."""
        model = EmbeddingModel()
        assert model.model is not None
        assert model.dimension == 384  # all-MiniLM-L6-v2 dimension
    
    def test_encode_single_text(self):
        """Test encoding single text."""
        model = EmbeddingModel()
        text = "Python developer with Django experience"
        
        embedding = model.encode([text])
        
        assert embedding.shape == (1, 384)
        assert isinstance(embedding, np.ndarray)
    
    def test_encode_multiple_texts(self):
        """Test encoding multiple texts."""
        model = EmbeddingModel()
        texts = [
            "Python developer",
            "Machine learning engineer",
            "Data scientist"
        ]
        
        embeddings = model.encode(texts)
        
        assert embeddings.shape == (3, 384)
    
    def test_semantic_similarity(self):
        """Test that semantically similar texts have similar embeddings."""
        model = EmbeddingModel()
        
        text1 = "Python developer with backend experience"
        text2 = "Backend engineer specializing in Python"
        text3 = "Frontend React developer"
        
        embeddings = model.encode([text1, text2, text3])
        
        # Calculate cosine similarity
        def cosine_sim(a, b):
            return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
        
        sim_1_2 = cosine_sim(embeddings[0], embeddings[1])
        sim_1_3 = cosine_sim(embeddings[0], embeddings[2])
        
        # Similar texts should have higher similarity
        assert sim_1_2 > sim_1_3


class TestCVChunker:
    """Test suite for CVChunker."""
    
    def test_chunker_initialization(self):
        """Test chunker initializes."""
        chunker = CVChunker()
        assert chunker is not None
    
    def test_section_detection(self, sample_cv_good):
        """Test section detection."""
        chunker = CVChunker()
        chunks = chunker.chunk(sample_cv_good)
        
        # Should detect multiple sections
        assert len(chunks) > 1
        
        # Check section types
        section_types = [chunk['section_type'] for chunk in chunks]
        assert 'skills' in section_types or 'experience' in section_types
    
    def test_chunk_metadata(self, sample_cv_good):
        """Test chunk metadata."""
        chunker = CVChunker()
        chunks = chunker.chunk(sample_cv_good)
        
        for chunk in chunks:
            assert 'text' in chunk
            assert 'section_type' in chunk
            assert 'position' in chunk
            assert 0 <= chunk['position'] <= 1


class TestSemanticScorer:
    """Test suite for SemanticScorer."""
    
    def test_scorer_initialization(self):
        """Test scorer initializes."""
        scorer = SemanticScorer()
        assert scorer.embedding_model is not None
        assert scorer.chunker is not None
        assert scorer.vector_store is not None
    
    def test_score_good_match(self, sample_jd, sample_cv_good):
        """Test scoring with good semantic match."""
        scorer = SemanticScorer()
        result = scorer.score(sample_jd, sample_cv_good, "test_good")
        
        # Should have high score
        assert result['score'] > 50
        assert result['similarity'] > 0.5
        
        # Should have relevant sections
        assert len(result['relevant_sections']) > 0
        
        # Should have section scores
        assert len(result['section_scores']) > 0
    
    def test_score_poor_match(self, sample_jd, sample_cv_poor):
        """Test scoring with poor semantic match."""
        scorer = SemanticScorer()
        result = scorer.score(sample_jd, sample_cv_poor, "test_poor")
        
        # Should have lower score than good match
        assert result['score'] < 60
    
    def test_score_structure(self, sample_jd, sample_cv_good):
        """Test result structure."""
        scorer = SemanticScorer()
        result = scorer.score(sample_jd, sample_cv_good, "test_struct")
        
        # Check required keys
        assert 'score' in result
        assert 'similarity' in result
        assert 'relevant_sections' in result
        assert 'section_scores' in result
        assert 'total_chunks' in result
        
        # Check types
        assert isinstance(result['score'], int)
        assert isinstance(result['similarity'], float)
        assert isinstance(result['relevant_sections'], list)
        assert isinstance(result['section_scores'], dict)
        assert 0 <= result['score'] <= 100
    
    def test_relevant_sections_quality(self, sample_jd, sample_cv_good):
        """Test that relevant sections are actually relevant."""
        scorer = SemanticScorer()
        result = scorer.score(sample_jd, sample_cv_good, "test_quality")
        
        # Top section should have high similarity
        if result['relevant_sections']:
            top_section = result['relevant_sections'][0]
            assert top_section['similarity'] > 0.3
            
            # Should contain relevant keywords
            text_lower = top_section['text'].lower()
            relevant_found = any(
                keyword in text_lower
                for keyword in ['python', 'django', 'developer', 'backend']
            )
            assert relevant_found
    
    def test_get_score_interpretation(self):
        """Test score interpretation."""
        scorer = SemanticScorer()
        
        # Excellent
        category, desc = scorer.get_score_interpretation(85)
        assert category == "Excellent Match"
        
        # Good
        category, desc = scorer.get_score_interpretation(65)
        assert category == "Good Match"
        
        # Poor
        category, desc = scorer.get_score_interpretation(15)
        assert category == "Poor Match"


# Integration test
def test_end_to_end_semantic_scoring(sample_jd, sample_cv_good, sample_cv_poor):
    """Test complete semantic scoring pipeline."""
    scorer = SemanticScorer()
    
    # Score good match
    result_good = scorer.score(sample_jd, sample_cv_good, "e2e_good")
    
    # Score poor match
    result_poor = scorer.score(sample_jd, sample_cv_poor, "e2e_poor")
    
    # Good CV should score higher
    assert result_good['score'] > result_poor['score']
    
    # Good CV should have more relevant sections
    assert len(result_good['relevant_sections']) >= len(result_poor['relevant_sections'])
