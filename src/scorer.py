"""
Scoring Module for ATS Scanner
Implements keyword-based CV-JD matching using TF-IDF and cosine similarity
"""

from typing import Dict, List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from loguru import logger

from src.config import config


# Download required NLTK data (will only download if not present)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)

try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)


class KeywordScorer:
    """
    Keyword-based scorer using TF-IDF vectorization and cosine similarity.
    
    This is the Week 1 MVP scoring algorithm. It will be replaced with
    semantic scoring in Week 2.
    """
    
    def __init__(self):
        """Initialize scorer with configuration."""
        # Get TF-IDF configuration
        tfidf_config = config.get('scoring.tfidf', {})
        
        self.max_features = tfidf_config.get('max_features', 500)
        self.ngram_range = tuple(tfidf_config.get('ngram_range', [1, 2]))
        self.min_df = tfidf_config.get('min_df', 1)
        self.max_df = tfidf_config.get('max_df', 0.95)
        
        # Get preprocessing configuration
        preproc_config = config.get('scoring.preprocessing', {})
        
        self.use_stopwords = preproc_config.get('remove_stopwords', True)
        self.use_lemmatization = preproc_config.get('use_lemmatization', True)
        
        # Initialize lemmatizer
        if self.use_lemmatization:
            self.lemmatizer = WordNetLemmatizer()
        
        # Get stopwords
        if self.use_stopwords:
            self.stop_words = set(stopwords.words('english'))
        else:
            self.stop_words = None
        
        # Initialize vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=self.max_features,
            ngram_range=self.ngram_range,
            min_df=self.min_df,
            max_df=self.max_df,
            stop_words='english' if self.use_stopwords else None,
            lowercase=True,
            strip_accents='unicode'
        )
        
        logger.info("KeywordScorer initialized")
    
    def preprocess_text(self, text: str) -> str:
        """
        Preprocess text before vectorization.
        
        Args:
            text: Input text
            
        Returns:
            Preprocessed text
        """
        # Convert to lowercase
        text = text.lower()
        
        # Tokenize
        tokens = nltk.word_tokenize(text)
        
        # Remove stopwords and lemmatize
        processed_tokens = []
        for token in tokens:
            # Skip if stopword
            if self.use_stopwords and token in self.stop_words:
                continue
            
            # Skip if not alphanumeric
            if not token.isalnum():
                continue
            
            # Lemmatize
            if self.use_lemmatization:
                token = self.lemmatizer.lemmatize(token)
            
            processed_tokens.append(token)
        
        return ' '.join(processed_tokens)
    
    def score(self, jd_text: str, cv_text: str) -> Dict:
        """
        Calculate compatibility score between JD and CV.
        
        Args:
            jd_text: Job description text
            cv_text: CV/resume text
            
        Returns:
            Dictionary containing:
                - score: Overall compatibility score (0-100)
                - similarity: Raw cosine similarity (0-1)
                - matched_keywords: List of matched keywords
                - missing_keywords: List of missing keywords from JD
                - cv_keywords: All keywords found in CV
                - jd_keywords: All keywords found in JD
        """
        logger.info("Calculating compatibility score")
        
        # Preprocess texts
        jd_processed = self.preprocess_text(jd_text)
        cv_processed = self.preprocess_text(cv_text)
        
        # Vectorize
        try:
            vectors = self.vectorizer.fit_transform([jd_processed, cv_processed])
        except Exception as e:
            logger.error(f"Vectorization failed: {e}")
            return self._empty_result()
        
        # Calculate cosine similarity
        similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        
        # Normalize to 0-100 scale
        score = int(similarity * 100)
        
        # Extract keywords
        feature_names = self.vectorizer.get_feature_names_out()
        
        # Get TF-IDF scores for JD and CV
        jd_tfidf = vectors[0].toarray()[0]
        cv_tfidf = vectors[1].toarray()[0]
        
        # Get top keywords from JD
        jd_top_indices = np.argsort(jd_tfidf)[::-1]
        jd_keywords = [
            feature_names[i] for i in jd_top_indices 
            if jd_tfidf[i] > 0
        ][:config.get('scoring.top_matched_keywords', 20)]
        
        # Get top keywords from CV
        cv_top_indices = np.argsort(cv_tfidf)[::-1]
        cv_keywords = [
            feature_names[i] for i in cv_top_indices 
            if cv_tfidf[i] > 0
        ][:config.get('scoring.top_matched_keywords', 20)]
        
        # Find matched and missing keywords
        jd_set = set(jd_keywords)
        cv_set = set(cv_keywords)
        
        matched = list(jd_set.intersection(cv_set))
        missing = list(jd_set - cv_set)[:config.get('scoring.top_missing_keywords', 20)]
        
        result = {
            'score': score,
            'similarity': float(similarity),
            'matched_keywords': matched,
            'missing_keywords': missing,
            'cv_keywords': cv_keywords,
            'jd_keywords': jd_keywords,
            'match_percentage': len(matched) / len(jd_keywords) * 100 if jd_keywords else 0
        }
        
        logger.info(
            f"Score: {score}/100, "
            f"Matched: {len(matched)}, "
            f"Missing: {len(missing)}"
        )
        
        return result
    
    def _empty_result(self) -> Dict:
        """Return empty result in case of error."""
        return {
            'score': 0,
            'similarity': 0.0,
            'matched_keywords': [],
            'missing_keywords': [],
            'cv_keywords': [],
            'jd_keywords': [],
            'match_percentage': 0.0
        }
    
    def get_score_interpretation(self, score: int) -> Tuple[str, str]:
        """
        Get interpretation of score.
        
        Args:
            score: Compatibility score (0-100)
            
        Returns:
            Tuple of (category, description)
        """
        if score >= 80:
            return "Excellent Match", "Strong alignment with job requirements"
        elif score >= 60:
            return "Good Match", "Solid fit with some gaps"
        elif score >= 40:
            return "Moderate Match", "Partial alignment, needs improvement"
        elif score >= 20:
            return "Weak Match", "Significant gaps in requirements"
        else:
            return "Poor Match", "Minimal alignment with job requirements"


# Convenience function
def calculate_compatibility(jd_text: str, cv_text: str) -> Dict:
    """
    Quick helper to calculate compatibility score.
    
    Args:
        jd_text: Job description text
        cv_text: CV text
        
    Returns:
        Scoring result dictionary
    """
    scorer = KeywordScorer()
    return scorer.score(jd_text, cv_text)
