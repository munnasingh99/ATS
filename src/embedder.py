"""
Embeddings Module for ATS Scanner
Handles semantic similarity using sentence-transformers and ChromaDB
"""

from typing import List, Dict, Tuple, Optional
import re
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from loguru import logger

from src.config import config


class EmbeddingModel:
    """
    Wrapper for sentence-transformers model.
    
    Uses all-MiniLM-L6-v2 for fast, efficient embeddings (384 dimensions).
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize embedding model.
        
        Args:
            model_name: Name of sentence-transformers model
        """
        if model_name is None:
            model_name = config.get(
                'embeddings.model_name',
                'all-MiniLM-L6-v2'
            )
        
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        logger.info(f"Model loaded. Embedding dimension: {self.dimension}")
    
    def encode(
        self,
        texts: List[str],
        batch_size: int = 32,
        show_progress: bool = False
    ) -> np.ndarray:
        """
        Generate embeddings for texts.
        
        Args:
            texts: List of text strings
            batch_size: Batch size for encoding
            show_progress: Show progress bar
            
        Returns:
            Numpy array of embeddings (n_texts, embedding_dim)
        """
        if isinstance(texts, str):
            texts = [texts]
        
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True
        )
        
        return embeddings


class CVChunker:
    """
    Intelligent CV chunking based on sections.
    
    Splits CV into semantic sections (Skills, Experience, Education, etc.)
    for better retrieval and matching.
    """
    
    # Common section headers in CVs
    SECTION_PATTERNS = {
        'contact': r'(contact|personal\s+information|details)',
        'summary': r'(summary|objective|profile|about\s+me)',
        'skills': r'(skills|technical\s+skills|competencies|expertise)',
        'experience': r'(experience|work\s+history|employment|professional\s+experience)',
        'education': r'(education|academic|qualifications|degrees)',
        'projects': r'(projects|portfolio)',
        'certifications': r'(certifications|certificates|licenses)',
        'awards': r'(awards|achievements|honors)',
        'languages': r'(languages|language\s+skills)',
    }
    
    def __init__(self):
        """Initialize chunker."""
        self.section_regex = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict[str, re.Pattern]:
        """Compile regex patterns for section detection."""
        return {
            section: re.compile(pattern, re.IGNORECASE)
            for section, pattern in self.SECTION_PATTERNS.items()
        }
    
    def chunk(self, cv_text: str) -> List[Dict[str, str]]:
        """
        Split CV into semantic chunks.
        
        Args:
            cv_text: Full CV text
            
        Returns:
            List of chunks with metadata:
                - text: Chunk content
                - section_type: Type of section
                - position: Position in document (0-1)
        """
        chunks = []
        lines = cv_text.split('\n')
        
        current_section = 'unknown'
        current_content = []
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            if not line_stripped:
                continue
            
            # Check if line is a section header
            detected_section = self._detect_section(line_stripped)
            
            if detected_section:
                # Save previous section
                if current_content:
                    chunks.append({
                        'text': '\n'.join(current_content),
                        'section_type': current_section,
                        'position': i / len(lines)
                    })
                
                # Start new section
                current_section = detected_section
                current_content = [line_stripped]
            else:
                current_content.append(line_stripped)
        
        # Add final section
        if current_content:
            chunks.append({
                'text': '\n'.join(current_content),
                'section_type': current_section,
                'position': len(lines) / len(lines)
            })
        
        # If no sections detected, use paragraph-based chunking
        if len(chunks) <= 1:
            logger.warning("No sections detected, using paragraph chunking")
            chunks = self._paragraph_chunking(cv_text)
        
        logger.info(f"Created {len(chunks)} chunks from CV")
        return chunks
    
    def _detect_section(self, line: str) -> Optional[str]:
        """
        Detect if line is a section header.
        
        Args:
            line: Text line
            
        Returns:
            Section type or None
        """
        # Check if line is short (likely a header)
        if len(line) > 50:
            return None
        
        # Check against patterns
        for section, pattern in self.section_regex.items():
            if pattern.search(line):
                return section
        
        return None
    
    def _paragraph_chunking(self, text: str) -> List[Dict[str, str]]:
        """
        Fallback: chunk by paragraphs.
        
        Args:
            text: Full text
            
        Returns:
            List of paragraph chunks
        """
        paragraphs = text.split('\n\n')
        chunks = []
        
        for i, para in enumerate(paragraphs):
            if para.strip():
                chunks.append({
                    'text': para.strip(),
                    'section_type': 'paragraph',
                    'position': i / len(paragraphs)
                })
        
        return chunks


class VectorStore:
    """
    ChromaDB vector store for CV chunks.
    
    Handles storage and retrieval of CV embeddings.
    """
    
    def __init__(self, persist_directory: Optional[str] = None):
        """
        Initialize vector store.
        
        Args:
            persist_directory: Directory to persist database
        """
        if persist_directory is None:
            persist_directory = str(config.get_path('storage.chromadb_path'))
        
        # Create directory if needed
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB client
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="cv_chunks",
            metadata={"description": "CV chunks with embeddings"}
        )
        
        logger.info(f"VectorStore initialized at {persist_directory}")
    
    def add_cv(
        self,
        cv_id: str,
        chunks: List[Dict[str, str]],
        embeddings: np.ndarray
    ) -> None:
        """
        Add CV chunks to vector store.
        
        Args:
            cv_id: Unique CV identifier
            chunks: List of chunk dictionaries
            embeddings: Embeddings array (n_chunks, embedding_dim)
        """
        # Clear existing CV data
        self.clear_cv(cv_id)
        
        # Prepare data
        ids = [f"{cv_id}_chunk_{i}" for i in range(len(chunks))]
        documents = [chunk['text'] for chunk in chunks]
        metadatas = [
            {
                'cv_id': cv_id,
                'section_type': chunk['section_type'],
                'position': chunk['position'],
                'chunk_index': i
            }
            for i, chunk in enumerate(chunks)
        ]
        
        # Add to collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings.tolist(),
            documents=documents,
            metadatas=metadatas
        )
        
        logger.info(f"Added {len(chunks)} chunks for CV: {cv_id}")
    
    def search(
        self,
        query_embedding: np.ndarray,
        cv_id: Optional[str] = None,
        n_results: int = 5
    ) -> Dict:
        """
        Search for similar chunks.
        
        Args:
            query_embedding: Query embedding vector
            cv_id: Optional CV ID to filter results
            n_results: Number of results to return
            
        Returns:
            Dictionary with:
                - documents: List of matching documents
                - distances: List of distances (lower = more similar)
                - metadatas: List of metadata dicts
        """
        # Prepare query
        where_filter = {'cv_id': cv_id} if cv_id else None
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=n_results,
            where=where_filter
        )
        
        return {
            'documents': results['documents'][0],
            'distances': results['distances'][0],
            'metadatas': results['metadatas'][0]
        }
    
    def clear_cv(self, cv_id: str) -> None:
        """
        Remove all chunks for a CV.
        
        Args:
            cv_id: CV identifier
        """
        try:
            # Get all IDs for this CV
            results = self.collection.get(
                where={'cv_id': cv_id}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Cleared {len(results['ids'])} chunks for CV: {cv_id}")
        except Exception as e:
            logger.warning(f"Error clearing CV {cv_id}: {e}")
    
    def clear_all(self) -> None:
        """Clear entire collection."""
        self.client.delete_collection("cv_chunks")
        self.collection = self.client.create_collection(
            name="cv_chunks",
            metadata={"description": "CV chunks with embeddings"}
        )
        logger.info("Cleared all CV data")


class SemanticScorer:
    """
    Semantic similarity scorer using RAG pipeline.
    
    Replaces keyword-based TF-IDF with embedding-based matching.
    """
    
    def __init__(self):
        """Initialize semantic scorer."""
        self.embedding_model = EmbeddingModel()
        self.chunker = CVChunker()
        self.vector_store = VectorStore()
        
        logger.info("SemanticScorer initialized")
    
    def score(self, jd_text: str, cv_text: str, cv_id: str = "default") -> Dict:
        """
        Calculate semantic compatibility score.
        
        Args:
            jd_text: Job description text
            cv_text: CV text
            cv_id: Unique CV identifier
            
        Returns:
            Dictionary with:
                - score: Overall score (0-100)
                - similarity: Raw similarity (0-1)
                - relevant_sections: List of relevant CV sections
                - section_scores: Per-section similarity scores
        """
        logger.info("Calculating semantic compatibility")
        
        # 1. Chunk CV
        chunks = self.chunker.chunk(cv_text)
        
        # 2. Generate embeddings
        chunk_texts = [chunk['text'] for chunk in chunks]
        chunk_embeddings = self.embedding_model.encode(chunk_texts)
        
        # 3. Store in vector database
        self.vector_store.add_cv(cv_id, chunks, chunk_embeddings)
        
        # 4. Embed JD
        jd_embedding = self.embedding_model.encode([jd_text])[0]
        
        # 5. Retrieve top-K relevant chunks
        top_k = config.get('rag.top_k_chunks', 5)
        results = self.vector_store.search(
            jd_embedding,
            cv_id=cv_id,
            n_results=min(top_k, len(chunks))
        )
        
        # 6. Calculate scores
        # Convert distances to similarities (ChromaDB uses L2 distance)
        similarities = [1 / (1 + dist) for dist in results['distances']]
        avg_similarity = np.mean(similarities) if similarities else 0
        
        # Normalize to 0-100
        score = int(avg_similarity * 100)
        
        # 7. Prepare relevant sections
        relevant_sections = [
            {
                'text': doc,
                'section_type': meta['section_type'],
                'similarity': sim,
                'position': meta['position']
            }
            for doc, meta, sim in zip(
                results['documents'],
                results['metadatas'],
                similarities
            )
        ]
        
        # 8. Calculate per-section scores
        section_scores = {}
        for section in relevant_sections:
            section_type = section['section_type']
            if section_type not in section_scores:
                section_scores[section_type] = []
            section_scores[section_type].append(section['similarity'])
        
        # Average per section
        section_scores = {
            section: np.mean(scores)
            for section, scores in section_scores.items()
        }
        
        result = {
            'score': score,
            'similarity': float(avg_similarity),
            'relevant_sections': relevant_sections,
            'section_scores': section_scores,
            'total_chunks': len(chunks)
        }
        
        logger.info(
            f"Semantic score: {score}/100 "
            f"({len(relevant_sections)} relevant sections)"
        )
        
        return result
    
    def get_score_interpretation(self, score: int) -> Tuple[str, str]:
        """
        Get interpretation of score.
        
        Args:
            score: Compatibility score (0-100)
            
        Returns:
            Tuple of (category, description)
        """
        if score >= 80:
            return "Excellent Match", "Strong semantic alignment with job requirements"
        elif score >= 60:
            return "Good Match", "Solid fit with relevant experience"
        elif score >= 40:
            return "Moderate Match", "Some relevant skills, room for improvement"
        elif score >= 20:
            return "Weak Match", "Limited alignment with requirements"
        else:
            return "Poor Match", "Minimal semantic overlap"


# Convenience function
def calculate_semantic_score(jd_text: str, cv_text: str) -> Dict:
    """
    Quick helper to calculate semantic score.
    
    Args:
        jd_text: Job description text
        cv_text: CV text
        
    Returns:
        Scoring result dictionary
    """
    scorer = SemanticScorer()
    return scorer.score(jd_text, cv_text)
