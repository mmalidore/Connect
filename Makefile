.PHONY: help install api ui batch test clean format lint coverage docs up down all

# Default target
help:
	@echo "================================"
	@echo "Connect Agent - Developer Commands"
	@echo "================================"
	@echo ""
	@echo "Quick Start:"
	@echo "  make api       - Start FastAPI service (port 8000)"
	@echo "  make ui        - Start React web UI (port 3000)"
	@echo "  make batch     - Run batch processor (input/ → output/)"
	@echo "  make test      - Run all tests with verbose output"
	@echo ""
	@echo "Development:"
	@echo "  make install   - Install all dependencies"
	@echo "  make format    - Format code with black & prettier"
	@echo "  make lint      - Run linters (flake8, eslint)"
	@echo "  make coverage  - Generate test coverage report"
	@echo ""
	@echo "Project:"
	@echo "  make clean     - Remove cache, build files, logs"
	@echo "  make docs      - Open documentation in browser"
	@echo "  make all       - Start API, UI, and monitoring (in background)"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build  - Build Docker image"
	@echo "  make docker-run    - Run container locally"
	@echo ""
	@echo "Advanced:"
	@echo "  make watch     - Watch for file changes and rerun tests"
	@echo "  make word      - Test Word export functionality"
	@echo "  make notify    - Test notification functionality"
	@echo ""

# ===== Quick Start Commands =====

api:
	@echo "Starting FastAPI service on http://localhost:8000"
	@echo "API docs: http://localhost:8000/docs"
	python -m uvicorn src.service.api:app --reload --port 8000

ui:
	@echo "Starting React web UI on http://localhost:3000"
	cd web && npm start

batch:
	@echo "Running batch processor..."
	@mkdir -p input output
	python -m src.agent.loop --batch-dir ./input --batch-output-dir ./output
	@echo "Batch processing complete. Check output/ directory."

test:
	@echo "Running test suite..."
	pytest tests/ -v --tb=short

# ===== Development Commands =====

install:
	@echo "Installing Python dependencies..."
	python -m pip install -r requirements.txt
	@echo "Installing Node dependencies..."
	cd web && npm install
	@echo "✓ All dependencies installed"

format:
	@echo "Formatting Python code..."
	black src/ tests/ --line-length 100
	@echo "Formatting Node code..."
	cd web && npm run format 2>/dev/null || echo "Prettier not configured"
	@echo "✓ Code formatted"

lint:
	@echo "Running Python linter..."
	flake8 src/ tests/ --max-line-length=100 || true
	@echo "Running TypeScript/ESLint..."
	cd web && npm run lint 2>/dev/null || echo "ESLint not configured"
	@echo "✓ Linting complete"

coverage:
	@echo "Generating test coverage report..."
	pytest tests/ --cov=src --cov-report=html --cov-report=term
	@echo "Coverage report generated in htmlcov/index.html"

watch:
	@echo "Watching for changes and running tests..."
	pytest-watch tests/ -- -v

word:
	@echo "Testing Word export functionality..."
	@echo "Creating sample Word document..."
	@python -c "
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
    echo '✓ Word document created: $$(basename $$filepath)'
    echo 'ℹ Opening document in Microsoft Word...'
except ImportError as e:
    echo '✗ python-docx not installed: $$e'
    echo 'ℹ Install with: pip install python-docx'
    exit(1)
except Exception as e:
    echo '✗ Failed to create Word document: $$e'
    exit(1)
"
	@echo "✓ Word export test complete"

notify:
	@echo "Testing notification functionality..."
	@echo "Sending test notification to all configured channels..."
	@python -c "
from src.service.notify import test_notifications

try:
    results = test_notifications()
    successful = sum(1 for success in results.values() if success)
    total = len(results)
    
    if successful > 0:
        echo '✓ Notifications sent successfully to $$successful/$$total channels'
        for channel, success in results.items():
            status = '✓' if success else '✗'
            echo '  $$status $$channel'
    else:
        echo '✗ No notifications were sent successfully'
        echo 'ℹ Check your environment variables:'
        echo '  SLACK_WEBHOOK_URL - for Slack webhooks'
        echo '  SLACK_BOT_TOKEN + SLACK_CHANNEL - for Slack bot'
        echo '  TEAMS_WEBHOOK_URL - for Microsoft Teams'
        exit(1)
        
except Exception as e:
    echo '✗ Failed to send notifications: $$e'
    exit(1)
"
	@echo "✓ Notification test complete"

# ===== Project Commands =====

clean:
	@echo "Cleaning up..."
	rm -rf __pycache__ .pytest_cache .coverage htmlcov
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf web/node_modules web/build
	rm -f data/*.log
	@echo "✓ Cleanup complete"

docs:
	@echo "Opening documentation..."
	@if command -v python &> /dev/null; then \
		python -m http.server 8080 --bind 127.0.0.1 --directory . 2>/dev/null & \
		echo "Documentation server running at http://localhost:8080"; \
	else \
		echo "README.md - Main documentation"; \
		echo "DEPLOYMENT.md - Deployment guide"; \
		echo "INDEX.md - Quick reference"; \
	fi

all: install
	@echo "Starting all services in background..."
	@echo "This requires tmux or screen. Alternatively, run in separate terminals:"
	@echo "  Terminal 1: make api"
	@echo "  Terminal 2: make ui"
	@echo "  Terminal 3: make test"

# ===== Docker Commands =====

docker-build:
	@echo "Building Docker image..."
	docker build -t connect-agent:latest .
	@echo "✓ Image built: connect-agent:latest"

docker-run:
	@echo "Running Docker container..."
	docker run -p 8000:8000 \
		-e CONNECT_API_KEY=dev-key \
		connect-agent:latest
	@echo "API available at http://localhost:8000"

# ===== Advanced Commands =====

# Peer feedback generation
feedback-peer:
	@echo "Generate peer feedback from text file"
	@read -p "Enter path to input file: " FILE; \
	python -m src.agent.loop --peer-feedback --input-file $$FILE

# Feedback for another person
feedback-other:
	@echo "Generate feedback for another person"
	@read -p "Enter person's name: " NAME; \
	read -p "Enter path to input file: " FILE; \
	python -m src.agent.loop --feedback-for-other --person-name "$$NAME" --input-file $$FILE

# Run agent once
agent-run:
	@echo "Running agent extraction once..."
	python -m src.agent.loop --run-once

# Run agent daemon
agent-daemon:
	@echo "Starting agent daemon..."
	python -m src.agent.loop --daemon --poll 60

# Quick health check
health:
	@echo "Checking system health..."
	@curl -s http://localhost:8000/health | python -m json.tool 2>/dev/null || echo "API not running"
	@npm -v >/dev/null 2>&1 && echo "✓ npm installed" || echo "✗ npm not found"
	@python -m pip show fastapi >/dev/null 2>&1 && echo "✓ Python dependencies installed" || echo "✗ Dependencies not installed"

# ===== Shortcuts =====

serve-api: api
serve-ui: ui
process-batch: batch
run-tests: test
setup: install
rebuild: clean install

.DEFAULT_GOAL := help