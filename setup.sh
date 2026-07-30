#!/bin/bash
# Project Phoenix — Quick Setup Script

echo "🔥 Setting up Project Phoenix..."

# Check Python version
python3 --version

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Run tests
echo "🧪 Running tests..."
pytest tests/test_app.py -v

# Start app
echo "🚀 Starting app..."
echo "Open http://127.0.0.1:5000"
python app.py
