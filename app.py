"""
Text Summarization Web Application
Built with Streamlit and Hugging Face Transformers
"""

import streamlit as st
import time
from src.summarizer import ExtractiveSummarizer
from src.file_handler import FileHandler
from src.text_processor import TextProcessor
import config

# Page configuration
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout=config.LAYOUT,
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    .summary-box {
        background-color: #f0f8ff;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 10px 0;
        color: #1a1a1a;
        font-size: 16px;
        line-height: 1.6;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .original-box {
        background-color: #fff9e6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #ffa500;
        margin: 10px 0;
        color: #1a1a1a;
        font-size: 16px;
        line-height: 1.6;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    .stats-box {
        background-color: #e8f5e9;
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .stButton>button {
        width: 100%;
        background-color: #1f77b4;
        color: white;
        font-weight: bold;
        border-radius: 5px;
        padding: 10px;
    }
    
    /* Improve text readability in dark theme */
    [data-testid="stMarkdownContainer"] p {
        color: #e0e0e0;
        font-size: 16px;
        line-height: 1.6;
    }
    
    /* Style for text in boxes */
    .summary-box p, .original-box p {
        color: #1a1a1a !important;
        margin-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_summarizer():
    """Load and cache the summarizer model"""
    summarizer = ExtractiveSummarizer()
    summarizer.load_model()
    return summarizer


def display_header():
    """Display application header"""
    st.markdown('<div class="main-header">📝 AI Text Summarizer</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Extract key sentences from your documents using Machine Learning</div>',
        unsafe_allow_html=True
    )
    st.markdown("---")


def display_statistics(metadata: dict):
    """Display summary statistics"""
    if "error" in metadata:
        st.error(f"❌ {metadata['error']}")
        return
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Original Sentences", metadata.get("original_sentences", 0))
    
    with col2:
        st.metric("Summary Sentences", metadata.get("summary_sentences", 0))
    
    with col3:
        compression = metadata.get("compression_ratio", 0) * 100
        st.metric("Compression", f"{compression:.1f}%")
    
    with col4:
        original_len = metadata.get("original_length", 0)
        summary_len = metadata.get("summary_length", 0)
        reduction = ((original_len - summary_len) / original_len * 100) if original_len > 0 else 0
        st.metric("Length Reduction", f"{reduction:.1f}%")


def main():
    """Main application function"""
    
    # Display header
    display_header()
    
    # Initialize components
    file_handler = FileHandler()
    text_processor = TextProcessor()
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Input method selection
        input_method = st.radio(
            "Choose Input Method:",
            ["📝 Text Input", "📄 Upload File", "🌐 From URL"],
            index=0
        )
        
        st.markdown("---")
        
        # Summary settings
        st.subheader("Summary Settings")
        
        summary_mode = st.radio(
            "Summary Mode:",
            ["By Ratio", "By Sentence Count"],
            index=0
        )
        
        if summary_mode == "By Ratio":
            summary_ratio = st.slider(
                "Summary Ratio:",
                min_value=config.MIN_SUMMARY_RATIO,
                max_value=config.MAX_SUMMARY_RATIO,
                value=config.DEFAULT_SUMMARY_RATIO,
                step=0.05,
                help="Percentage of sentences to keep in summary"
            )
            num_sentences = None
        else:
            num_sentences = st.number_input(
                "Number of Sentences:",
                min_value=config.MIN_SENTENCES,
                max_value=config.MAX_SENTENCES,
                value=5,
                step=1,
                help="Exact number of sentences in summary"
            )
            summary_ratio = None
        
        preserve_order = st.checkbox(
            "Preserve Original Order",
            value=True,
            help="Keep sentences in their original order"
        )
        
        st.markdown("---")
        
        # Model info
        with st.expander("ℹ️ Model Information"):
            st.write(f"**Model:** {config.MODEL_NAME}")
            st.write(f"**Method:** Extractive Summarization")
            st.write(f"**Max Length:** {config.MAX_LENGTH} characters")
    
    # Main content area
    text_to_summarize = ""
    
    # Handle different input methods
    if input_method == "📝 Text Input":
        st.subheader("Enter Text to Summarize")
        text_to_summarize = st.text_area(
            "Paste your text here:",
            height=300,
            placeholder="Enter or paste the text you want to summarize...",
            help="Enter the text you want to summarize"
        )
    
    elif input_method == "📄 Upload File":
        st.subheader("Upload a File")
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=['txt', 'pdf'],
            help="Upload a PDF or text file"
        )
        
        if uploaded_file is not None:
            file_type = uploaded_file.name.split('.')[-1].lower()
            
            with st.spinner(f"Reading {file_type.upper()} file..."):
                success, result = file_handler.process_file(uploaded_file, file_type)
            
            if success:
                text_to_summarize = result
                st.success(f"✅ File loaded successfully! ({len(result)} characters)")
                
                with st.expander("📄 View Original Text"):
                    st.text_area("Original Text:", result, height=200, disabled=True)
            else:
                st.error(f"❌ {result}")
    
    elif input_method == "🌐 From URL":
        st.subheader("Extract Text from URL")
        url = st.text_input(
            "Enter URL:",
            placeholder="https://example.com/article",
            help="Enter the URL of a webpage to summarize"
        )
        
        if url:
            if st.button("🔍 Fetch Content"):
                with st.spinner("Fetching content from URL..."):
                    success, result = file_handler.read_from_url(url)
                
                if success:
                    text_to_summarize = result
                    st.success(f"✅ Content fetched successfully! ({len(result)} characters)")
                    
                    with st.expander("📄 View Original Text"):
                        st.text_area("Original Text:", result, height=200, disabled=True)
                else:
                    st.error(f"❌ {result}")
    
    # Summarization button
    st.markdown("---")
    
    if text_to_summarize:
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            if st.button("✨ Generate Summary", type="primary"):
                # Validate text
                is_valid, error_msg = text_processor.validate_text(text_to_summarize)
                
                if not is_valid:
                    st.error(f"❌ {error_msg}")
                else:
                    # Load summarizer
                    with st.spinner("Loading AI model..."):
                        summarizer = load_summarizer()
                    
                    # Generate summary
                    with st.spinner("Generating summary..."):
                        start_time = time.time()
                        
                        summary, metadata = summarizer.summarize(
                            text_to_summarize,
                            summary_ratio=summary_ratio,
                            num_sentences=num_sentences,
                            preserve_order=preserve_order
                        )
                        
                        end_time = time.time()
                        processing_time = end_time - start_time
                    
                    if summary:
                        st.success(f"✅ Summary generated in {processing_time:.2f} seconds!")
                        
                        # Display statistics
                        st.markdown("### 📊 Summary Statistics")
                        display_statistics(metadata)
                        
                        st.markdown("---")
                        
                        # Display results in two columns
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("### 📄 Original Text")
                            st.markdown(
                                f'<div class="original-box">{text_to_summarize}</div>',
                                unsafe_allow_html=True
                            )
                        
                        with col2:
                            st.markdown("### ✨ Summary")
                            st.markdown(
                                f'<div class="summary-box">{summary}</div>',
                                unsafe_allow_html=True
                            )
                        
                        # Download button
                        st.markdown("---")
                        st.download_button(
                            label="📥 Download Summary",
                            data=summary,
                            file_name="summary.txt",
                            mime="text/plain"
                        )
                    else:
                        st.error("❌ Failed to generate summary. Please try again.")
    else:
        st.info("👆 Please provide text using one of the input methods above.")
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666; padding: 20px;'>
            <p>Built with ❤️ using Streamlit and Hugging Face Transformers</p>
            <p>Extractive Summarization • Machine Learning • NLP</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
