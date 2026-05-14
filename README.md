<<<<<<< HEAD
# 📝 AI Text Summarizer

A powerful web-based text summarization application using Machine Learning and Natural Language Processing. This tool uses extractive summarization to identify and extract the most important sentences from your documents.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.29.0-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🌟 Features

- **Multiple Input Methods**
  - Direct text input
  - PDF file upload
  - Text file upload (.txt)
  - URL/Web article extraction

- **Advanced Summarization**
  - Extractive summarization using sentence embeddings
  - BERT-based sentence transformers
  - Customizable summary length (by ratio or sentence count)
  - Option to preserve original sentence order

- **Beautiful Web Interface**
  - Clean, modern UI built with Streamlit
  - Real-time summarization
  - Side-by-side comparison of original and summary
  - Detailed statistics and metrics
  - Download summary as text file

- **Smart Text Processing**
  - Automatic text cleaning and preprocessing
  - Sentence tokenization using NLTK
  - Support for multiple file encodings
  - Handles long documents efficiently

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or download this repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   streamlit run app.py
   ```

4. **Open your browser**
   - The app will automatically open at `http://localhost:8501`
   - If not, navigate to the URL shown in your terminal

## 📖 Usage Guide

### Text Input Method

1. Select "📝 Text Input" from the sidebar
2. Paste or type your text in the text area
3. Adjust summary settings in the sidebar:
   - Choose summary mode (by ratio or sentence count)
   - Set the desired summary length
   - Toggle "Preserve Original Order" if needed
4. Click "✨ Generate Summary"
5. View the summary and statistics
6. Download the summary if needed

### File Upload Method

1. Select "📄 Upload File" from the sidebar
2. Click "Browse files" and select a PDF or text file
3. Wait for the file to be processed
4. Adjust summary settings as needed
5. Click "✨ Generate Summary"

### URL Method

1. Select "🌐 From URL" from the sidebar
2. Enter the URL of the article or webpage
3. Click "🔍 Fetch Content"
4. Wait for content extraction
5. Adjust summary settings and generate summary

## 🛠️ Technical Details

### Architecture

```
text_summary/
├── app.py                      # Main Streamlit application
├── config.py                   # Configuration settings
├── requirements.txt            # Python dependencies
├── README.md                   # Documentation
└── src/
    ├── __init__.py
    ├── summarizer.py          # Core summarization engine
    ├── text_processor.py      # Text preprocessing utilities
    └── file_handler.py        # File and URL handling
```

### How It Works

1. **Text Preprocessing**
   - Text is cleaned and normalized
   - Sentences are extracted using NLTK tokenizer
   - Invalid or too short/long sentences are filtered

2. **Sentence Embedding**
   - Each sentence is converted to a vector using sentence-transformers
   - Model: `sentence-transformers/all-MiniLM-L6-v2`
   - Embeddings capture semantic meaning

3. **Sentence Ranking**
   - Cosine similarity is calculated between all sentence pairs
   - Sentences are scored based on their centrality
   - Higher scores indicate more important sentences

4. **Summary Generation**
   - Top-ranked sentences are selected
   - Original order can be preserved if desired
   - Summary is formatted and returned

### Models Used

- **Sentence Transformer**: `all-MiniLM-L6-v2`
  - Fast and efficient
  - Good balance between speed and quality
  - 384-dimensional embeddings

### Configuration

Edit `config.py` to customize:

```python
# Model settings
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MAX_LENGTH = 10000  # Maximum text length

# Summary settings
DEFAULT_SUMMARY_RATIO = 0.3  # 30% of original
MIN_SENTENCES = 3
MAX_SENTENCES = 10

# PDF settings
PDF_MAX_PAGES = 100
```

## 📊 Performance

- **Speed**: Typically 1-3 seconds for documents up to 5000 words
- **Accuracy**: Extractive method ensures factual accuracy
- **Scalability**: Handles documents up to 10,000 characters
- **Memory**: ~500MB RAM for model loading

## 🔧 Troubleshooting

### Common Issues

**Issue**: Model download fails
- **Solution**: Check internet connection. The model (~80MB) downloads on first run.

**Issue**: PDF text extraction fails
- **Solution**: Ensure PDF is text-based, not scanned images. Try OCR for scanned PDFs.

**Issue**: Out of memory error
- **Solution**: Reduce text length or split into smaller chunks.

**Issue**: NLTK data not found
- **Solution**: The app auto-downloads required NLTK data. Ensure write permissions.

### Dependencies Issues

If you encounter dependency conflicts:

```bash
# Create a virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 🎯 Use Cases

- **Research**: Quickly understand academic papers
- **News**: Get key points from long articles
- **Business**: Summarize reports and documents
- **Education**: Extract main ideas from textbooks
- **Content Creation**: Generate article summaries

## 🔮 Future Enhancements

- [ ] Support for multiple languages
- [ ] Abstractive summarization option
- [ ] Batch processing for multiple files
- [ ] API endpoint for integration
- [ ] Custom model fine-tuning
- [ ] Export to multiple formats (PDF, DOCX)
- [ ] Keyword extraction
- [ ] Topic modeling

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## 📧 Support

For issues, questions, or suggestions, please open an issue on the repository.

## 🙏 Acknowledgments

- **Hugging Face** for sentence-transformers
- **Streamlit** for the amazing web framework
- **NLTK** for text processing utilities
- **scikit-learn** for similarity calculations

---

**Built with ❤️ using Python, Streamlit, and Machine Learning**
