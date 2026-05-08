#!/usr/bin/env bash
# Connect Agent - Unified Cross-Platform CLI Launcher
# Works on macOS, Linux, and Windows (Git Bash / WSL)
#
# Usage:
#   ./dev.sh api              - Start API service
#   ./dev.sh ui               - Start web UI
#   ./dev.sh batch            - Run batch processor
#   ./dev.sh test             - Run tests
#   ./dev.sh install          - Install dependencies

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# ===== Helper Functions =====

print_header() {
    echo ""
    echo -e "${CYAN}═════════════════════════════════════════════════${NC}"
    printf "${CYAN}%*s${NC}\n" $(( (${#1} + 50) / 2)) "$1"
    echo -e "${CYAN}═════════════════════════════════════════════════${NC}"
    echo ""
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

# ===== Commands =====

cmd_api() {
    print_header "Starting FastAPI Service"
    print_info "API will run on http://localhost:8000"
    print_info "API docs: http://localhost:8000/docs"
    print_info "Press Ctrl+C to stop"
    echo ""
    python -m uvicorn src.service.api:app --reload --port 8000
}

cmd_ui() {
    print_header "Starting React Web UI"
    print_info "UI will run on http://localhost:3000"
    print_info "Press Ctrl+C to stop"
    echo ""
    cd web
    npm start
    cd ..
}

cmd_batch() {
    print_header "Running Batch Processor"
    mkdir -p input output
    print_info "Processing all .txt files in ./input"
    print_info "Output will be saved to ./output"
    echo ""
    python -m src.agent.loop --batch-dir ./input --batch-output-dir ./output
}

cmd_test() {
    print_header "Running Tests"
    print_info "Running test suite with verbose output"
    echo ""
    pytest tests/ -v --tb=short
}

cmd_test_rubric() {
    print_header "Running Feedback Rubric Tests"
    pytest tests/test_feedback_rubric.py -v
}

cmd_test_clustering() {
    print_header "Running Strength Clustering Tests"
    pytest tests/test_strength_clustering.py -v
}

cmd_test_api() {
    print_header "Running API Service Tests"
    pytest tests/service/test_api.py -v
}

cmd_coverage() {
    print_header "Generating Coverage Report"
    print_info "Generating test coverage analysis"
    echo ""
    pytest tests/ --cov=src --cov-report=html --cov-report=term
}

cmd_install() {
    print_header "Installing Dependencies"
    
    print_info "Installing Python dependencies..."
    python -m pip install -r requirements.txt
    if [ $? -eq 0 ]; then
        print_success "Python dependencies installed"
    else
        print_error "Failed to install Python dependencies"
        return 1
    fi
    
    print_info "Installing Node dependencies..."
    cd web
    npm install
    cd ..
    if [ $? -eq 0 ]; then
        print_success "Node dependencies installed"
    else
        print_error "Failed to install Node dependencies"
        return 1
    fi
}

cmd_format() {
    print_header "Formatting Code"
    
    print_info "Formatting Python code..."
    black src/ tests/ --line-length 100
    
    print_info "Formatting Node code..."
    cd web
    npm run format 2>/dev/null || true
    cd ..
    
    print_success "Code formatted"
}

cmd_lint() {
    print_header "Running Linters"
    
    print_info "Running Python linter..."
    flake8 src/ tests/ --max-line-length=100 || true
    
    print_info "Running TypeScript linter..."
    cd web
    npm run lint 2>/dev/null || true
    cd ..
}

cmd_clean() {
    print_header "Cleaning Up"
    
    rm -rf __pycache__ .pytest_cache htmlcov .coverage
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete
    rm -rf web/node_modules web/build
    rm -f data/*.log
    
    print_success "Cleanup complete"
}

cmd_health() {
    print_header "System Health Check"
    
    print_info "Checking API status..."
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        print_success "API is running"
    else
        print_info "API is not running (expected if not started)"
    fi
    
    print_info "Checking Python..."
    python --version
    print_success "Python installed"
    
    print_info "Checking npm..."
    npm --version
    print_success "npm installed"
    
    print_info "Checking Python dependencies..."
    python -m pip show fastapi > /dev/null 2>&1
    if [ $? -eq 0 ]; then
        print_success "Core dependencies installed"
    else
        print_error "Core dependencies not installed (run: ./dev.sh install)"
    fi
}

cmd_word() {
    print_header "Testing Word Export"
    
    print_info "Creating sample Word document..."
    print_info "Data type: feedback_packet"
    echo ""
    
    python -c "
from src.service.word_export import export_to_word
import json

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
    print('✓ Word document created:', filepath)
    print('ℹ Opening document in Microsoft Word...')
except ImportError as e:
    print('✗ python-docx not installed:', e)
    print('ℹ Install with: pip install python-docx')
    exit(1)
except Exception as e:
    print('✗ Failed to create Word document:', e)
    exit(1)
"
}

cmd_notify() {
    print_header "Testing Notifications"
    
    print_info "Sending test notification to all configured channels..."
    echo ""
    
    python -c "
from src.service.notify import test_notifications

try:
    results = test_notifications()
    successful = sum(1 for success in results.values() if success)
    total = len(results)
    
    if successful > 0:
        print('✓ Notifications sent successfully to', successful, '/', total, 'channels')
        for channel, success in results.items():
            status = '✓' if success else '✗'
            print('  ' + status, channel)
    else:
        print('✗ No notifications were sent successfully')
        print('ℹ Check your environment variables:')
        print('  SLACK_WEBHOOK_URL - for Slack webhooks')
        print('  SLACK_BOT_TOKEN + SLACK_CHANNEL - for Slack bot')
        print('  TEAMS_WEBHOOK_URL - for Microsoft Teams')
        exit(1)
        
except Exception as e:
    print('✗ Failed to send notifications:', e)
    exit(1)
"
}

cmd_help() {
    echo -e "${CYAN}
Connect Agent - Cross-Platform CLI
${NC}

${CYAN}Usage:${NC}
  ./dev.sh <command>

${GREEN}Quick Start:${NC}
  api              Start FastAPI service (port 8000)
  ui               Start React web UI (port 3000)
  batch            Run batch processor
  test             Run all tests
  test-rubric      Run feedback rubric tests
  test-clustering  Run strength clustering tests
  test-api         Run API service tests

${GREEN}Development:${NC}
  install          Install all dependencies
  format           Format code
  lint             Run linters
  coverage         Generate coverage report
  clean            Clean build artifacts

${GREEN}Utilities:${NC}
  health           Check system health
  word             Test Word export functionality
  notify           Test notification functionality
  help             Show this message

${CYAN}Examples:${NC}
  ./dev.sh api           # Start API service
  ./dev.sh ui            # Start web UI
  ./dev.sh batch         # Process batch files
  ./dev.sh test          # Run all tests
  ./dev.sh install       # Install dependencies

${CYAN}Tips:${NC}
  • Run commands in separate terminals
  • Use 'health' to verify everything is working
  • Check for http://localhost:8000 and :3000
  • Press Ctrl+C to stop running services
"
}

# ===== Main Entry Point =====

if [ -z "$1" ]; then
    cmd_help
    exit 0
fi

case "$1" in
    api)              cmd_api ;;
    ui)               cmd_ui ;;
    batch)            cmd_batch ;;
    test)             cmd_test ;;
    test-rubric)      cmd_test_rubric ;;
    test-clustering)  cmd_test_clustering ;;
    test-api)         cmd_test_api ;;
    coverage)         cmd_coverage ;;
    install)          cmd_install ;;
    format)           cmd_format ;;
    lint)             cmd_lint ;;
    clean)            cmd_clean ;;
    health)           cmd_health ;;
    word)             cmd_word ;;
    notify)           cmd_notify ;;
    help)             cmd_help ;;
    -h)               cmd_help ;;
    --help)           cmd_help ;;
    *)
        print_error "Unknown command: $1"
        cmd_help
        exit 1
        ;;
esac
