"""
File handling utilities for PDFs, text files, and URLs
"""

import PyPDF2
import pdfplumber
import requests
from bs4 import BeautifulSoup
from typing import Optional
import config
import io


class FileHandler:
    """Handle various file types and input sources"""
    
    def __init__(self):
        pass
    
    def read_pdf(self, file) -> tuple:
        """
        Extract text from PDF file
        
        Args:
            file: PDF file object (from Streamlit file_uploader)
            
        Returns:
            Tuple of (success, text_or_error_message)
        """
        try:
            # Try with pdfplumber first (better for complex PDFs)
            text = ""
            with pdfplumber.open(file) as pdf:
                num_pages = min(len(pdf.pages), config.PDF_MAX_PAGES)
                
                for page_num in range(num_pages):
                    page = pdf.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            if text.strip():
                return True, text
            
            # Fallback to PyPDF2 if pdfplumber fails
            file.seek(0)  # Reset file pointer
            pdf_reader = PyPDF2.PdfReader(file)
            text = ""
            
            num_pages = min(len(pdf_reader.pages), config.PDF_MAX_PAGES)
            
            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            
            if text.strip():
                return True, text
            else:
                return False, "Could not extract text from PDF. The PDF might be image-based or encrypted."
        
        except Exception as e:
            return False, f"Error reading PDF: {str(e)}"
    
    def read_text_file(self, file) -> tuple:
        """
        Read text from a text file
        
        Args:
            file: Text file object (from Streamlit file_uploader)
            
        Returns:
            Tuple of (success, text_or_error_message)
        """
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    file.seek(0)  # Reset file pointer
                    text = file.read().decode(encoding)
                    return True, text
                except UnicodeDecodeError:
                    continue
            
            return False, "Could not decode file. Unsupported encoding."
        
        except Exception as e:
            return False, f"Error reading text file: {str(e)}"
    
    def read_from_url(self, url: str) -> tuple:
        """
        Extract text from a URL
        
        Args:
            url: URL to fetch
            
        Returns:
            Tuple of (success, text_or_error_message)
        """
        try:
            # Validate URL
            if not url.startswith(('http://', 'https://')):
                return False, "Invalid URL. Must start with http:// or https://"
            
            # Fetch the page
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=config.REQUEST_TIMEOUT)
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Get text from paragraphs and main content
            text_elements = []
            
            # Try to find main content area
            main_content = soup.find('main') or soup.find('article') or soup.find('div', class_='content')
            
            if main_content:
                paragraphs = main_content.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            else:
                paragraphs = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
            
            for element in paragraphs:
                text = element.get_text(strip=True)
                if text and len(text) > 20:  # Filter out very short text
                    text_elements.append(text)
            
            if text_elements:
                full_text = '\n\n'.join(text_elements)
                return True, full_text
            else:
                return False, "Could not extract meaningful text from the URL"
        
        except requests.Timeout:
            return False, "Request timed out. The URL took too long to respond."
        except requests.RequestException as e:
            return False, f"Error fetching URL: {str(e)}"
        except Exception as e:
            return False, f"Error processing URL: {str(e)}"
    
    def process_file(self, file, file_type: str) -> tuple:
        """
        Process uploaded file based on type
        
        Args:
            file: File object
            file_type: Type of file ('pdf' or 'txt')
            
        Returns:
            Tuple of (success, text_or_error_message)
        """
        if file_type == 'pdf':
            return self.read_pdf(file)
        elif file_type in ['txt', 'text']:
            return self.read_text_file(file)
        else:
            return False, f"Unsupported file type: {file_type}"
