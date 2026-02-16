"""
Configuration settings for the text summarization application
"""

# Model settings
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MAX_LENGTH = 10000  # Maximum text length to process
MIN_SENTENCES = 3   # Minimum sentences in summary
MAX_SENTENCES = 10  # Maximum sentences in summary

# Text processing settings
SENTENCE_MIN_LENGTH = 10  # Minimum characters in a sentence
SENTENCE_MAX_LENGTH = 500  # Maximum characters in a sentence

# PDF settings
PDF_MAX_PAGES = 100  # Maximum pages to process from PDF

# URL settings
REQUEST_TIMEOUT = 10  # Timeout for URL requests in seconds

# Streamlit settings
PAGE_TITLE = "AI Text Summarizer"
PAGE_ICON = "📝"
LAYOUT = "wide"

# Summary settings
DEFAULT_SUMMARY_RATIO = 0.3  # Default 30% of original text
MIN_SUMMARY_RATIO = 0.1
MAX_SUMMARY_RATIO = 0.5
