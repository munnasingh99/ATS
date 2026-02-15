# 🚀 Quick Start Guide - ATS Scanner

## ✅ Setup Complete!

Your conda environment `ats-scanner` is ready with:
- Python 3.10.19
- Streamlit 1.31.0
- pdfplumber 0.10.3
- scikit-learn 1.4.0
- nltk 3.8.1
- All other dependencies

---

## 🎮 Running the Application

### Step 1: Activate Conda Environment
```powershell
conda activate ats-scanner
```

### Step 2: Launch Streamlit App
```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 📝 How to Use

1. **Upload Job Description** (PDF or DOCX)
2. **Upload Your CV** (PDF or DOCX)
3. **Click "Analyze Compatibility"**
4. **Review Your Score** (0-100)
5. **Check Matched Keywords** (green pills)
6. **Review Missing Keywords** (red pills)
7. **Read Recommendations**

---

## 🧪 Running Tests

```powershell
# Activate environment first
conda activate ats-scanner

# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_scorer.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

---

## 📁 Creating Test Files

### Option 1: Use Word/Google Docs
1. Create a simple JD and CV in Word
2. Save as PDF or DOCX
3. Upload to the app

### Option 2: Use Sample Text
See `data/sample_data/README.md` for sample content you can copy into Word/Google Docs

---

## 🔧 Troubleshooting

### App won't start?
```powershell
# Make sure environment is activated
conda activate ats-scanner

# Check if streamlit is installed
pip list | Select-String streamlit

# Try running from project root
cd F:\Project\ATS
streamlit run app.py
```

### Import errors?
```powershell
# Reinstall dependencies
conda activate ats-scanner
pip install -r requirements.txt
```

### Git errors?
Git is already configured with default values. You can update:
```powershell
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
```

---

## 🎯 What to Test

1. **PDF Upload** - Upload a PDF JD and CV
2. **DOCX Upload** - Upload DOCX files
3. **Mixed Formats** - PDF JD + DOCX CV
4. **Score Accuracy** - Try a good match vs poor match
5. **Keyword Display** - Verify keywords make sense
6. **Error Handling** - Try uploading wrong file type

---

## 📊 Expected Results

### Good Match Example
- **Score:** 60-85
- **Matched Keywords:** 10-15 relevant terms
- **Missing Keywords:** 5-10 terms
- **Category:** "Good Match" or "Excellent Match"

### Poor Match Example
- **Score:** 10-40
- **Matched Keywords:** 0-5 terms
- **Missing Keywords:** 15-20 terms
- **Category:** "Weak Match" or "Poor Match"

---

## 🐛 Known Issues

1. **OCR Support:** Tesseract not installed yet (optional)
   - Scanned PDFs may not extract text properly
   - Install from: https://github.com/UB-Mannheim/tesseract/wiki

2. **First Run Slow:** NLTK downloads data on first use
   - This is normal, subsequent runs are faster

---

## 📞 Reporting Issues

When reporting issues, please provide:
1. Exact error message
2. Steps to reproduce
3. File types you're using
4. Screenshot if UI-related

---

## ✨ Next Steps After Testing

Once you confirm the MVP works:
1. Report test results
2. Share any issues or bugs
3. We'll move to **Week 2: Semantic Understanding & RAG**

---

**Ready to test? Run:** `conda activate ats-scanner` then `streamlit run app.py` 🚀
