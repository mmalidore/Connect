# Connect Agent - Shell Aliases
# Add these to your ~/.bashrc, ~/.zshrc, or ~/.config/fish/config.fish

# API Service
alias feedback-api='python -m uvicorn src.service.api:app --reload --port 8000'

# Web UI
alias feedback-ui='cd web && npm start'

# Batch Processing
alias feedback-batch='python -m src.agent.loop --batch-dir ./input --batch-output-dir ./output'

# Tests
alias feedback-test='pytest tests/ -v'

# Additional useful aliases
alias feedback-install='pip install -r requirements.txt && cd web && npm install'
alias feedback-clean='find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true && find . -name "*.pyc" -delete && cd web && npm run clean 2>/dev/null || true'
alias feedback-lint='flake8 src/ tests/ && cd web && npm run lint'
alias feedback-format='black src/ tests/ && cd web && npm run format'
alias feedback-health='echo "🔍 Checking system health..." && python -c "import sys; print(f\"Python: {sys.version}\")" && cd web && npm --version && echo "✅ All systems operational"'
alias feedback-dev='echo "🚀 Starting development environment..." && (python -m uvicorn src.service.api:app --reload --port 8000 &) && (cd web && npm start &)'