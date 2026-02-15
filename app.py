"""
ATS Scanner - Main Streamlit Application
Week 1 MVP: Keyword-based CV-JD compatibility checker
"""

import streamlit as st
from pathlib import Path
import time
from datetime import datetime
from loguru import logger

from src.config import config
from src.parser import DocumentParser
from src.scorer import KeywordScorer

# Try to import semantic scorer (Day 2+)
try:
    from src.embedder import SemanticScorer
    SEMANTIC_AVAILABLE = True
except ImportError:
    SEMANTIC_AVAILABLE = False
    logger.warning("Semantic scorer not available - install dependencies")


# Page configuration
st.set_page_config(
    page_title=config.get('ui.title', 'ATS Scanner'),
    page_icon=config.get('ui.page_icon', '📄'),
    layout=config.get('ui.layout', 'wide'),
    initial_sidebar_state=config.get('ui.sidebar_state', 'expanded')
)


def init_session_state():
    """Initialize session state variables."""
    if 'analysis_complete' not in st.session_state:
        st.session_state.analysis_complete = False
    if 'result' not in st.session_state:
        st.session_state.result = None
    if 'jd_text' not in st.session_state:
        st.session_state.jd_text = ""
    if 'cv_text' not in st.session_state:
        st.session_state.cv_text = ""


def render_header():
    """Render application header."""
    st.title("🎯 ATS Scanner")
    st.markdown(
        """
        ### AI-Powered CV Compatibility Checker
        Upload a Job Description and your CV to get an instant compatibility score 
        with detailed keyword analysis.
        """
    )
    st.markdown("---")


def render_sidebar():
    """Render sidebar with information and settings."""
    with st.sidebar:
        st.header("ℹ️ About")
        st.markdown(
            """
            **ATS Scanner** analyzes how well your CV matches a job description 
            using advanced NLP techniques.
            
            **Current Version:** Week 1 MVP  
            **Method:** TF-IDF + Cosine Similarity
            """
        )
        
        st.markdown("---")
        
        st.header("📊 How It Works")
        st.markdown(
            """
            1. **Upload** JD and CV (PDF/DOCX)
            2. **Extract** text from documents
            3. **Analyze** keyword overlap
            4. **Score** compatibility (0-100)
            5. **Review** matched & missing keywords
            """
        )
        
        st.markdown("---")
        
        st.header("⚙️ Settings")
        
        # Scoring method selector
        scoring_method = st.radio(
            "Scoring Method",
            ["Keyword (TF-IDF)", "Semantic (Embeddings)"],
            index=1,  # Default to semantic
            help="Choose between keyword matching or semantic understanding"
        )
        
        # Store in session state
        if 'scoring_method' not in st.session_state:
            st.session_state.scoring_method = scoring_method
        else:
            st.session_state.scoring_method = scoring_method
        
        # Debug mode
        debug_mode = st.checkbox("Debug Mode", value=config.debug)
        
        if debug_mode:
            st.info("Debug mode enabled - showing detailed logs")
        
        st.markdown("---")
        
        st.markdown(
            f"""
            **Version:** 0.2.0 (Day 2)  
            **Method:** {scoring_method}  
            **Developer:** DevBot  
            **Project:** ATS-Scanner
            """
        )


def render_file_upload():
    """Render file upload section."""
    st.header("📁 Upload Documents")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Job Description")
        jd_file = st.file_uploader(
            "Upload JD (PDF or DOCX)",
            type=['pdf', 'docx'],
            key='jd_uploader',
            help="Upload the job description you want to match against"
        )
    
    with col2:
        st.subheader("Your CV/Resume")
        cv_file = st.file_uploader(
            "Upload CV (PDF or DOCX)",
            type=['pdf', 'docx'],
            key='cv_uploader',
            help="Upload your CV or resume"
        )
    
    return jd_file, cv_file


def save_uploaded_file(uploaded_file) -> Path:
    """
    Save uploaded file to temporary directory.
    
    Args:
        uploaded_file: Streamlit UploadedFile object
        
    Returns:
        Path to saved file
    """
    upload_dir = config.get_path('storage.upload_dir')
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Create unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{uploaded_file.name}"
    file_path = upload_dir / filename
    
    # Save file
    with open(file_path, 'wb') as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path


def render_analysis_button(jd_file, cv_file):
    """Render analysis button and handle analysis."""
    if jd_file is None or cv_file is None:
        st.info("👆 Please upload both Job Description and CV to continue")
        return False
    
    # Show file info
    col1, col2 = st.columns(2)
    with col1:
        file_size_mb = jd_file.size / (1024 * 1024)
        st.success(f"✅ JD: {jd_file.name} ({file_size_mb:.2f} MB)")
    with col2:
        file_size_mb = cv_file.size / (1024 * 1024)
        st.success(f"✅ CV: {cv_file.name} ({file_size_mb:.2f} MB)")
    
    st.markdown("---")
    
    # Analysis button
    if st.button("🚀 Analyze Compatibility", type="primary", use_container_width=True):
        return True
    
    return False


def perform_analysis(jd_file, cv_file):
    """
    Perform the complete analysis pipeline.
    
    Args:
        jd_file: Uploaded JD file
        cv_file: Uploaded CV file
    """
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Save files
        status_text.text("📥 Saving uploaded files...")
        progress_bar.progress(10)
        
        jd_path = save_uploaded_file(jd_file)
        cv_path = save_uploaded_file(cv_file)
        
        time.sleep(0.3)  # UX delay
        
        # Step 2: Parse JD
        status_text.text("📄 Extracting text from Job Description...")
        progress_bar.progress(30)
        
        parser = DocumentParser()
        jd_text, jd_metadata = parser.extract_text(str(jd_path))
        
        st.session_state.jd_text = jd_text
        
        time.sleep(0.3)
        
        # Step 3: Parse CV
        status_text.text("📄 Extracting text from CV...")
        progress_bar.progress(50)
        
        cv_text, cv_metadata = parser.extract_text(str(cv_path))
        
        st.session_state.cv_text = cv_text
        
        time.sleep(0.3)
        
        # Step 4: Calculate score
        status_text.text("🔍 Analyzing compatibility...")
        progress_bar.progress(70)
        
        # Choose scorer based on user selection
        scoring_method = st.session_state.get('scoring_method', 'Keyword (TF-IDF)')
        
        if scoring_method == "Semantic (Embeddings)" and SEMANTIC_AVAILABLE:
            status_text.text("🧠 Generating semantic embeddings...")
            scorer = SemanticScorer()
            cv_id = cv_file.name.split('.')[0]  # Use filename as ID
            result = scorer.score(jd_text, cv_text, cv_id)
        else:
            if scoring_method == "Semantic (Embeddings)" and not SEMANTIC_AVAILABLE:
                st.warning("⚠️ Semantic scoring not available. Using keyword matching.")
            scorer = KeywordScorer()
            result = scorer.score(jd_text, cv_text)
        
        time.sleep(0.5)
        
        # Step 5: Complete
        status_text.text("✅ Analysis complete!")
        progress_bar.progress(100)
        
        time.sleep(0.5)
        
        # Store results
        st.session_state.result = result
        st.session_state.analysis_complete = True
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
        # Show success message
        st.success("🎉 Analysis completed successfully!")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        st.error(f"❌ Analysis failed: {str(e)}")
        progress_bar.empty()
        status_text.empty()


def render_results():
    """Render analysis results."""
    if not st.session_state.analysis_complete or st.session_state.result is None:
        return
    
    result = st.session_state.result
    scorer = KeywordScorer()
    
    st.markdown("---")
    st.header("📊 Analysis Results")
    
    # Overall score
    score = result['score']
    category, description = scorer.get_score_interpretation(score)
    
    # Score display with gauge
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.metric(
            label="Compatibility Score",
            value=f"{score}/100",
            delta=category
        )
    
    with col2:
        # Show different metric based on scoring method
        if 'match_percentage' in result:
            st.metric(
                label="Keyword Match",
                value=f"{result['match_percentage']:.1f}%"
            )
        elif 'total_chunks' in result:
            st.metric(
                label="CV Sections",
                value=result['total_chunks']
            )
    
    with col3:
        # Show different metric based on scoring method
        if 'matched_keywords' in result:
            st.metric(
                label="Matched Keywords",
                value=len(result.get('matched_keywords', []))
            )
        elif 'relevant_sections' in result:
            st.metric(
                label="Relevant Sections",
                value=len(result.get('relevant_sections', []))
            )
    
    # Score interpretation
    if score >= 80:
        st.success(f"✅ **{category}**: {description}")
    elif score >= 60:
        st.info(f"ℹ️ **{category}**: {description}")
    elif score >= 40:
        st.warning(f"⚠️ **{category}**: {description}")
    else:
        st.error(f"❌ **{category}**: {description}")
    
    st.markdown("---")
    
    # Detailed keyword analysis
    col1, col2 = st.columns(2)
    
    # Check if semantic scoring was used
    is_semantic = 'relevant_sections' in result
    
    with col1:
        if is_semantic:
            st.subheader("📌 Most Relevant CV Sections")
            if result.get('relevant_sections'):
                for i, section in enumerate(result['relevant_sections'][:3], 1):
                    similarity_pct = section['similarity'] * 100
                    st.markdown(f"**{i}. {section['section_type'].title()}** ({similarity_pct:.1f}% match)")
                    st.text_area(
                        f"Section {i}",
                        section['text'][:300] + "..." if len(section['text']) > 300 else section['text'],
                        height=100,
                        key=f"section_{i}",
                        label_visibility="collapsed"
                    )
            else:
                st.info("No relevant sections found")
        else:
            st.subheader("✅ Matched Keywords")
            if result.get('matched_keywords'):
                # Display as pills/tags
                keywords_html = " ".join([
                    f'<span style="background-color: #28a745; color: white; '
                    f'padding: 5px 10px; border-radius: 15px; margin: 3px; '
                    f'display: inline-block;">{kw}</span>'
                    for kw in result['matched_keywords'][:15]
                ])
                st.markdown(keywords_html, unsafe_allow_html=True)
            else:
                st.info("No matched keywords found")
    
    with col2:
        if is_semantic:
            st.subheader("📊 Section Scores")
            if result.get('section_scores'):
                for section_type, score in sorted(
                    result['section_scores'].items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:5]:
                    score_pct = score * 100
                    st.metric(
                        label=section_type.title(),
                        value=f"{score_pct:.1f}%"
                    )
            else:
                st.info("No section scores available")
        else:
            st.subheader("❌ Missing Keywords")
            if result.get('missing_keywords'):
                # Display as pills/tags
                keywords_html = " ".join([
                    f'<span style="background-color: #dc3545; color: white; '
                    f'padding: 5px 10px; border-radius: 15px; margin: 3px; '
                    f'display: inline-block;">{kw}</span>'
                    for kw in result['missing_keywords'][:15]
                ])
                st.markdown(keywords_html, unsafe_allow_html=True)
            else:
                st.success("All key requirements covered!")
    
    st.markdown("---")
    
    # Recommendations
    st.subheader("💡 Recommendations")
    
    if score < 60:
        st.markdown(
            """
            **To improve your score:**
            1. Add missing keywords to relevant sections of your CV
            2. Expand descriptions of relevant experience
            3. Highlight skills that match the job requirements
            4. Use similar terminology as the job description
            """
        )
    else:
        st.markdown(
            """
            **Your CV looks good! Consider:**
            1. Adding any missing keywords where genuinely applicable
            2. Quantifying achievements related to matched skills
            3. Tailoring your summary to emphasize matched competencies
            """
        )
    
    # Expander for detailed view
    with st.expander("🔍 View Extracted Text"):
        tab1, tab2 = st.tabs(["Job Description", "CV"])
        
        with tab1:
            st.text_area(
                "JD Text",
                st.session_state.jd_text,
                height=300,
                disabled=True
            )
        
        with tab2:
            st.text_area(
                "CV Text",
                st.session_state.cv_text,
                height=300,
                disabled=True
            )


def main():
    """Main application function."""
    # Initialize
    init_session_state()
    config.ensure_directories()
    
    # Render UI
    render_header()
    render_sidebar()
    
    # File upload
    jd_file, cv_file = render_file_upload()
    
    # Analysis
    if render_analysis_button(jd_file, cv_file):
        perform_analysis(jd_file, cv_file)
    
    # Results
    render_results()
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
        <p>ATS Scanner v0.1.0 | Week 1 MVP | Built with ❤️ by DevBot</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
