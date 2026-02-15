# Setup script for ATS Scanner (Windows PowerShell)
# Run this script to set up the complete development environment

Write-Host "🚀 Setting up ATS Scanner development environment..." -ForegroundColor Green
Write-Host ""

# Check Python version
Write-Host "📌 Checking Python version..." -ForegroundColor Cyan
python --version

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Python not found. Please install Python 3.10 or higher." -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host ""
Write-Host "📦 Creating virtual environment..." -ForegroundColor Cyan
python -m venv venv

# Activate virtual environment
Write-Host ""
Write-Host "✅ Activating virtual environment..." -ForegroundColor Cyan
.\venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host ""
Write-Host "⬆️  Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

# Install dependencies
Write-Host ""
Write-Host "📥 Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt

# Download NLTK data
Write-Host ""
Write-Host "📚 Downloading NLTK data..." -ForegroundColor Cyan
python -c "import nltk; nltk.download('stopwords', quiet=True); nltk.download('wordnet', quiet=True); nltk.download('punkt', quiet=True)"

# Create .env file
Write-Host ""
Write-Host "⚙️  Setting up environment variables..." -ForegroundColor Cyan
if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "✅ Created .env file from .env.example" -ForegroundColor Green
    Write-Host "⚠️  Please edit .env file with your settings" -ForegroundColor Yellow
} else {
    Write-Host "ℹ️  .env file already exists" -ForegroundColor Gray
}

# Create necessary directories
Write-Host ""
Write-Host "📁 Creating necessary directories..." -ForegroundColor Cyan
New-Item -ItemType Directory -Force -Path data\uploads | Out-Null
New-Item -ItemType Directory -Force -Path data\sample_data | Out-Null
New-Item -ItemType Directory -Force -Path models | Out-Null
New-Item -ItemType Directory -Force -Path logs | Out-Null

# Initialize git
Write-Host ""
Write-Host "🔧 Initializing git repository..." -ForegroundColor Cyan
if (-not (Test-Path .git)) {
    git init
    git add .
    git commit -m "Initial commit: ATS Scanner Week 1 MVP"
    Write-Host "✅ Git repository initialized" -ForegroundColor Green
} else {
    Write-Host "ℹ️  Git repository already initialized" -ForegroundColor Gray
}

Write-Host ""
Write-Host "✨ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "📝 Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env file with your configuration"
Write-Host "2. (Optional) Install Tesseract OCR for scanned PDF support"
Write-Host "   Download from: https://github.com/UB-Mannheim/tesseract/wiki"
Write-Host "3. Run the application: streamlit run app.py"
Write-Host "4. Run tests: pytest tests/ -v"
Write-Host ""
Write-Host "Happy coding! 🎉" -ForegroundColor Green
