# Connect Agent - Shell Aliases
# Source this file in your shell: source scripts/shell-aliases.sh

# ===== Quick Start Aliases =====

# Start API service
alias feedback-api='echo "Starting FastAPI service on http://localhost:8000"; echo "Press Ctrl+C to stop"; python -m uvicorn src.service.api:app --reload --port 8000'

# Start web UI
alias feedback-ui='echo "Starting React web UI on http://localhost:3000"; echo "Press Ctrl+C to stop"; cd web && npm start && cd ..'

# Run batch processor
alias feedback-batch='echo "Running batch processor..."; mkdir -p input output; python -m src.agent.loop --batch-dir ./input --batch-output-dir ./output; echo "Batch processing complete. Check output/ directory."'

# Run tests
alias feedback-test='echo "Running test suite..."; pytest tests/ -v --tb=short'

# ===== Development Functions =====

# Install dependencies
feedback-install() {
    echo "Installing Python dependencies..."
    python -m pip install -r requirements.txt
    echo "Installing Node dependencies..."
    cd web && npm install && cd ..
    echo "✓ All dependencies installed"
}

# Run all tests with coverage
alias feedback-coverage='echo "Generating test coverage report..."; pytest tests/ --cov=src --cov-report=html --cov-report=term; echo "Coverage report generated in htmlcov/index.html"'

# Format code
alias feedback-format='echo "Formatting Python code..."; black src/ tests/ --line-length 100; echo "✓ Code formatted"'

# Lint code
alias feedback-lint='echo "Running Python linter..."; flake8 src/ tests/ --max-line-length=100; echo "✓ Linting complete"'

# Clean build
alias feedback-clean='echo "Cleaning up..."; rm -rf __pycache__ .pytest_cache htmlcov .coverage; echo "✓ Cleanup complete"'

# Health check
feedback-health() {
    echo "System Health Check"
    echo ""

    # Check API
    echo "Checking API status..."
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✓ API is running"
    else
        echo "ℹ API is not running (start with: feedback-api)"
    fi

    # Check Python
    echo "Checking Python..."
    python --version

    # Check npm
    echo "Checking npm..."
    npm --version

    # Check dependencies
    echo "Checking Python dependencies..."
    if python -c "import fastapi" 2>/dev/null; then
        echo "✓ Core dependencies installed"
    else
        echo "✗ Core dependencies not installed (run: feedback-install)"
    fi
}

# Test Word export
feedback-word() {
    echo "Testing Word export functionality..."

    python -c "
from src.service.word_export import export_to_word

# Sample feedback packet data
sample_data = {
    'person': 'John Doe',
    'time_range': 'Q4 2023',
    'strengths': [
        'Excellent communication skills',
        'Strong leadership in team projects',
        'Proactive problem solving'
    ],
    'growth_opportunities': [
        'Could improve documentation practices',
        'Consider mentoring junior team members'
    ],
    'example_behaviors': [
        'Led the quarterly planning session effectively',
        'Resolved customer issue within SLA',
        'Collaborated cross-team on integration project'
    ],
    'recommended_feedback_text': 'John consistently demonstrates strong leadership and technical skills. He excels at communication and problem-solving, making him a valuable team member. To further grow, John could focus on documentation and mentoring others.',
    'anonymous_version': 'This team member consistently demonstrates strong leadership and technical skills. They excel at communication and problem-solving, making them a valuable contributor. To further grow, they could focus on documentation and mentoring others.'
}

try:
    filepath = export_to_word(sample_data, data_type='feedback_packet')
    print(f'✓ Word document created: {filepath.name}')
    print('ℹ Opening document in Microsoft Word...')
except ImportError as e:
    print(f'✗ python-docx not installed: {e}')
    print('ℹ Install with: pip install python-docx')
except Exception as e:
    print(f'✗ Failed to create Word document: {e}')
"
}

# Test notification functionality
feedback-notify() {
    echo "Testing notification functionality..."

    python -c "
from src.service.notify import test_notifications

try:
    results = test_notifications()
    successful = sum(1 for success in results.values() if success)
    total = len(results)
    
    if successful > 0:
        print(f'✓ Notifications sent successfully to {successful}/{total} channels')
        for channel, success in results.items():
            status = '✓' if success else '✗'
            print(f'  {status} {channel}')
    else:
        print('✗ No notifications were sent successfully')
        print('ℹ Check your environment variables:')
        print('  SLACK_WEBHOOK_URL - for Slack webhooks')
        print('  SLACK_BOT_TOKEN + SLACK_CHANNEL - for Slack bot')
        print('  TEAMS_WEBHOOK_URL - for Microsoft Teams')
        
except Exception as e:
    print(f'✗ Failed to send notifications: {e}')
"
}

# Show help
feedback-help() {
    cat << 'EOF'
Connect Agent - Shell Commands
==============================

Quick Start:
  feedback-api          - Start FastAPI service (port 8000)
  feedback-ui           - Start React web UI (port 3000)
  feedback-batch        - Run batch processor
  feedback-test         - Run all tests

Development:
  feedback-install      - Install all dependencies
  feedback-format       - Format code
  feedback-lint         - Run linters
  feedback-coverage     - Generate coverage report
  feedback-clean        - Clean build artifacts

Utilities:
  feedback-health       - Check system health
  feedback-word         - Test Word export functionality
  feedback-notify       - Test notification functionality
  feedback-help         - Show this message

Examples:
  feedback-api          # Start API service
  feedback-ui           # Start web UI
  feedback-batch        # Process batch files
  feedback-test         # Run all tests

Tips:
  • Run commands in separate terminals
  • Use 'feedback-health' to verify everything is working
  • Press Ctrl+C to stop running services
EOF
}

# Alias for help
alias feedback='feedback-help'

# ===== Setup Instructions =====
echo "
╔════════════════════════════════════════════════════════╗
║   Connect Agent - Shell Aliases Loaded                ║
╚════════════════════════════════════════════════════════╝

Quick commands available:
  feedback-api      - Start API (port 8000)
  feedback-ui       - Start UI (port 3000)
  feedback-batch    - Batch process
  feedback-test     - Run tests
  feedback-install  - Install deps
  feedback-health   - Check status
  feedback-word     - Test Word export
  feedback-help     - Show this message

Run in separate terminals for best experience!
"