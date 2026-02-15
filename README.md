# 🎯 ATS Scanner - AI-Powered CV Screening System

An intelligent CV-JD compatibility analyzer that mimics modern Applicant Tracking Systems using NLP, RAG, and LLMs.

## 🚀 Project Status

**Current Phase:** Week 1 - MVP Development  
**Version:** 0.1.0 (MVP)

## 📋 Features

### Current (Week 1 - MVP)
- 📄 PDF/DOCX document parsing with OCR fallback
- 🔍 TF-IDF based keyword matching
- 📊 Compatibility score (0-100)
- ✅ Matched keywords visualization
- ❌ Missing keywords identification

### Planned (Weeks 2-4)
- 🧠 Semantic similarity using sentence-transformers
- 🔗 RAG pipeline with ChromaDB vector database
- 🤖 LLM-powered feedback generation (Google Gemini)
- 🎓 Fine-tuned embeddings on HPC cluster
- 💡 Intelligent optimization suggestions

## 🛠️ Installation

### Prerequisites
- Python 3.10 or higher
- Git
- Tesseract OCR (optional, for scanned PDFs)

### Setup Instructions

1. **Clone the repository:**
```bash
git clone <repository-url>
cd ATS
```

2. **Create virtual environment:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables:**
```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings (API keys, etc.)
```

5. **Install Tesseract OCR (optional):**
- **Windows:** Download from https://github.com/UB-Mannheim/tesseract/wiki
- **Mac:** `brew install tesseract`
- **Linux:** `sudo apt-get install tesseract-ocr`

## 🎮 Usage

### Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Using the ATS Scanner

1. Upload a Job Description (PDF or DOCX)
2. Upload a CV/Resume (PDF or DOCX)
3. Click "Analyze Compatibility"
4. Review the compatibility score and feedback

## 📁 Project Structure

```
ATS/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── config.yaml                 # Application configuration
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
│
├── src/                       # Source code modules
│   ├── __init__.py
│   ├── parser.py              # Document parsing logic
│   ├── scorer.py              # Scoring algorithms
│   ├── utils.py               # Utility functions
│   └── config.py              # Configuration loader
│
├── tests/                     # Unit and integration tests
│   ├── __init__.py
│   ├── test_parser.py
│   ├── test_scorer.py
│   └── test_integration.py
│
├── data/                      # Data storage
│   ├── uploads/               # Temporary file uploads
│   ├── sample_data/           # Sample JD/CV files
│   └── chromadb/              # Vector database (Week 2+)
│
├── models/                    # Trained models
│   └── .gitkeep
│
├── notebooks/                 # Jupyter notebooks for experiments
│   └── exploration.ipynb
│
├── scripts/                   # Utility scripts
│   ├── setup_test_data.py
│   └── run_tests.sh
│
├── logs/                      # Application logs
│   └── .gitkeep
│
└── docs/                      # Documentation
    ├── architecture.md
    └── api_reference.md
```

## 🧪 Testing

Run all tests:
```bash
pytest tests/ -v
```

Run specific test file:
```bash
pytest tests/test_parser.py -v
```

Run with coverage:
```bash
pytest tests/ --cov=src --cov-report=html
```

## 🔧 Configuration

Edit `config.yaml` to customize:
- Scoring thresholds
- Model paths
- UI settings
- Logging levels

## 📊 Development Roadmap

- [x] **Week 1:** MVP with keyword-based scoring
- [ ] **Week 2:** Semantic similarity with RAG
- [ ] **Week 3:** LLM integration + HPC training
- [ ] **Week 4:** Fine-tuned model integration + polish

## 🤝 Contributing

This is a personal project, but feedback and suggestions are welcome!

## 📝 License

MIT License - See LICENSE file for details

## 👨‍💻 Developer

Built by Singh as a portfolio project and personal CV optimization tool.

---

**Last Updated:** 2026-02-15  
**DevBot Version:** 1.0
