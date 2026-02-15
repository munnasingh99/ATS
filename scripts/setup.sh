#!/bin/bash
# Setup script for ATS Scanner
# Run this script to set up the complete development environment

echo "🚀 Setting up ATS Scanner development environment..."
echo ""

# Check Python version
echo "📌 Checking Python version..."
python --version

if [ $? -ne 0 ]; then
    echo "❌ Python not found. Please install Python 3.10 or higher."
    exit 1
fi

# Create virtual environment
echo ""
echo "📦 Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo ""
echo "✅ Activating virtual environment..."
if [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
python -m pip install --upgrade pip

# Install dependencies
echo ""
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Download NLTK data
echo ""
echo "📚 Downloading NLTK data..."
python -c "import nltk; nltk.download('stopwords', quiet=True); nltk.download('wordnet', quiet=True); nltk.download('punkt', quiet=True)"

# Create .env file
echo ""
echo "⚙️  Setting up environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file from .env.example"
    echo "⚠️  Please edit .env file with your settings"
else
    echo "ℹ️  .env file already exists"
fi

# Create necessary directories
echo ""
echo "📁 Creating necessary directories..."
mkdir -p data/uploads
mkdir -p data/sample_data
mkdir -p models
mkdir -p logs

# Initialize git
echo ""
echo "🔧 Initializing git repository..."
if [ ! -d .git ]; then
    git init
    git add .
    git commit -m "Initial commit: ATS Scanner Week 1 MVP"
    echo "✅ Git repository initialized"
else
    echo "ℹ️  Git repository already initialized"
fi

echo ""
echo "✨ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. (Optional) Install Tesseract OCR for scanned PDF support"
echo "3. Run the application: streamlit run app.py"
echo "4. Run tests: pytest tests/ -v"
echo ""
echo "Happy coding! 🎉"
