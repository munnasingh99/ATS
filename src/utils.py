"""
Utility functions for ATS Scanner
Common helper functions used across modules
"""

import re
import string
from typing import List, Set
from pathlib import Path


def clean_text(text: str) -> str:
    """
    Clean and normalize extracted text.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Normalize unicode characters
    text = text.encode('ascii', 'ignore').decode('ascii')
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\-.,;:!?()]', '', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def extract_keywords(text: str, top_n: int = 20) -> List[str]:
    """
    Extract important keywords from text (simple version).
    
    Args:
        text: Input text
        top_n: Number of top keywords to return
        
    Returns:
        List of keywords
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    
    # Split into words
    words = text.split()
    
    # Simple stopwords (will use NLTK in scorer)
    stopwords = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
        'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'should', 'could', 'may', 'might', 'must', 'can', 'this', 'that',
        'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they'
    }
    
    # Filter stopwords and short words
    keywords = [w for w in words if w not in stopwords and len(w) > 2]
    
    # Count frequency
    word_freq = {}
    for word in keywords:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    # Return top N unique keywords
    return [word for word, freq in sorted_words[:top_n]]


def validate_file_extension(file_path: str, allowed_extensions: Set[str]) -> bool:
    """
    Validate file extension.
    
    Args:
        file_path: Path to file
        allowed_extensions: Set of allowed extensions (without dot)
        
    Returns:
        True if extension is allowed
    """
    extension = Path(file_path).suffix.lstrip('.').lower()
    return extension in allowed_extensions


def get_file_size_mb(file_path: str) -> float:
    """
    Get file size in megabytes.
    
    Args:
        file_path: Path to file
        
    Returns:
        File size in MB
    """
    size_bytes = Path(file_path).stat().st_size
    return size_bytes / (1024 * 1024)


def truncate_text(text: str, max_length: int = 1000, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def format_score(score: float, decimals: int = 0) -> str:
    """
    Format score for display.
    
    Args:
        score: Score value (0-100)
        decimals: Number of decimal places
        
    Returns:
        Formatted score string
    """
    return f"{score:.{decimals}f}"


def highlight_text(text: str, keywords: List[str]) -> str:
    """
    Highlight keywords in text using markdown bold syntax.
    
    Args:
        text: Text to highlight
        keywords: List of keywords to highlight
        
    Returns:
        Text with highlighted keywords
    """
    highlighted = text
    
    for keyword in keywords:
        # Case-insensitive replacement
        pattern = re.compile(re.escape(keyword), re.IGNORECASE)
        highlighted = pattern.sub(f"**{keyword}**", highlighted)
    
    return highlighted
