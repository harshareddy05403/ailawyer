"""
AI Legal Assistant - Main Application
Streamlit-based interface for legal document analysis and compliance
"""
import streamlit as st
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from modules.document_processor import DocumentProcessor
from modules.llm_integration import LLMFactory
from modules.nlp_analyzer import NLPAnalyzer
from modules.legal_chatbot import LegalChatbot
from modules.document_generator import LegalDocumentGenerator
from modules.risk_assessor import RiskAnalyzer, ComplianceScorer
from modules.voice_support import LanguageSupport, MultimodalProcessor
from modules.case_law_search import CaseLawSearcher
from modules.security import AuthenticationManager, DataSecurityManager, ComplianceManager
from config.settings import (
    STREAMLIT_PAGE_TITLE,
    STREAMLIT_PAGE_ICON,
    STREAMLIT_LAYOUT,
    STREAMLIT_INITIAL_SIDEBAR_STATE,
    GEMINI_API_KEY,
    OPENAI_API_KEY,
)

# Configure Streamlit page
st.set_page_config(
    page_title=STREAMLIT_PAGE_TITLE,
    page_icon=STREAMLIT_PAGE_ICON,
    layout=STREAMLIT_LAYOUT,
    initial_sidebar_state=STREAMLIT_INITIAL_SIDEBAR_STATE,
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 1.1rem;
    }
    .risk-high { color: #ff4444; font-weight: bold; }
    .risk-medium { color: #ffaa00; font-weight: bold; }
    .risk-low { color: #44aa44; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state"""
    if "doc_processor" not in st.session_state:
        st.session_state.doc_processor = DocumentProcessor()
    if "nlp_analyzer" not in st.session_state:
        st.session_state.nlp_analyzer = NLPAnalyzer()
    if "extracted_text" not in st.session_state:
        st.session_state.extracted_text = ""
    if "llm_provider" not in st.session_state:
        st.session_state.llm_provider = None
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = LegalChatbot()
    if "doc_generator" not in st.session_state:
        st.session_state.doc_generator = LegalDocumentGenerator()
    if "risk_analyzer" not in st.session_state:
        st.session_state.risk_analyzer = RiskAnalyzer()
    if "compliance_scorer" not in st.session_state:
        st.session_state.compliance_scorer = ComplianceScorer()
    if "language_support" not in st.session_state:
        st.session_state.language_support = LanguageSupport()
    if "case_searcher" not in st.session_state:
        st.session_state.case_searcher = CaseLawSearcher()
    if "auth_manager" not in st.session_state:
        st.session_state.auth_manager = AuthenticationManager()
    if "security_manager" not in st.session_state:
        st.session_state.security_manager = DataSecurityManager()
    if "compliance_manager" not in st.session_state:
        st.session_state.compliance_manager = ComplianceManager()


def sidebar_configuration():
    """Configure sidebar with settings"""
    st.sidebar.title("⚙️ Configuration")
    
    st.sidebar.markdown("### LLM Provider")
    llm_choice = st.sidebar.radio(
        "Select LLM Provider:",
        ["Gemini", "OpenAI"],
        label_visibility="collapsed"
    )
    
    # Get API key based on selection
    if llm_choice == "Gemini":
        api_key = st.sidebar.text_input(
            "Gemini API Key:",
            value=GEMINI_API_KEY,
            type="password",
            key="gemini_key"
        )
        provider = "gemini"
    else:
        api_key = st.sidebar.text_input(
            "OpenAI API Key:",
            value=OPENAI_API_KEY,
            type="password",
            key="openai_key"
        )
        provider = "openai"
    
    if api_key:
        st.session_state.llm_provider = LLMFactory.get_provider(provider, api_key)
        st.sidebar.success(f"✓ {llm_choice} configured")
    else:
        st.sidebar.warning(f"⚠️ {llm_choice} API Key required")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.info(
        "AI Legal Assistant helps you understand contracts, "
        "compliance policies, and regulatory frameworks using "
        "advanced NLP and LLM technology."
    )


def document_upload_section():
    """Handle document upload and processing"""
    st.header("📄 Document Upload & Processing")
    
    uploaded_file = st.file_uploader(
        "Upload a legal document (PDF, DOCX, TXT, PNG, JPG)",
        type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
        help="Supported formats: PDF, DOCX, TXT, PNG, JPG"
    )
    
    if uploaded_file:
        with st.spinner("Processing document..."):
            result = st.session_state.doc_processor.process_uploaded_file(uploaded_file)
        
        if "error" in result:
            st.error(result["error"])
        else:
            st.session_state.extracted_text = result["text"]
            st.success("✓ Document processed successfully!")
            
            # Display document info
            col1, col2 = st.columns(2)
            with col1:
                st.metric("File Type", result["file_type"])
            with col2:
                st.metric("Text Length", f"{len(result['text'])} characters")
            
            # Show preview
            with st.expander("Preview Extracted Text"):
                st.text_area(
                    "Extracted Content:",
                    value=result["text"][:500] + "..." if len(result["text"]) > 500 else result["text"],
                    height=200,
                    disabled=True
                )


def analysis_section():
    """Perform various analyses on extracted text"""
    if not st.session_state.extracted_text:
        st.warning("Please upload a document first to perform analysis.")
        return
    
    st.header("🔍 Document Analysis")
    
    tabs = st.tabs([
        "Contract Analysis",
        "Compliance Check",
        "Term Explanation",
        "NLP Insights",
        "Risk Assessment"
    ])
    
    # Tab 1: Contract Analysis
    with tabs[0]:
        st.subheader("Contract Analysis")
        query = st.text_input(
            "Ask a specific question about the contract (optional):",
            placeholder="e.g., What are the termination clauses?"
        )
        
        if st.button("Analyze Contract", key="analyze_btn"):
            if not st.session_state.llm_provider:
                st.error("Please configure an LLM provider in the sidebar first.")
            else:
                with st.spinner("Analyzing contract..."):
                    analysis = st.session_state.llm_provider.analyze_contract(
                        st.session_state.extracted_text,
                        query
                    )
                st.markdown("### Analysis Result")
                st.write(analysis)
    
    # Tab 2: Compliance Check
    with tabs[1]:
        st.subheader("Compliance Check")
        framework = st.selectbox(
            "Select Regulatory Framework:",
            [
                "GDPR",
                "CCPA",
                "HIPAA",
                "SOX",
                "PCI-DSS",
                "Custom"
            ]
        )
        
        if framework == "Custom":
            framework = st.text_input("Specify framework:")
        
        if st.button("Check Compliance", key="compliance_btn"):
            if not st.session_state.llm_provider:
                st.error("Please configure an LLM provider in the sidebar first.")
            else:
                with st.spinner(f"Checking compliance with {framework}..."):
                    compliance = st.session_state.llm_provider.check_compliance(
                        st.session_state.extracted_text,
                        framework
                    )
                st.markdown("### Compliance Result")
                st.write(compliance)
    
    # Tab 3: Term Explanation
    with tabs[2]:
        st.subheader("Explain Legal Terms")
        terms_input = st.text_input(
            "Enter legal terms (comma-separated):",
            placeholder="e.g., indemnification, breach, consideration"
        )
        
        if st.button("Explain Terms", key="explain_btn"):
            if not st.session_state.llm_provider:
                st.error("Please configure an LLM provider in the sidebar first.")
            elif not terms_input:
                st.error("Please enter at least one term.")
            else:
                terms = [t.strip() for t in terms_input.split(",")]
                with st.spinner("Explaining terms..."):
                    explanation = st.session_state.llm_provider.explain_terms(terms)
                st.markdown("### Explanations")
                st.write(explanation)
    
    # Tab 4: NLP Insights
    with tabs[3]:
        st.subheader("NLP Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Extract Entities", key="entities_btn"):
                entities = st.session_state.nlp_analyzer.extract_key_entities(
                    st.session_state.extracted_text
                )
                st.markdown("#### Key Entities Found")
                for entity_type, values in entities.items():
                    st.write(f"**{entity_type.title()}:**")
                    for value in values[:5]:  # Show first 5
                        st.write(f"- {value}")
        
        with col2:
            if st.button("Extract Clauses", key="clauses_btn"):
                clauses = st.session_state.nlp_analyzer.extract_clauses(
                    st.session_state.extracted_text
                )
                st.markdown("#### Identified Clauses")
                for clause_type, content in clauses.items():
                    st.write(f"**{clause_type.replace('_', ' ').title()}:**")
                    st.write(f"Found {len(content)} instance(s)")
        
        if st.button("Calculate Complexity", key="complexity_btn"):
            complexity = st.session_state.nlp_analyzer.calculate_document_complexity(
                st.session_state.extracted_text
            )
            st.markdown("#### Document Complexity Metrics")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Word Count", complexity["word_count"])
            with col2:
                st.metric("Sentence Count", complexity["sentence_count"])
            with col3:
                st.metric("Paragraph Count", complexity["paragraph_count"])
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Avg Word Length", complexity["avg_word_length"])
            with col2:
                st.metric("Readability", complexity["readability"])
            
            st.metric("Complexity Score", complexity["complexity_score"])
    
    # Tab 5: Risk Assessment
    with tabs[4]:
        st.subheader("Risk Assessment")
        
        if st.button("Assess Risks", key="risk_btn"):
            risks = st.session_state.nlp_analyzer.identify_risks(
                st.session_state.extracted_text
            )
            
            if risks:
                st.markdown("#### Identified Risks")
                for risk in risks:
                    severity_color = "🔴" if risk["severity"] == "High" else "🟡"
                    st.warning(
                        f"{severity_color} **{risk['type'].title()}** ({risk['severity']})\n\n"
                        f"{risk['description']}"
                    )
            else:
                st.success("No obvious risks detected in the document.")


def main():
    """Main application flow"""
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.title(f"{STREAMLIT_PAGE_ICON} AI Legal Assistant")
    st.markdown(
        "Your intelligent assistant for understanding legal contracts, "
        "compliance policies, and regulatory frameworks."
    )
    st.markdown("---")
    
    # Sidebar configuration
    sidebar_configuration()
    
    # Main content tabs
    main_tabs = st.tabs([
        "📄 Document Analysis",
        "💬 Legal Chatbot",
        "⚖️ Risk Assessment",
        "📋 Document Generator",
        "🔍 Case Law Search",
        "🌐 Multilingual Support",
        "Help & Documentation"
    ])
    
    with main_tabs[0]:
        document_analysis_section()
    
    with main_tabs[1]:
        chatbot_section()
    
    with main_tabs[2]:
        risk_assessment_section()
    
    with main_tabs[3]:
        document_generation_section()
    
    with main_tabs[4]:
        case_law_section()
    
    with main_tabs[5]:
        multilingual_section()
    
    with main_tabs[6]:
        help_section()


if __name__ == "__main__":
    main()
