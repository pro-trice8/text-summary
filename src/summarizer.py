"""
Core extractive text summarization engine
"""

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from typing import List, Tuple
import config
from src.text_processor import TextProcessor


class ExtractiveSummarizer:
    """Extractive text summarization using sentence embeddings and ranking"""
    
    def __init__(self, model_name: str = None):
        """
        Initialize the summarizer
        
        Args:
            model_name: Name of the sentence transformer model
        """
        self.model_name = model_name or config.MODEL_NAME
        self.model = None
        self.text_processor = TextProcessor()
    
    def load_model(self):
        """Load the sentence transformer model"""
        if self.model is None:
            self.model = SentenceTransformer(self.model_name)
    
    def calculate_sentence_scores(self, sentences: List[str], embeddings: np.ndarray) -> np.ndarray:
        """
        Calculate importance scores for sentences
        
        Args:
            sentences: List of sentences
            embeddings: Sentence embeddings
            
        Returns:
            Array of sentence scores
        """
        # Calculate similarity matrix
        similarity_matrix = cosine_similarity(embeddings)
        
        # Calculate scores based on similarity to other sentences
        # Higher similarity to many sentences = more central/important
        scores = np.sum(similarity_matrix, axis=1)
        
        # Normalize scores
        if len(scores) > 0:
            scores = (scores - np.min(scores)) / (np.max(scores) - np.min(scores) + 1e-10)
        
        return scores
    
    def rank_sentences(self, sentences: List[str]) -> List[Tuple[int, float, str]]:
        """
        Rank sentences by importance
        
        Args:
            sentences: List of sentences
            
        Returns:
            List of tuples (original_index, score, sentence)
        """
        if not sentences:
            return []
        
        # Load model if not already loaded
        self.load_model()
        
        # Generate embeddings for all sentences
        embeddings = self.model.encode(sentences)
        
        # Calculate scores
        scores = self.calculate_sentence_scores(sentences, embeddings)
        
        # Create ranked list with original indices
        ranked = [
            (idx, score, sentence)
            for idx, (score, sentence) in enumerate(zip(scores, sentences))
        ]
        
        # Sort by score (descending)
        ranked.sort(key=lambda x: x[1], reverse=True)
        
        return ranked
    
    def summarize(
        self,
        text: str,
        summary_ratio: float = None,
        num_sentences: int = None,
        preserve_order: bool = True
    ) -> Tuple[str, dict]:
        """
        Generate extractive summary
        
        Args:
            text: Input text to summarize
            summary_ratio: Ratio of sentences to keep (0.0 to 1.0)
            num_sentences: Specific number of sentences to extract
            preserve_order: Whether to preserve original sentence order
            
        Returns:
            Tuple of (summary_text, metadata_dict)
        """
        # Validate text
        is_valid, error_msg = self.text_processor.validate_text(text)
        if not is_valid:
            return "", {"error": error_msg}
        
        # Preprocess text
        cleaned_text, sentences = self.text_processor.preprocess_for_summarization(text)
        
        if not sentences:
            return "", {"error": "No valid sentences found in text"}
        
        # Determine number of sentences to extract
        if num_sentences is None:
            if summary_ratio is None:
                summary_ratio = config.DEFAULT_SUMMARY_RATIO
            num_sentences = max(
                config.MIN_SENTENCES,
                int(len(sentences) * summary_ratio)
            )
        
        # Ensure we don't exceed available sentences
        num_sentences = min(num_sentences, len(sentences))
        
        # If text is already short, return as is
        if len(sentences) <= config.MIN_SENTENCES:
            return cleaned_text, {
                "original_sentences": len(sentences),
                "summary_sentences": len(sentences),
                "compression_ratio": 1.0,
                "method": "extractive"
            }
        
        # Rank sentences
        ranked_sentences = self.rank_sentences(sentences)
        
        # Select top sentences
        selected = ranked_sentences[:num_sentences]
        
        # Preserve original order if requested
        if preserve_order:
            selected.sort(key=lambda x: x[0])
        
        # Build summary
        summary_sentences = [sent for _, _, sent in selected]
        summary = ' '.join(summary_sentences)
        
        # Calculate metadata
        metadata = {
            "original_sentences": len(sentences),
            "summary_sentences": num_sentences,
            "compression_ratio": num_sentences / len(sentences),
            "original_length": len(text),
            "summary_length": len(summary),
            "method": "extractive",
            "model": self.model_name
        }
        
        return summary, metadata
    
    def summarize_by_length(
        self,
        text: str,
        target_length: int,
        preserve_order: bool = True
    ) -> Tuple[str, dict]:
        """
        Generate summary with approximate target length
        
        Args:
            text: Input text to summarize
            target_length: Target length in characters
            preserve_order: Whether to preserve original sentence order
            
        Returns:
            Tuple of (summary_text, metadata_dict)
        """
        # Preprocess text
        cleaned_text, sentences = self.text_processor.preprocess_for_summarization(text)
        
        if not sentences:
            return "", {"error": "No valid sentences found in text"}
        
        # Rank sentences
        ranked_sentences = self.rank_sentences(sentences)
        
        # Select sentences until we reach target length
        selected = []
        current_length = 0
        
        for idx, score, sentence in ranked_sentences:
            if current_length + len(sentence) <= target_length:
                selected.append((idx, score, sentence))
                current_length += len(sentence) + 1  # +1 for space
            else:
                break
        
        # Ensure minimum sentences
        if len(selected) < config.MIN_SENTENCES and len(ranked_sentences) >= config.MIN_SENTENCES:
            selected = ranked_sentences[:config.MIN_SENTENCES]
        
        # Preserve original order if requested
        if preserve_order:
            selected.sort(key=lambda x: x[0])
        
        # Build summary
        summary_sentences = [sent for _, _, sent in selected]
        summary = ' '.join(summary_sentences)
        
        # Calculate metadata
        metadata = {
            "original_sentences": len(sentences),
            "summary_sentences": len(selected),
            "compression_ratio": len(selected) / len(sentences),
            "original_length": len(text),
            "summary_length": len(summary),
            "target_length": target_length,
            "method": "extractive",
            "model": self.model_name
        }
        
        return summary, metadata
