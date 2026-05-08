# Connect Agent - PowerShell Aliases and Functions
# Add this to your PowerShell profile: $PROFILE

# ===== Quick Start Aliases =====

# Start API service
function feedback-api {
    Write-Host "Starting FastAPI service on http://localhost:8000" -ForegroundColor Cyan
    Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
    python -m uvicorn src.service.api:app --reload --port 8000
}

# Start web UI
function feedback-ui {
    Write-Host "Starting React web UI on http://localhost:3000" -ForegroundColor Cyan
    Write-Host "Press Ctrl+C to stop" -ForegroundColor Yellow
    Set-Location web
    npm start
    Set-Location ..
}

# Run batch processor
function feedback-batch {
    Write-Host "Running batch processor..." -ForegroundColor Cyan
    New-Item -ItemType Directory -Name input -Force | Out-Null
    New-Item -ItemType Directory -Name output -Force | Out-Null
    python -m src.agent.loop --batch-dir ./input --batch-output-dir ./output
    Write-Host "Batch processing complete. Check output/ directory." -ForegroundColor Green
}

# Run tests
function feedback-test {
    Write-Host "Running test suite..." -ForegroundColor Cyan
    pytest tests/ -v --tb=short
}

# ===== Development Functions =====

# Install dependencies
function feedback-install {
    Write-Host "Installing Python dependencies..." -ForegroundColor Cyan
    python -m pip install -r requirements.txt
    Write-Host "Installing Node dependencies..." -ForegroundColor Cyan
    Set-Location web
    npm install
    Set-Location ..
    Write-Host "✓ All dependencies installed" -ForegroundColor Green
}

# Run all tests with coverage
function feedback-coverage {
    Write-Host "Generating test coverage report..." -ForegroundColor Cyan
    pytest tests/ --cov=src --cov-report=html --cov-report=term
    Write-Host "Coverage report generated in htmlcov/index.html" -ForegroundColor Green
}

# Format code
function feedback-format {
    Write-Host "Formatting Python code..." -ForegroundColor Cyan
    black src/ tests/ --line-length 100
    Write-Host "✓ Code formatted" -ForegroundColor Green
}

# Lint code
function feedback-lint {
    Write-Host "Running Python linter..." -ForegroundColor Cyan
    flake8 src/ tests/ --max-line-length=100
    Write-Host "✓ Linting complete" -ForegroundColor Green
}

# Clean build
function feedback-clean {
    Write-Host "Cleaning up..." -ForegroundColor Cyan
    Remove-Item -Recurse -Force __pycache__ -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force .pytest_cache -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force htmlcov -ErrorAction SilentlyContinue
    Remove-Item -Force .coverage -ErrorAction SilentlyContinue
    Write-Host "✓ Cleanup complete" -ForegroundColor Green
}

# Health check
function feedback-health {
    Write-Host "System Health Check" -ForegroundColor Cyan
    Write-Host ""
    
    # Check API
    Write-Host "Checking API status..." -ForegroundColor Yellow
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -ErrorAction SilentlyContinue
        if ($response.StatusCode -eq 200) {
            Write-Host "✓ API is running" -ForegroundColor Green
        }
    }
    catch {
        Write-Host "ℹ API is not running (start with: feedback-api)" -ForegroundColor Yellow
    }
    
    # Check Python
    Write-Host "Checking Python..." -ForegroundColor Yellow
    $pythonVersion = python --version
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
    
    # Check npm
    Write-Host "Checking npm..." -ForegroundColor Yellow
    $npmVersion = npm --version
    Write-Host "✓ npm $npmVersion" -ForegroundColor Green
    
    # Check dependencies
    Write-Host "Checking Python dependencies..." -ForegroundColor Yellow
    $fastapi = python -m pip show fastapi 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Core dependencies installed" -ForegroundColor Green
    }
    else {
        Write-Host "✗ Core dependencies not installed (run: feedback-install)" -ForegroundColor Red
    }
}

# Test Word export
function feedback-word {
    Write-Host "Testing Word export functionality..." -ForegroundColor Cyan
    
    $sampleData = @{
        person = "John Doe"
        time_range = "Q4 2023"
        strengths = @(
            "Excellent communication skills",
            "Strong leadership in team projects",
            "Proactive problem solving"
        )
        growth_opportunities = @(
            "Could improve documentation practices",
            "Consider mentoring junior team members"
        )
        example_behaviors = @(
            "Led the quarterly planning session effectively",
            "Resolved customer issue within SLA",
            "Collaborated cross-team on integration project"
        )
        recommended_feedback_text = "John consistently demonstrates strong leadership and technical skills. He excels at communication and problem-solving, making him a valuable team member. To further grow, John could focus on documentation and mentoring others."
        anonymous_version = "This team member consistently demonstrates strong leadership and technical skills. They excel at communication and problem-solving, making them a valuable contributor. To further grow, they could focus on documentation and mentoring others."
    }
    
    try {
        $pythonCode = @"
from src.service.word_export import export_to_word
import json

sample_data = json.loads('''$($sampleData | ConvertTo-Json -Compress)''')
filepath = export_to_word(sample_data, data_type='feedback_packet')
print(f'✓ Word document created: {filepath.name}')
print('ℹ Opening document in Microsoft Word...')
"@
        
        python -c $pythonCode
    }
    catch {
        Write-Host "✗ Failed to create Word document: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "ℹ Make sure python-docx is installed: pip install python-docx" -ForegroundColor Yellow
    }
}

# Test notification functionality
function feedback-notify {
    Write-Host "Testing notification functionality..." -ForegroundColor Cyan
    
    try {
        $pythonCode = @"
from src.service.notify import test_notifications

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
"@
        
        python -c $pythonCode
    }
    catch {
        Write-Host "✗ Failed to send notifications: $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Show help
function feedback-help {
    Write-Host @"
Connect Agent - PowerShell Commands
=====================================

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
  • Run commands in separate PowerShell windows
  • Use 'feedback-health' to verify everything is working
  • Press Ctrl+C to stop running services
"@ -ForegroundColor Cyan
}

# Alias for help
Set-Alias -Name feedback -Value feedback-help

# ===== Setup Instructions =====
Write-Host @"
╔════════════════════════════════════════════════════════╗
║   Connect Agent - PowerShell Functions Loaded         ║
╚════════════════════════════════════════════════════════╝

Quick commands available:
  feedback-api      - Start API (port 8000)
  feedback-ui       - Start UI (port 3000)
  feedback-batch    - Batch process
  feedback-test     - Run tests
  feedback-install  - Install deps
  feedback-health   - Check status
  feedback-word     - Test Word export
  feedback-notify   - Test notifications
  feedback-help     - Show this message

Run in separate windows for best experience!
"@ -ForegroundColor Green