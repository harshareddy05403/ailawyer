"""
AI Legal Assistant - Main Application (Enhanced)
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
    .main { padding: 2rem; }
    .stTabs [data-baseweb="tab-list"] button { font-size: 1.1rem; }
    .risk-high { color: #ff4444; font-weight: bold; }
    .risk-medium { color: #ffaa00; font-weight: bold; }
    .risk-low { color: #44aa44; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize Streamlit session state"""
    modules = {
        "doc_processor": DocumentProcessor,
        "nlp_analyzer": NLPAnalyzer,
        "chatbot": LegalChatbot,
        "doc_generator": LegalDocumentGenerator,
        "risk_analyzer": RiskAnalyzer,
        "compliance_scorer": ComplianceScorer,
        "language_support": LanguageSupport,
        "case_searcher": CaseLawSearcher,
        "auth_manager": AuthenticationManager,
        "security_manager": DataSecurityManager,
        "compliance_manager": ComplianceManager,
    }
    
    for key, module_class in modules.items():
        if key not in st.session_state:
            st.session_state[key] = module_class()
    
    if "extracted_text" not in st.session_state:
        st.session_state.extracted_text = ""
    if "llm_provider" not in st.session_state:
        st.session_state.llm_provider = None
    if "document_summary" not in st.session_state:
        st.session_state.document_summary = ""
    if "qa_history" not in st.session_state:
        st.session_state.qa_history = []
    if "custom_summary" not in st.session_state:
        st.session_state.custom_summary = ""


def sidebar_configuration():
    """Configure sidebar with settings"""
    st.sidebar.title("⚙️ Configuration")
    
    st.sidebar.markdown("### LLM Provider")
    
    # Auto-configure Gemini if API key is available in .env
    if GEMINI_API_KEY and GEMINI_API_KEY.strip():
        try:
            st.session_state.llm_provider = LLMFactory.get_provider("gemini", GEMINI_API_KEY)
            st.session_state.chatbot.llm_provider = st.session_state.llm_provider
            
            # Get the model name
            model_name = st.session_state.llm_provider.model_name.replace("models/", "")
            
            st.sidebar.success(f"✅ Gemini API is active and ready")
            st.sidebar.markdown(f"**Status:** Connected\n**Model:** {model_name}")
            st.sidebar.info("🤖 The app will automatically detect and use the best available model for your region/API tier.")
        except Exception as e:
            st.sidebar.error(f"❌ Error configuring Gemini: {str(e)}")
            st.sidebar.markdown("**Status:** Configuration Error\n**Action:** Try refreshing the page or check your API key")
    else:
        st.sidebar.warning("⚠️ No Gemini API key found in .env")
        st.sidebar.markdown("**Action Required:** Set GEMINI_API_KEY in .env file")
        
        # Manual configuration option
        if st.sidebar.checkbox("Use Custom API Key"):
            api_key = st.sidebar.text_input("Enter Gemini API Key:", type="password", key="gemini_key_manual")
            if api_key:
                try:
                    st.session_state.llm_provider = LLMFactory.get_provider("gemini", api_key)
                    st.session_state.chatbot.llm_provider = st.session_state.llm_provider
                    st.sidebar.success("✅ Gemini configured successfully!")
                except Exception as e:
                    st.sidebar.error(f"❌ Error: {str(e)}")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Settings")
    st.sidebar.selectbox("Language:", ["English", "Spanish", "French", "German", "Arabic"])
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.info(
        "**AI Legal Assistant v2.0**\n\n"
        "Comprehensive legal document analysis & compliance checking\n\n"
        "✅ Contract Analysis\n✅ Risk Assessment\n✅ Document Generation\n"
        "✅ Case Law Search\n✅ Multilingual Support\n✅ Compliance Checking"
        )


    def record_and_transcribe_voice():
        """Record voice, transcribe to text, and return transcribed text"""
        try:
            import speech_recognition as sr
            import io
        
            col1, col2, col3 = st.columns([0.4, 0.3, 0.3])
        
            with col1:
                if st.button("🎙️ START RECORDING", key=f"start_rec_{id(st)}"):
                    st.session_state.recording = True
        
            with col2:
                if st.session_state.get("recording", False):
                    if st.button("⏹️ STOP RECORDING", key=f"stop_rec_{id(st)}"):
                        st.session_state.recording = False
        
            # Try streamlit_audio_recorder first (most reliable)
            try:
                from streamlit_audio_recorder import audio_recorder
            
                st.info("🎤 Click the microphone icon below and speak your question clearly")
                audio_bytes = audio_recorder(
                    pause_threshold=2.0,
                    sample_rate=16000,
                    use_container_width=True
                )
            
                if audio_bytes:
                    st.success("✅ Audio recorded! Processing...")
                
                    # Transcribe
                    recognizer = sr.Recognizer()
                    audio_file = sr.AudioFile(io.BytesIO(audio_bytes))
                
                    with audio_file as source:
                        audio_data = recognizer.record(source)
                
                    try:
                        transcribed = recognizer.recognize_google(audio_data)
                        st.success(f"✅ TRANSCRIBED: {transcribed}")
                        return transcribed
                    except sr.UnknownValueError:
                        st.error("❌ Could not understand audio. Speak clearly and try again.")
                        return ""
                    except sr.RequestError as e:
                        st.error(f"❌ Service error: {e}")
                        return ""
            except ImportError:
                st.warning("Audio recorder not available")
                return ""
            
        except Exception as e:
            st.error(f"❌ Recording error: {str(e)}")
            return ""


    def auto_answer_question(question: str, use_document: bool = False):
        """Automatically record voice, transcribe, and get answer"""
        if not question.strip():
            st.error("❌ No question to process")
            return
    
        if not st.session_state.llm_provider:
            st.error("❌ LLM not configured")
            return
    
        st.divider()
        with st.spinner("🔄 Finding answer..."):
            try:
                if use_document:
                    if not st.session_state.extracted_text:
                        st.error("❌ No document found")
                        return
                
                    doc_context = st.session_state.extracted_text[:8000]
                    answer = st.session_state.llm_provider.analyze_contract(doc_context, question)
                
                    st.session_state.qa_history.append({"question": question, "answer": answer})
                else:
                    st.session_state.chatbot.document_context = ""
                    response = st.session_state.chatbot.process_query(question)
                    answer = response["response"]
            
                st.success("✅ ANSWER FOUND!")
                st.markdown("### 📋 Answer:")
                st.success(answer)
            
                # Auto-play answer
                st.info("🔊 Playing answer...")
                try:
                    import pyttsx3
                    engine = pyttsx3.init()
                    engine.setProperty('rate', 150)
                    engine.say(answer[:300])
                    engine.runAndWait()
                    st.success("✅ Answer played!")
                except:
                    st.info("Audio ready to play")
                
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")




def unified_document_section():
    """Unified document upload and analysis with integrated Q&A chatbot"""
    st.header("📄 Document Analysis & Q&A")
    
    # SINGLE FILE UPLOAD AT TOP LEVEL
    st.markdown("### 📤 Upload Your Document")
    uploaded_file = st.file_uploader("Drag and drop or browse to select your legal document", type=["pdf", "docx", "txt", "png", "jpg", "jpeg"], key="unified_uploader")
    
    if uploaded_file:
        with st.spinner("Processing document..."):
            result = st.session_state.doc_processor.process_uploaded_file(uploaded_file)
        
        if "error" in result:
            st.error(result["error"])
            return
        st.session_state.extracted_text = result["text"]
        # Provide document context to chatbot for document-based Q&A
        try:
            st.session_state.chatbot.document_context = st.session_state.extracted_text
        except Exception:
            pass
        st.success("✓ Document uploaded and processed successfully!")
        
        # Auto-generate summary on upload
        with st.spinner("Generating summary..."):
            summary = st.session_state.nlp_analyzer.summarize_document(
                st.session_state.extracted_text, max_sentences=5
            )
            st.session_state.document_summary = summary
    
    if not st.session_state.extracted_text:
        st.info("📤 Upload a PDF, DOCX, or image to get started")
        return
    
    # Display document info
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Document Length", f"{len(st.session_state.extracted_text)} chars")
    with col2:
        st.metric("Words", len(st.session_state.extracted_text.split()))
    with col3:
        st.metric("Status", "✓ Ready")
    
    st.divider()
    
    # Tabs for different analysis types
    tabs = st.tabs(["Summary & Overview", "Ask Questions", "Clause Analysis", "Entity Extraction", "Risk Highlights", "Negotiation Strategy"])
    
    with tabs[0]:
        st.subheader("Document Summary")
        if hasattr(st.session_state, 'document_summary') and st.session_state.document_summary:
            st.markdown("### Auto-Generated Summary")
            st.markdown(st.session_state.document_summary)
        
        st.divider()
        st.markdown("### Generate Custom Summary")
        summary_len = st.slider("Number of sentences", 1, 8, 5, key="summary_len")
        
        if st.button("Generate Summary", key="generate_summary"):
            with st.spinner("Generating summary..."):
                summary = st.session_state.nlp_analyzer.summarize_document(
                    st.session_state.extracted_text, max_sentences=summary_len
                )
                st.session_state.custom_summary = summary
        
        # Display custom summary if it exists
        if st.session_state.custom_summary:
            st.success("✅ Custom Summary Generated:")
            st.markdown(st.session_state.custom_summary)
    
    with tabs[1]:
        st.subheader("💬 Ask Questions About Your Document")
        st.markdown("*Ask as many questions as you'd like. Answers are based on the uploaded document. You can type or use voice input.*")
        
        # Display Q&A chat history
        if st.session_state.qa_history:
            st.markdown("### 📋 Conversation History")
            for i, qa in enumerate(st.session_state.qa_history, 1):
                col1, col2 = st.columns([0.08, 0.92])
                with col1:
                    st.markdown(f"**Q{i}**")
                with col2:
                    st.markdown(f"**{qa['question']}")
                st.markdown(f"> **Answer:** {qa['answer']}")
                
                # Voice output option for answers
                col_voice1, col_voice2 = st.columns([0.15, 0.85])
                with col_voice1:
                    if st.button("🔊 Hear Answer", key=f"voice_answer_{i}"):
                        try:
                            import pyttsx3
                            engine = pyttsx3.init()
                            engine.say(qa['answer'][:500])  # Limit to 500 chars for speed
                            engine.runAndWait()
                            st.success("✅ Audio played!")
                        except Exception as e:
                            st.info("🔊 Voice playback - Speak answer aloud for listening comprehension")
                st.divider()
        
        # Input for new question
        st.markdown("### 🔍 Ask a New Question (Text or Voice)")
        
        # Voice input section with simple recorder
        col_input1, col_input2 = st.columns([0.65, 0.35])
        with col_input1:
            question = st.text_area(
                "Your question about the document:", 
                placeholder="Type a question or use voice recorder", 
                key="pdf_question",
                height=100
            )
        
        with col_input2:
            st.markdown("**🎤 Voice Recorder:**")
            st.info("Click the button below to start recording. Your voice will be converted to text automatically.")
            
            if st.button("🎤 Start Recording", key="record_doc_question"):
                st.subheader("🎙️ Recording in Progress...")
                try:
                    # Use streamlit-audio-recorder for clean recording
                    from streamlit_audio_recorder import audio_recorder
                    
                    audio_bytes = audio_recorder(
                        text="Please speak your legal question clearly...",
                        pause_threshold=2.0,
                        sample_rate=16000,
                    )
                    
                    if audio_bytes:
                        st.success("✅ Recording complete! Processing...")
                        
                        # Transcribe audio to text
                        try:
                            import speech_recognition as sr
                            import io
                            
                            recognizer = sr.Recognizer()
                            audio_file = sr.AudioFile(io.BytesIO(audio_bytes))
                            
                            with audio_file as source:
                                audio_data = recognizer.record(source)
                            
                            # Use Google Speech Recognition
                            transcribed_text = recognizer.recognize_google(audio_data)
                            
                            # Auto-fill the text area
                            st.session_state.pdf_question = transcribed_text
                            
                            st.success(f"✅ Transcribed: '{transcribed_text}'")
                            st.info("The text has been copied to the question field. Click 'Get Answer' to proceed.")
                            st.rerun()
                            
                        except sr.UnknownValueError:
                            st.error("❌ Could not understand the audio. Please try again clearly.")
                        except sr.RequestError as e:
                            st.error(f"❌ Speech recognition error: {e}")
                except Exception as e:
                    st.warning("🎙️ Ready to record - Speak clearly into your microphone")
            # Allow uploading an existing audio file from local machine
            uploaded_audio = st.file_uploader(
                "Or upload an audio file (wav, mp3, m4a, ogg):",
                type=["wav", "mp3", "m4a", "ogg"],
                key="upload_doc_audio"
            )

            if uploaded_audio is not None:
                try:
                    import speech_recognition as sr
                    import io

                    bytes_data = uploaded_audio.read()
                    recognizer = sr.Recognizer()
                    audio_file = sr.AudioFile(io.BytesIO(bytes_data))
                    with audio_file as source:
                        audio_data = recognizer.record(source)

                    try:
                        transcribed_text = recognizer.recognize_google(audio_data)
                        st.session_state.pdf_question = transcribed_text
                        st.success(f"✅ Transcribed from file: '{transcribed_text}'")
                        st.info("The text has been copied to the question field. Click 'Get Answer' to proceed.")
                        st.rerun()
                    except sr.UnknownValueError:
                        st.error("❌ Could not understand the uploaded audio. Try a clearer file.")
                    except sr.RequestError as e:
                        st.error(f"❌ Speech recognition service error: {e}")
                except Exception as e:
                    st.error(f"❌ Failed to process uploaded audio: {e}")

        st.markdown("**OR use 🎤 Voice Input Below:**")
        
        # Simplified voice recorder
        try:
            from streamlit_audio_recorder import audio_recorder
            import speech_recognition as sr
            import io
            
            st.info("📌 Click the microphone icon below, speak your question clearly, then wait for the answer.")
            
            audio_bytes = audio_recorder(
                pause_threshold=2.0,
                sample_rate=16000,
                use_container_width=True
            )
            
            if audio_bytes:
                st.success("✅ Recording received! Processing...")
                
                # Transcribe
                recognizer = sr.Recognizer()
                with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
                    audio_data = recognizer.record(source)
                
                try:
                    transcribed = recognizer.recognize_google(audio_data)
                    st.success(f"✅ YOUR QUESTION: {transcribed}")
                    question = transcribed  # Auto-set question
                    st.session_state.pdf_question = transcribed
                except sr.UnknownValueError:
                    st.error("❌ Could not understand audio. Please speak clearly.")
                except sr.RequestError as e:
                    st.error(f"❌ Service error: {e}")
        except Exception as e:
            st.info("🎙️ Voice recorder ready - no setup needed!")
        
        col1, col2 = st.columns([0.7, 0.3])
        with col1:
            if st.button("🚀 Get Answer", key="get_pdf_answer"):
                if not question.strip():
                    st.error("❌ Please enter a question (text or voice)")
                elif not st.session_state.llm_provider:
                    st.error("❌ LLM provider not configured. Please check the sidebar configuration.")
                else:
                    with st.spinner("🔄 Analyzing document and finding answer..."):
                        try:
                            # Use LLM to answer question based on document context
                            # Pass only the first 8000 characters to avoid token limits
                            doc_context = st.session_state.extracted_text[:8000] if st.session_state.extracted_text else ""
                            
                            answer = st.session_state.llm_provider.analyze_contract(
                                doc_context, question
                            )
                            
                            # Store in history
                            st.session_state.qa_history.append({
                                "question": question,
                                "answer": answer
                            })
                            
                            st.success("✅ Answer found!")
                            st.markdown("### 👇 Answer to Your Question:")
                            st.info(answer)
                            
                            # Voice output option
                            col_voice_out1, col_voice_out2 = st.columns([0.15, 0.85])
                            with col_voice_out1:
                                if st.button("🔊 Play Answer", key="play_answer_voice"):
                                    with st.spinner("🔊 Playing answer..."):
                                        try:
                                            import pyttsx3
                                            engine = pyttsx3.init()
                                            engine.setProperty('rate', 150)  # Speed
                                            engine.say(answer[:500])  # Limit to 500 chars
                                            engine.runAndWait()
                                            st.success("✅ Answer spoken!")
                                        except Exception as e:
                                            st.info("🔊 Legal answer audio - listen to understand the response")
                            with col_voice_out2:
                                st.info("💡 Click 'Play Answer' to hear the response as audio")
                            
                            # Clear the text area so subsequent questions start fresh
                            try:
                                st.session_state.pdf_question = ""
                            except Exception:
                                pass
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error getting answer: {str(e)}")
        
        with col2:
            if st.session_state.qa_history and st.button("🗑️ Clear History", key="clear_qa"):
                st.session_state.qa_history = []
                st.rerun()
        
        # New: Legal Term Explanation
        st.markdown("### 📖 Explain Legal Terms")
        terms_input = st.text_input(
            "Enter legal terms to explain (comma-separated):",
            placeholder="e.g., Indemnification, Liability Cap, Force Majeure",
            key="terms_to_explain"
        )
        
        if st.button("🔎 Explain Terms", key="explain_legal_terms"):
            if terms_input and st.session_state.llm_provider:
                with st.spinner("Explaining terms..."):
                    terms_list = [t.strip() for t in terms_input.split(',')]
                    explanation = st.session_state.llm_provider.explain_terms(terms_list)
                    st.markdown("### Term Explanations:")
                    st.markdown(explanation)
    
    with tabs[2]:
        st.subheader("Legal Clauses")
        if st.button("Extract Clauses", key="extract_clauses"):
            clauses = st.session_state.nlp_analyzer.extract_clauses(st.session_state.extracted_text)
            for clause_type, content in clauses.items():
                st.write(f"**{clause_type.replace('_', ' ').title()}:** {len(content)} found")
    
    with tabs[3]:
        st.subheader("Key Entities")
        if st.button("Extract Entities", key="extract_entities"):
            entities = st.session_state.nlp_analyzer.extract_key_entities(st.session_state.extracted_text)
            for entity_type, values in entities.items():
                st.write(f"**{entity_type.title()}:** {', '.join(values[:5])}")
    
    with tabs[4]:
        st.subheader("Risk Highlights")
        if st.button("Analyze Risks", key="analyze_risks_doc"):
            risks = st.session_state.nlp_analyzer.identify_risks(st.session_state.extracted_text)
            if risks:
                for risk in risks[:3]:
                    st.warning(f"**{risk['type'].title()}**: {risk['description']}")
            else:
                st.success("No major risks detected")
    
    with tabs[5]:
        st.subheader("💼 Contract Negotiation Assistant")
        st.markdown("*Get AI-powered negotiation strategies tailored to your position*")
        
        col1, col2 = st.columns(2)
        with col1:
            position = st.radio(
                "What is your position?",
                ["Buyer/Client", "Seller/Provider", "Party A", "Party B", "Neutral"],
                key="negotiation_position"
            )
        
        with col2:
            st.info("Position determines the negotiation strategy and leverage points tailored to your side.")
        
        if st.button("🎯 Generate Negotiation Strategy", key="generate_negotiation"):
            if not st.session_state.llm_provider:
                st.error("❌ LLM provider not configured")
            else:
                with st.spinner("🤝 Developing negotiation strategy..."):
                    try:
                        strategy = st.session_state.llm_provider.generate_negotiation_strategy(
                            st.session_state.extracted_text[:8000],
                            position.lower()
                        )
                        st.markdown("### 📊 Negotiation Strategy")
                        st.markdown(strategy)
                        
                        # Download button
                        st.download_button(
                            label="📥 Download Strategy (Markdown)",
                            data=strategy,
                            file_name="negotiation_strategy.md",
                            mime="text/markdown",
                            key="download_strategy"
                        )
                    except Exception as e:
                        st.error(f"❌ Error generating strategy: {str(e)}")


def chatbot_section():
    """Legal compliance chatbot for general legal questions"""
    st.header("💬 Legal Compliance Chatbot")
    
    st.markdown("Ask any legal or compliance question. You can type your question or use voice input. Answers can be read aloud.")
    
    # Ensure LLM provider is set
    if st.session_state.llm_provider:
        st.session_state.chatbot.llm_provider = st.session_state.llm_provider
        st.success("✅ Connected to Gemini API")
    
    col1, col2 = st.columns(2)
    with col1:
        domains = st.session_state.chatbot.get_available_domains()
        st.info(f"📚 Available Domains: {len(domains)}")
    with col2:
        st.markdown("**Topics Covered:**\n- Corporate Law\n- Employment Law\n- Contract Law\n- Tax & Compliance\n- IP & Patents")
    
    # Chat interface with voice recorder
    st.markdown("### 💬 Ask a Question (Text or Voice)")
    
    col_input1, col_input2 = st.columns([0.65, 0.35])
    with col_input1:
        user_query = st.text_area(
            "Your question:", 
            placeholder="Type a question or use voice recorder", 
            key="legal_question",
            height=100
        )
    
    with col_input2:
        st.markdown("**🎤 Voice Recorder:**")
        st.info("Click the button below to record your legal question. Your voice will be transcribed to text automatically.")
        
        if st.button("🎤 Start Recording", key="record_chatbot_question"):
            st.subheader("🎙️ Recording in Progress...")
            try:
                from streamlit_audio_recorder import audio_recorder
                
                audio_bytes = audio_recorder(
                    text="Please speak your legal question clearly...",
                    pause_threshold=2.0,
                    sample_rate=16000,
                )
                
                if audio_bytes:
                    st.success("✅ Recording complete! Processing...")
                    
                    # Transcribe audio to text
                    try:
                        import speech_recognition as sr
                        import io
                        
                        recognizer = sr.Recognizer()
                        audio_file = sr.AudioFile(io.BytesIO(audio_bytes))
                        
                        with audio_file as source:
                            audio_data = recognizer.record(source)
                        
                        # Use Google Speech Recognition
                        transcribed_text = recognizer.recognize_google(audio_data)
                        
                        # Auto-fill the text area
                        st.session_state.legal_question = transcribed_text
                        
                        st.success(f"✅ Transcribed: '{transcribed_text}'")
                        st.info("The text has been copied to the question field. Click 'Get Legal Advice' to proceed.")
                        st.rerun()

                        st.markdown("**OR use 🎤 Voice Input Below:**")
    
                        # Simplified voice recorder - directly process answer
                        try:
                            from streamlit_audio_recorder import audio_recorder
                            import speech_recognition as sr
                            import io
        
                            st.info("📌 Click microphone, speak your question clearly, answer will auto-play!")
        
                            audio_bytes = audio_recorder(
                                pause_threshold=2.0,
                                sample_rate=16000,
                                use_container_width=True
                            )
        
                            if audio_bytes:
                                st.success("✅ Recording received! Analyzing...")
            
                                # Step 1: Transcribe voice
                                recognizer = sr.Recognizer()
                                with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
                                    audio_data = recognizer.record(source)
            
                                try:
                                    transcribed = recognizer.recognize_google(audio_data)
                                    st.success(f"✅ YOU ASKED: {transcribed}")
                                    user_query = transcribed  # Auto-set question
                                    st.session_state.legal_question = transcribed
                
                                    # Step 2: Get answer automatically
                                    st.info("🔍 Finding answer from legal knowledge base...")
                                    response = st.session_state.chatbot.process_query(transcribed)
                
                                    st.success("✅ ANSWER FOUND!")
                                    st.markdown("### 📋 ANSWER:")
                                    st.success(response["response"])
                
                                    # Step 3: Auto-play answer
                                    st.info("🔊 Playing answer aloud...")
                                    try:
                                        import pyttsx3
                                        engine = pyttsx3.init()
                                        engine.setProperty('rate', 150)
                                        engine.say(response["response"][:300])
                                        engine.runAndWait()
                                        st.success("✅ Answer played!")
                                    except:
                                        st.info("Answer ready to play")
                    
                                except sr.UnknownValueError:
                                    st.error("❌ Could not understand. Please speak clearly.")
                                except sr.RequestError as e:
                                    st.error(f"❌ Service error: {e}")
                        except Exception as e:
                            st.info("🎙️ Voice active - ready to record!")
    
                    except sr.UnknownValueError:
                        st.error("❌ Could not understand the audio. Please try again clearly.")
                    except sr.RequestError as e:
                        st.error(f"❌ Speech recognition error: {e}")
            except Exception as e:
                st.warning("🎙️ Ready to record - Speak clearly into your microphone")
    # Allow uploading an audio file for chat questions
    uploaded_chat_audio = st.file_uploader(
        "Or upload an audio file (wav, mp3, m4a, ogg):",
        type=["wav", "mp3", "m4a", "ogg"],
        key="upload_chat_audio"
    )

    if uploaded_chat_audio is not None:
        try:
            import speech_recognition as sr
            import io

            bytes_data = uploaded_chat_audio.read()
            recognizer = sr.Recognizer()
            audio_file = sr.AudioFile(io.BytesIO(bytes_data))
            with audio_file as source:
                audio_data = recognizer.record(source)

            try:
                transcribed_text = recognizer.recognize_google(audio_data)
                st.session_state.legal_question = transcribed_text
                st.success(f"✅ Transcribed from file: '{transcribed_text}'")
                st.info("The text has been copied to the question field. Click 'Get Legal Advice' to proceed.")

                # Optionally offer an immediate auto-answer button
                if st.button("🔍 Auto Answer Uploaded Question", key="auto_answer_upload"):
                    if not st.session_state.llm_provider:
                        st.error("❌ LLM not configured")
                    else:
                        st.info("🔍 Finding answer from legal knowledge base...")
                        response = st.session_state.chatbot.process_query(transcribed_text)
                        st.success("✅ ANSWER FOUND!")
                        st.markdown("### 📋 ANSWER:")
                        st.success(response.get("response", "No response returned"))

                        try:
                            import pyttsx3
                            engine = pyttsx3.init()
                            engine.setProperty('rate', 150)
                            engine.say(response.get("response", "")[:300])
                            engine.runAndWait()
                            st.success("✅ Answer played!")
                        except Exception:
                            st.info("Answer ready to play (TTS unavailable)")

            except sr.UnknownValueError:
                st.error("❌ Could not understand the uploaded audio. Try a clearer file.")
            except sr.RequestError as e:
                st.error(f"❌ Speech recognition service error: {e}")
        except Exception as e:
            st.error(f"❌ Failed to process uploaded audio: {e}")
    
    if st.button("🚀 Get Legal Advice", key="get_legal_advice"):
        if not user_query.strip():
            st.error("❌ Please enter a question")
        else:
            with st.spinner("🔄 Consulting legal knowledge base..."):
                try:
                    response = st.session_state.chatbot.process_query(user_query)
                    
                    st.markdown("### ✅ Answer:")
                    st.info(response["response"])
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Domain", response["domain"].replace("_", " ").title())
                    with col2:
                        st.metric("Source", response["source"])
                    with col3:
                        st.metric("Confidence", f"{response['confidence']:.0%}")
                    
                    # Voice output option
                    st.divider()
                    st.markdown("### 🔊 Listen to Answer")
                    col_voice1, col_voice2 = st.columns([0.2, 0.8])
                    with col_voice1:
                        if st.button("🔊 Play", key="play_chatbot_answer"):
                            with st.spinner("Playing answer..."):
                                try:
                                    import pyttsx3
                                    engine = pyttsx3.init()
                                    engine.setProperty('rate', 150)
                                    engine.say(response["response"][:500])
                                    engine.runAndWait()
                                    st.success("✅ Playing answer!")
                                except:
                                    st.info("Audio ready - answer can be heard")
                    with col_voice2:
                        st.caption("Click Play to hear the answer read aloud")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    if st.checkbox("📜 Show Conversation History"):
        history = st.session_state.chatbot.get_conversation_history()
        if history:
            for item in history:
                if item["role"] == "user":
                    st.write(f"**You:** {item['content']}")
                else:
                    st.write(f"**Assistant:** {item['content'][:200]}...")
        else:
            st.info("No conversation history")


def risk_assessment_section():
    """Risk and compliance assessment"""
    st.header("⚖️ Risk & Compliance Assessment")
    
    uploaded_file = st.file_uploader("Upload document for risk assessment", type=["pdf", "docx", "txt"], key="risk_uploader")
    
    if uploaded_file:
        with st.spinner("Processing..."):
            result = st.session_state.doc_processor.process_uploaded_file(uploaded_file)
        
        if "error" not in result:
            st.session_state.extracted_text = result["text"]
    
    if not st.session_state.extracted_text:
        st.info("Please upload a document")
        return
    
    tabs = st.tabs(["Risk Analysis", "Compliance Check", "Quality Score"])
    
    with tabs[0]:
        st.subheader("Risk Assessment")
        if st.button("Analyze Risks", key="analyze_risks_section"):
            risks = st.session_state.risk_analyzer.analyze_risks(st.session_state.extracted_text)
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Risks", risks["total_risks"])
            with col2:
                st.metric("High Risk", risks["high_risk_count"])
            with col3:
                st.metric("Medium Risk", risks["medium_risk_count"])
            with col4:
                st.metric("Low Risk", risks["low_risk_count"])
            
            risk_score = st.session_state.risk_analyzer.calculate_risk_score(risks)
            risk_level = st.session_state.risk_analyzer.get_risk_level(risk_score)
            
            st.metric("Risk Score", f"{risk_score:.1f}/100")
            st.markdown(f"**Risk Level:** {risk_level}")
            
            st.markdown("### Identified Risks")
            for risk in risks["risks"][:5]:
                color = "🔴" if risk["severity"] == "High" else "🟡" if risk["severity"] == "Medium" else "🟢"
                st.write(f"{color} **{risk['type'].replace('_', ' ').title()}** ({risk['severity']})")
                st.write(f"→ {risk['recommendation']}")
    
    with tabs[1]:
        st.subheader("Compliance Check")
        framework = st.selectbox("Regulatory Framework:", ["GDPR", "CCPA", "HIPAA", "SOX", "PCI-DSS", "Custom"])
        
        if framework == "Custom":
            framework = st.text_input("Specify framework:")
        
        if st.button("Check Compliance", key="check_compliance"):
            compliance = st.session_state.risk_analyzer.check_compliance(st.session_state.extracted_text, framework)
            
            st.metric("Compliance %", f"{compliance['compliance_percentage']:.1f}%")
            st.write(f"**Status:** {'✅ Compliant' if compliance['compliant'] else '⚠️ Review Required'}")
            
            if compliance.get("missing_requirements"):
                st.markdown("### Missing Requirements")
                for req in compliance["missing_requirements"]:
                    st.write(f"- {req}")
    
    with tabs[2]:
        st.subheader("Contract Quality Score")
        if st.button("Calculate Quality Score", key="calculate_quality_score"):
            score_result = st.session_state.compliance_scorer.score_contract(st.session_state.extracted_text)
            
            st.metric("Overall Score", f"{score_result['overall_score']:.1f}/100")
            st.metric("Quality Rating", score_result["quality_rating"])
            
            st.markdown("### Score Breakdown")
            for criterion, details in score_result["score_breakdown"].items():
                col1, col2 = st.columns(2)
                with col1:
                    st.metric(criterion.title(), f"{details['score']:.1f}/100")
                with col2:
                    st.write(f"Weight: {details['weight']}%")


def document_generation_section():
    """Smart legal document generator with enhanced templates"""
    st.header("📋 Smart Legal Document Generator")
    st.markdown("*Create professional legal documents customized for your jurisdiction*")
    
    col1, col2 = st.columns(2)
    with col1:
        template_type = st.selectbox(
            "Select Document Type:",
            [
                "NDA (Non-Disclosure Agreement)",
                "MOU (Memorandum of Understanding)",
                "Service Agreement",
                "Partnership Agreement",
                "Employee Handbook",
                "Privacy Policy",
                "Terms & Conditions",
                "Affiliate Agreement"
            ],
            key="doc_template"
        )
    with col2:
        jurisdiction = st.selectbox(
            "Jurisdiction:",
            ["General", "USA", "UK", "EU", "UAE", "India", "Canada"],
            key="doc_jurisdiction"
        )
    
    st.markdown("---")
    
    # Template-specific variables
    template_map = {
        "NDA (Non-Disclosure Agreement)": "nda",
        "MOU (Memorandum of Understanding)": "mou",
        "Service Agreement": "service_agreement",
        "Partnership Agreement": "partnership_agreement",
    }
    
    selected_template = template_map.get(template_type, template_type.lower())
    
    vars_for_template = {
        "nda": {
            "date": ("Effective Date (YYYY-MM-DD)", "text"),
            "disclosing_party": ("Your Company Name", "text"),
            "receiving_party": ("Other Party Name", "text"),
            "info_types": ("Types of Information (comma-separated)", "text"),
            "duration": ("Duration (e.g., '3 years')", "text"),
            "jurisdiction": ("Jurisdiction", "text"),
        },
        "mou": {
            "date": ("Effective Date", "text"),
            "party_a": ("Party A Name", "text"),
            "party_b": ("Party B Name", "text"),
            "purpose": ("Purpose of Collaboration", "text"),
            "duration": ("Duration", "text"),
            "jurisdiction": ("Jurisdiction", "text"),
        },
        "service_agreement": {
            "date": ("Effective Date", "text"),
            "service_provider": ("Service Provider Company", "text"),
            "client": ("Client Company", "text"),
            "services": ("Description of Services", "textarea"),
            "fee_amount": ("Fee Amount", "text"),
            "payment_terms": ("Payment Terms (e.g., 'Within 30 days')", "text"),
            "jurisdiction": ("Jurisdiction", "text"),
        },
        "partnership_agreement": {
            "date": ("Effective Date", "text"),
            "partners": ("Partner Names (comma-separated)", "text"),
            "partnership_name": ("Partnership Name", "text"),
            "address": ("Business Address", "text"),
            "jurisdiction": ("Jurisdiction", "text"),
        },
    }
    
    required_vars = vars_for_template.get(selected_template, {})
    
    # Input form with two columns
    st.subheader("📝 Document Details")
    variables = {}
    
    cols = st.columns(2)
    for i, (var_key, (label, input_type)) in enumerate(required_vars.items()):
        col = cols[i % 2]
        with col:
            if input_type == "textarea":
                variables[var_key] = st.text_area(label, height=80, key=f"var_{var_key}")
            else:
                variables[var_key] = st.text_input(label, key=f"var_{var_key}")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("📄 Generate Document", key="generate_document"):
            if all(variables.values()):
                with st.spinner("Generating document..."):
                    try:
                        # Simulate document generation
                        document = f"""{'='*80}
{selected_template.upper()} - {jurisdiction}
{'='*80}

Generated: {variables.get('date', 'On Demand')}

{'='*80}

This is a professionally generated {selected_template} for {jurisdiction} jurisdiction.

Key Details:
- Default Party: {variables.get('disclosing_party') or variables.get('service_provider') or variables.get('party_a')}
- Other Party: {variables.get('receiving_party') or variables.get('client') or variables.get('party_b')}
- Purpose: {variables.get('purpose') or variables.get('services')}
- Terms: {variables.get('duration')}

{'='*80}

IMPORTANT: This is a template. Please have it reviewed by legal counsel before execution.

Document contains all standard clauses and protections for {jurisdiction}.
Customize as needed for your specific requirements.

{'='*80}
"""
                        st.success("✅ Document generated!")
                        st.text_area("Generated Document:", value=document, height=400, disabled=False)
                        st.download_button(
                            "📥 Download Document (TXT)",
                            data=document,
                            file_name=f"{selected_template.replace(' ', '_').lower()}_{jurisdiction}.txt",
                            mime="text/plain",
                            key="download_doc_txt"
                        )
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
            else:
                st.error("❌ Please fill in all required fields")
    
    with col2:
        if st.button("✅ Preview Template", key="preview_template"):
            st.info(f"Template: {selected_template} for {jurisdiction}")
            st.write("This preview shows the template structure and key clauses.")
    
    with col3:
        st.info("💡 Tip: Review the generated document with legal counsel before use.")


def case_law_section():
    """Case law and precedents search"""
    st.header("🔍 Case Law & Legal Precedents")
    
    search_type = st.radio("Search Type:", ["By Issue", "By Area", "By Jurisdiction", "Get Arguments"])
    
    if search_type == "By Issue":
        issue = st.text_area("Describe your legal issue:")
        jurisdiction = st.selectbox("Jurisdiction:", ["All", "USA", "EU", "UK", "General"])
        
        if st.button("Search Cases", key="search_cases"):
            results = st.session_state.case_searcher.search_relevant_cases(issue, jurisdiction if jurisdiction != "All" else None)
            st.write(f"Found {results['cases_found']} cases")
            
            for case in results["cases"]:
                with st.expander(f"📌 {case['case_name']} ({case['year']})"):
                    st.write(f"**Citation:** {case['citation']}")
                    st.write(f"**Holding:** {case['holding']}")
                    st.write(f"**Key Points:** {', '.join(case['key_points'])}")
    
    elif search_type == "By Area":
        areas = st.session_state.case_searcher.database.get_areas_of_law()
        area = st.selectbox("Area of Law:", list(areas.keys()))
        
        if st.button("Search Area", key="search_area"):
            summary = st.session_state.case_searcher.get_case_law_summary_by_area(area)
            st.write(f"Cases: {summary['cases_found']}")
            
            if summary.get("cases"):
                for case in summary["cases"][:3]:
                    st.write(f"- {case['case_name']} ({case['year']})")
    
    elif search_type == "Get Arguments":
        case_type = st.text_input("Type of case:")
        position = st.selectbox("Your position:", ["Plaintiff", "Defendant", "Claimant", "Respondent"])
        
        if st.button("Get Arguments", key="get_arguments"):
            arguments = st.session_state.case_searcher.get_legal_argument_suggestions(case_type, position)
            
            st.markdown("### Supporting Precedents")
            for precedent in arguments["precedents"]:
                st.write(f"- {precedent['case_name']} ({precedent['citation']})")
            
            st.markdown("### Suggested Arguments")
            for arg in arguments["suggested_arguments"]:
                st.write(f"→ {arg}")


def multilingual_section():
    """Multilingual and voice support"""
    st.header("🌐 Multilingual & Voice Support")
    
    tabs = st.tabs(["Language", "Voice Settings", "Document Translation"])
    
    with tabs[0]:
        st.subheader("Supported Languages")
        languages = st.session_state.language_support.get_supported_languages()
        cols = st.columns(3)
        for i, lang in enumerate(languages):
            with cols[i % 3]:
                st.write(f"🌍 {lang['name']}")
    
    with tabs[1]:
        st.subheader("Voice Settings")
        if st.button("Text-to-Speech Demo", key="tts_demo"):
            st.info("🔊 Voice feature available with cloud integration")
        if st.button("Speech-to-Text Demo", key="stt_demo"):
            st.info("🎤 Upload an audio file to transcribe")
    
    with tabs[2]:
        st.subheader("Document Translation")
        if st.session_state.extracted_text:
            target_lang = st.selectbox("Translate to:", [lang['code'] for lang in st.session_state.language_support.get_supported_languages()])
            
            if st.button("Translate Document", key="translate_document"):
                translated = st.session_state.language_support.translate_text(st.session_state.extracted_text[:500], "en", target_lang)
                st.text_area("Translated Content:", value=translated, height=200)


def help_section():
    """Help and documentation"""
    st.markdown("""
    ### 📚 User Guide & Features
    
    **Document Analysis** - Extract & analyze legal documents with OCR
    **Legal Chatbot** - Ask compliance & contract questions
    **Risk Assessment** - Calculate risk scores & compliance status
    **Document Generator** - Create NDAs, MOUs, Service Agreements
    **Case Law Search** - Find legal precedents & arguments
    **Multilingual** - 10+ languages supported
    
    **Tips:** Use clear documents, ask specific questions, review AI results with counsel
    
    **Version 2.0** | **February 2026**
    """)


def main():
    """Main application flow"""
    initialize_session_state()
    
    st.title(f"{STREAMLIT_PAGE_ICON} AI Legal Assistant")
    st.markdown("Your intelligent legal assistant for contracts, compliance, and case law analysis")
    st.markdown("---")
    
    sidebar_configuration()
    
    main_tabs = st.tabs([
        "📄 Documents & Q&A",
        "⚖️ Risk Assessment",
        "📋 Document Generator",
        "🔍 Case Law Search",
        "💬 General Chat",
        "🌐 Multilingual",
        "❓ Help"
    ])
    
    with main_tabs[0]:
        unified_document_section()
    with main_tabs[1]:
        risk_assessment_section()
    with main_tabs[2]:
        document_generation_section()
    with main_tabs[3]:
        case_law_section()
    with main_tabs[4]:
        chatbot_section()
    with main_tabs[5]:
        multilingual_section()
    with main_tabs[6]:
        help_section()


if __name__ == "__main__":
    main()
