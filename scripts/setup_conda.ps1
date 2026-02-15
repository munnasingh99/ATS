# Setup script for ATS Scanner using Conda (Windows PowerShell)
# Run this script to set up the development environment with conda

Write-Host "🚀 Setting up ATS Scanner with Conda..." -ForegroundColor Green
Write-Host ""

# Check if conda is available
Write-Host "📌 Checking Conda installation..." -ForegroundColor Cyan
conda --version

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Conda not found. Please install Anaconda or Miniconda." -ForegroundColor Red
    exit 1
}

# Remove existing venv if present
if (Test-Path "venv") {
    Write-Host "🗑️  Removing old venv directory..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force venv
}

# Create conda environment
Write-Host ""
Write-Host "📦 Creating conda environment 'ats-scanner'..." -ForegroundColor Cyan
conda create -n ats-scanner python=3.10 -y

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to create conda environment." -ForegroundColor Red
    exit 1
}

# Activate conda environment
Write-Host ""
Write-Host "✅ Activating conda environment..." -ForegroundColor Cyan
conda activate ats-scanner

# Upgrade pip in conda environment
Write-Host ""
Write-Host "⬆️  Upgrading pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

# Install dependencies
Write-Host ""
Write-Host "📥 Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️  Some packages may have failed to install. Continuing..." -ForegroundColor Yellow
}

# Download NLTK data
Write-Host ""
Write-Host "📚 Downloading NLTK data..." -ForegroundColor Cyan
python -c "import nltk; nltk.download('stopwords', quiet=True); nltk.download('wordnet', quiet=True); nltk.download('punkt', quiet=True)"

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️  NLTK data download had issues, but continuing..." -ForegroundColor Yellow
}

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

# Configure git user (if not already configured)
Write-Host ""
Write-Host "🔧 Configuring git..." -ForegroundColor Cyan

$gitUserName = git config --global user.name 2>$null
$gitUserEmail = git config --global user.email 2>$null

if (-not $gitUserName) {
    Write-Host "Setting git user name..." -ForegroundColor Yellow
    git config --global user.name "ATS Scanner Developer"
}

if (-not $gitUserEmail) {
    Write-Host "Setting git user email..." -ForegroundColor Yellow
    git config --global user.email "dev@ats-scanner.local"
}

# Initialize git repository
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
Write-Host "1. Activate the conda environment:" -ForegroundColor White
Write-Host "   conda activate ats-scanner" -ForegroundColor Yellow
Write-Host ""
Write-Host "2. (Optional) Install Tesseract OCR for scanned PDF support" -ForegroundColor White
Write-Host "   Download from: https://github.com/UB-Mannheim/tesseract/wiki" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Run the application:" -ForegroundColor White
Write-Host "   streamlit run app.py" -ForegroundColor Yellow
Write-Host ""
Write-Host "4. Run tests:" -ForegroundColor White
Write-Host "   pytest tests/ -v" -ForegroundColor Yellow
Write-Host ""
Write-Host "Happy coding! 🎉" -ForegroundColor Green
