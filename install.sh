#!/bin/bash

# Neuro-Symbolic AI Installation Script

set -e

echo "🧠 Installing Neuro-Symbolic AI System"
echo "======================================"
echo

# Check Python version
python_version=$(python --version 2>&1 | grep -oE '[0-9]+\.[0-9]+' | head -1)
major_version=$(echo $python_version | cut -d. -f1)
minor_version=$(echo $python_version | cut -d. -f2)

if [[ $major_version -lt 3 || ($major_version -eq 3 && $minor_version -lt 10) ]]; then
    echo "❌ Error: Python 3.10+ required. Current version: $python_version"
    exit 1
fi

echo "✅ Python version: $python_version"

# Install main dependencies
echo "📦 Installing main dependencies..."
pip install -r requirements.txt

# Install mini-swe-agent
echo "🔧 Installing mini-swe-agent..."
cd mini_swe_agent
pip install -e .
cd ..

echo
echo "✅ Installation complete!"
echo
echo "🔑 Next steps:"
echo "1. Configure API key (optional): python setup_api.py"
echo "2. Run demo: python demo.py"
echo "3. Or run directly: python controller.py examples/gcd_spec.md"
echo
echo "📚 See README.md for detailed usage instructions."