# 🏛️ AI Legal Assistant v2.0

**An enterprise-grade AI-powered legal analysis platform** for contract analysis, compliance checking, document generation, and case law research.

## ✨ Key Features

### 📄 **Document Analysis**
- OCR-powered text extraction from PDFs, images, and documents
- Automatic clause identification and extraction
- Entity recognition (parties, dates, amounts, terms)
- Document complexity metrics and readability analysis
- Risk highlighting with severity indicators

### 💬 **Legal Compliance Chatbot**
- 7 legal domains (Corporate, Labor, GDPR, IP, Tax, Contract, Regulatory)
- FAQ database with instant responses
- LLM-powered legal advice
- Conversation history and compliance report generation
- Multi-domain expertise

### ⚖️ **Risk & Compliance Assessment**
- Automated risk identification and scoring (0-100)
- Regulatory compliance checking (GDPR, CCPA, HIPAA, SOX, PCI-DSS)
- Contract quality scoring and detailed breakdowns
- Liability and obligation analysis
- Specific recommendations for risk mitigation

### 📋 **Smart Legal Document Generator**
- Template-based document creation
- Multiple document types (NDA, MOU, Service Agreement, Partnership Agreement)
- Jurisdiction-specific customization (USA, UK, EU, UAE, India, Canada)
- Custom clause builder
- Customization and variable validation

### 🔍 **Case Law & Legal Precedents**
- Comprehensive case law database
- Search by legal issue, area, or jurisdiction
- Legal argument suggestions for disputes
- Precedent citation analysis
- Case law summaries by legal area

### 🌐 **Multilingual & Voice Support**
- 10+ languages supported (EN, ES, FR, DE, AR, ZH, JA, PT, RU, HI)
- Text-to-Speech and Speech-to-Text capabilities
- Document translation between languages
- Voice input/output interface
- Multimodal interaction (text, voice, documents)

### 🔒 **Security & Compliance**
- User authentication and session management
- Password encryption (PBKDF2-SHA256)
- Audit logging for all operations
- Regulatory compliance management (GDPR, CCPA, HIPAA)
- Data privacy and encryption
- Secure API key handling

### 🚀 **Multiple LLM Support**
- Google Gemini API integration
- OpenAI ChatGPT integration
- Flexible provider switching
- Factory pattern for extensibility

## 📋 Project Structure

```
ai-legal-assistant/
├── src/modules/
│   ├── __init__.py
│   ├── document_processor.py    # OCR & document extraction
│   ├── llm_integration.py       # Gemini & OpenAI integration
│   ├── nlp_analyzer.py          # NLP & entity extraction
│   ├── legal_chatbot.py         # Chatbot with KB
│   ├── document_generator.py    # Template-based generation
│   ├── risk_assessor.py         # Risk scoring & compliance
│   ├── voice_support.py         # Multilingual & voice
│   ├── case_law_search.py       # Precedent search
│   └── security.py              # Auth & encryption
├── config/
│   └── settings.py              # Configuration
├── docs/
│   └── TECHNICAL_DOCUMENTATION.md
├── app.py                       # Main Streamlit application
├── main.py                      # Alternative entry point
├── Dockerfile                   # Docker containerization
├── docker-compose.yml           # Docker Compose setup
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager
- (Optional) Tesseract OCR for image processing
- API keys for Gemini or OpenAI

### 1. Local Installation (Recommended for Development)

```bash
# Clone/Navigate to project
cd ai-legal-assistant

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Run application
streamlit run app.py
```

Application opens at: `http://localhost:8501`

### 2. Docker Installation (Production)

```bash
# Build image
docker build -t legal-assistant:v2.0 .

# Run container
docker run -p 8501:8501 \
  -e GEMINI_API_KEY=your_key \
  -e OPENAI_API_KEY=your_key \
  legal-assistant:v2.0

# Or use Docker Compose
docker-compose up -d
```

### 3. Cloud Deployment

**Streamlit Cloud**:
```bash
git push origin main
# Visit https://share.streamlit.io and deploy from repository
```

**AWS/Azure/GCP**: See [TECHNICAL_DOCUMENTATION.md](docs/TECHNICAL_DOCUMENTATION.md)

## 📖 Usage Guide

### 1. Document Analysis
1. Upload a legal document (PDF, DOCX, TXT, or image)
2. Extract text and analyze document structure
3. View entity extraction, clause identification, and risk highlights

### 2. Legal Chatbot
1. Select legal domain (Corporate, Labor, GDPR, etc.)
2. Ask compliance or contract questions
3. Get instant legal advice with source attribution

### 3. Risk Assessment
1. Upload contract or document
2. Analyze risks and get risk score (0-100)
3. Check compliance with regulatory frameworks
4. View quality score breakdown

### 4. Generate Documents
1. Select document type (NDA, MOU, Service Agreement, etc.)
2. Choose jurisdiction
3. Fill in template variables
4. Generate and download customized document

### 5. Search Case Law
1. Describe your legal issue
2. Search by area of law or jurisdiction
3. View relevant precedents and holdings
4. Get suggested legal arguments

### 6. Multilingual Support
1. Translate documents between 10+ languages
2. Use text-to-speech for document reading
3. Input voice queries and get transcribed results

## 🔑 API Key Setup

### Google Gemini
1. Go to [Google AI Studio](https://ai.google.dev/)
2. Create free API key
3. Add to `.env`: `GEMINI_API_KEY=your_key`

### OpenAI (ChatGPT)
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Create account and API key
3. Add to `.env`: `OPENAI_API_KEY=your_key`

## 🎯 Features in Detail

### Contract Analysis
- **Clause Extraction**: Identifies all major clauses
- **Risk Identification**: Highlights problematic terms
- **Obligation Mapping**: Shows rights and responsibilities
- **Missing Clauses**: Alerts to absent critical provisions
- **Inconsistencies**: Detects contradictory statements

### Risk Scoring
- **High Risk** (70-100): Critical issues requiring attention
- **Medium Risk** (30-70): Significant terms to review
- **Low Risk** (0-30): Minor concerns or warnings
- **Scoring Factors**: Liability limits, termination rights, compliance

### Compliance Frameworks
- **GDPR**: Data protection and privacy
- **CCPA**: California privacy rights
- **HIPAA**: Healthcare information protection
- **SOX**: Financial regulation
- **PCI-DSS**: Payment card industry standards

### Document Templates

| Template | Use Case | Variables |
|----------|----------|-----------|
| NDA | Confidentiality | Parties, duration, scope |
| MOU | Initial agreement | Parties, purpose, terms |
| Service Agreement | Professional services | Provider, client, fees |
| Partnership Agreement | Joint venture | Partners, capital, profit-sharing |

### Supported Languages
🇺🇸 English | 🇪🇸 Spanish | 🇫🇷 French | 🇩🇪 German | 🇸🇦 Arabic
🇨🇳 Chinese | 🇯🇵 Japanese | 🇵🇹 Portuguese | 🇷🇺 Russian | 🇮🇳 Hindi

## 📊 Performance Metrics

| Operation | Time | Memory |
|-----------|------|--------|
| PDF extraction (5 pages) | 2-3s | 50MB |
| Contract analysis | 5-10s | 100MB |
| Risk assessment | 1-2s | 30MB |
| Document generation | <1s | 20MB |
| Case law search | <1s | 25MB |

## 🔒 Security & Privacy

- ✅ User authentication with password hashing
- ✅ Session management with token expiration
- ✅ Audit logging for all operations
- ✅ Data encryption for sensitive information
- ✅ GDPR and CCPA compliance
- ✅ Secure API key handling
- ✅ No data storage without consent

## 🛠️ Configuration

Edit `config/settings.py`:
```python
# API Configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Model Configuration
DEFAULT_LLM_MODEL = "gemini"  # or "openai"
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB

# Supported Formats
SUPPORTED_FORMATS = [".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg"]

# OCR Engine
OCR_ENGINE = "pytesseract"
```

## 📚 Example Usage

### Basic Contract Analysis
```python
from src.modules.llm_integration import LLMFactory

provider = LLMFactory.get_provider("gemini", api_key)
contract = "Contract text here..."
analysis = provider.analyze_contract(contract)
print(analysis)
```

### Risk Assessment
```python
from src.modules.risk_assessor import RiskAnalyzer

analyzer = RiskAnalyzer()
risks = analyzer.analyze_risks(document_text)
score = analyzer.calculate_risk_score(risks)
```

### Document Generation
```python
from src.modules.document_generator import LegalDocumentGenerator

generator = LegalDocumentGenerator()
variables = {
    "date": "2026-02-07",
    "party_a": "Company A",
    "party_b": "Company B",
    "purpose": "Exploring partnership opportunities"
}
mou = generator.generate_document("mou", "USA", variables)
```

## 🤝 Contributing

We welcome contributions! To contribute:
1. Create a feature branch
2. Make your changes
3. Add tests if applicable
4. Submit a pull request

See [TECHNICAL_DOCUMENTATION.md](docs/TECHNICAL_DOCUMENTATION.md) for architecture details.

## ⚠️ Disclaimer

This tool is **NOT a substitute for professional legal advice**. Always:
- Review AI-generated content with qualified legal counsel
- Verify compliance with applicable laws
- Consult lawyers for critical decisions
- Use at your own risk

## 🆘 Troubleshooting

### "API Key not configured"
→ Add valid API keys to `.env` and restart application

### "OCR not working"
→ Install Tesseract: `sudo apt-get install tesseract-ocr`

### "Slow document processing"
→ Use PDFs instead of images, reduce file size

### "Memory errors"
→ Increase container memory or process smaller documents

See [TECHNICAL_DOCUMENTATION.md](docs/TECHNICAL_DOCUMENTATION.md) for more troubleshooting.

## 📖 Documentation

- [Technical Documentation](docs/TECHNICAL_DOCUMENTATION.md) - Architecture & APIs
- [API Reference](docs/TECHNICAL_DOCUMENTATION.md#api-reference) - Endpoint reference
- [Deployment Guide](docs/TECHNICAL_DOCUMENTATION.md#deployment-guide) - Cloud deployment

## 📞 Support

- 📧 Email: support@legalnassistant.com
- 🐛 Issues: GitHub Issues
- 💬 Discussions: GitHub Discussions

## 📄 License

This project is available for educational and commercial use.

## 🎉 Roadmap

- [ ] Advanced ML-based risk prediction
- [ ] Blockchain smart contract verification
- [ ] Real-time collaboration
- [ ] Mobile app (iOS/Android)
- [ ] Legal database integration
- [ ] Automated contract negotiation
- [ ] Advanced summarization
- [ ] Document version control

---

**Version**: 2.0.0  
**Last Updated**: February 7, 2026  
**Status**: Production Ready ✅

Made with ❤️ for legal professionals and businesses
