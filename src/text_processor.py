"""
Text preprocessing and cleaning utilities
"""

import re
import nltk
from typing import List
import config

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)


class TextProcessor:
    """Handle text preprocessing and cleaning operations"""
    
    def __init__(self):
        self.sentence_tokenizer = nltk.data.load('tokenizers/punkt/english.pickle')
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Raw input text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep sentence punctuation
        text = re.sub(r'[^\w\s.,!?;:\-\'"()]', '', text)
        
        # Fix spacing around punctuation
        text = re.sub(r'\s+([.,!?;:])', r'\1', text)
        
        return text.strip()
    
    def split_into_sentences(self, text: str) -> List[str]:
        """
        Split text into sentences
        
        Args:
            text: Input text
            
        Returns:
            List of sentences
        """
        if not text:
            return []
        
        # Use NLTK sentence tokenizer
        sentences = self.sentence_tokenizer.tokenize(text)
        
        # Filter sentences based on length
        filtered_sentences = [
            sent.strip() for sent in sentences
            if config.SENTENCE_MIN_LENGTH <= len(sent.strip()) <= config.SENTENCE_MAX_LENGTH
        ]
        
        return filtered_sentences
    
    def preprocess_for_summarization(self, text: str) -> tuple:
        """
        Preprocess text for summarization
        
        Args:
            text: Raw input text
            
        Returns:
            Tuple of (cleaned_text, sentences)
        """
        # Clean the text
        cleaned_text = self.clean_text(text)
        
        # Split into sentences
        sentences = self.split_into_sentences(cleaned_text)
        
        return cleaned_text, sentences
    
    def validate_text(self, text: str) -> tuple:
        """
        Validate if text is suitable for summarization
        
        Args:
            text: Input text
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not text or not text.strip():
            return False, "Text is empty"
        
        if len(text) > config.MAX_LENGTH:
            return False, f"Text is too long. Maximum length is {config.MAX_LENGTH} characters"
        
        sentences = self.split_into_sentences(text)
        
        if len(sentences) < config.MIN_SENTENCES:
            return False, f"Text must contain at least {config.MIN_SENTENCES} sentences"
        
        return True, ""
    
    def truncate_text(self, text: str, max_length: int = None) -> str:
        """
        Truncate text to maximum length
        
        Args:
            text: Input text
            max_length: Maximum length (uses config default if None)
            
        Returns:
            Truncated text
        """
        if max_length is None:
            max_length = config.MAX_LENGTH
        
        if len(text) <= max_length:
            return text
        
        # Truncate at sentence boundary
        sentences = self.split_into_sentences(text)
        truncated = ""
        
        for sentence in sentences:
            if len(truncated) + len(sentence) <= max_length:
                truncated += sentence + " "
            else:
                break
        
        return truncated.strip()
