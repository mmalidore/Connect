#!/usr/bin/env python
"""
Connect Agent - Unified Developer CLI

Simple commands for all common operations:
    python dev.py api       - Start API service
    python dev.py ui        - Start web UI
    python dev.py batch     - Run batch processor
    python dev.py test      - Run tests
    python dev.py install   - Install dependencies
"""

import sys
import subprocess
import os
from pathlib import Path


class Colors:
    """Terminal colors for output."""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    """Print a formatted header."""
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*50}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{text.center(50)}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*50}{Colors.END}\n")


def print_success(text):
    """Print success message."""
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")


def print_error(text):
    """Print error message."""
    print(f"{Colors.RED}✗ {text}{Colors.END}")


def print_info(text):
    """Print info message."""
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")


def run_command(cmd, shell=False):
    """Run a command and return exit code."""
    try:
        result = subprocess.run(cmd, shell=shell)
        return result.returncode
    except KeyboardInterrupt:
        print_error("Interrupted by user")
        return 1
    except Exception as e:
        print_error(f"Error running command: {e}")
        return 1


def cmd_api():
    """Start FastAPI service."""
    print_header("Starting FastAPI Service")
    print_info("API will run on http://localhost:8000")
    print_info("API docs: http://localhost:8000/docs")
    print_info("Press Ctrl+C to stop\n")
    return run_command([
        sys.executable, "-m", "uvicorn",
        "src.service.api:app",
        "--reload",
        "--port", "8000"
    ])


def cmd_ui():
    """Start web UI."""
    print_header("Starting React Web UI")
    print_info("UI will run on http://localhost:3000")
    print_info("Press Ctrl+C to stop\n")

    # Check if npm is installed
    if run_command(["npm", "--version"], shell=True) != 0:
        print_error("npm is not installed or not in PATH")
        return 1

    os.chdir("web")
    return run_command(["npm", "start"])


def cmd_batch():
    """Run batch processor."""
    print_header("Running Batch Processor")

    # Create directories if they don't exist
    Path("input").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)

    print_info("Processing all .txt files in ./input")
    print_info("Output will be saved to ./output\n")

    return run_command([
        sys.executable, "-m", "src.agent.loop",
        "--batch-dir", "./input",
        "--batch-output-dir", "./output"
    ])


def cmd_test():
    """Run tests."""
    print_header("Running Tests")
    print_info("Running test suite with verbose output\n")

    return run_command(["pytest", "tests/", "-v", "--tb=short"])


def cmd_test_rubric():
    """Run rubric tests."""
    print_header("Running Feedback Rubric Tests")
    return run_command(["pytest", "tests/test_feedback_rubric.py", "-v"])


def cmd_test_clustering():
    """Run clustering tests."""
    print_header("Running Strength Clustering Tests")
    return run_command(["pytest", "tests/test_strength_clustering.py", "-v"])


def cmd_test_api():
    """Run API tests."""
    print_header("Running API Service Tests")
    return run_command(["pytest", "tests/service/test_api.py", "-v"])


def cmd_coverage():
    """Generate coverage report."""
    print_header("Generating Coverage Report")
    print_info("Generating test coverage analysis\n")

    return run_command([
        "pytest", "tests/",
        "--cov=src",
        "--cov-report=html",
        "--cov-report=term"
    ])


def cmd_install():
    """Install dependencies."""
    print_header("Installing Dependencies")

    print_info("Installing Python dependencies...")
    if run_command([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"]) != 0:
        print_error("Failed to install Python dependencies")
        return 1
    print_success("Python dependencies installed")

    print_info("Installing Node dependencies...")
    os.chdir("web")
    if run_command(["npm", "install"]) != 0:
        print_error("Failed to install Node dependencies")
        return 1
    os.chdir("..")
    print_success("Node dependencies installed")

    return 0


def cmd_format():
    """Format code."""
    print_header("Formatting Code")

    print_info("Formatting Python code...")
    run_command(["black", "src/", "tests/", "--line-length", "100"])

    print_info("Formatting Node code...")
    os.chdir("web")
    run_command(["npm", "run", "format"], shell=True)
    os.chdir("..")

    print_success("Code formatted")
    return 0


def cmd_lint():
    """Run linters."""
    print_header("Running Linters")

    print_info("Running Python linter...")
    run_command(["flake8", "src/", "tests/", "--max-line-length=100"])

    print_info("Running TypeScript linter...")
    os.chdir("web")
    run_command(["npm", "run", "lint"], shell=True)
    os.chdir("..")

    return 0


def cmd_clean():
    """Clean build artifacts."""
    print_header("Cleaning Up")

    import shutil

    dirs_to_clean = [
        "__pycache__",
        ".pytest_cache",
        "htmlcov",
        ".coverage",
        "web/node_modules",
        "web/build"
    ]

    for dir_name in dirs_to_clean:
        if Path(dir_name).exists():
            try:
                shutil.rmtree(dir_name)
                print_success(f"Removed {dir_name}")
            except Exception as e:
                print_error(f"Failed to remove {dir_name}: {e}")

    # Remove .pyc files
    for pyc_file in Path(".").rglob("*.pyc"):
        try:
            pyc_file.unlink()
        except Exception:
            pass

    print_success("Cleanup complete")
    return 0


def cmd_health():
    """Check system health."""
    print_header("System Health Check")

    # Check API
    print_info("Checking API status...")
    result = subprocess.run(
        ["curl", "-s", "http://localhost:8000/health"],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        print_success("API is running")
    else:
        print_info("API is not running (expected if not started)")

    # Check Python
    print_info("Checking Python...")
    result = subprocess.run([sys.executable, "--version"], capture_output=True, text=True)
    if result.returncode == 0:
        print_success(f"Python {result.stdout.strip()}")
    else:
        print_error("Python not found")

    # Check npm
    print_info("Checking npm...")
    result = subprocess.run(["npm", "--version"], capture_output=True, text=True, shell=True)
    if result.returncode == 0:
        print_success(f"npm {result.stdout.strip()}")
    else:
        print_error("npm not found")

    # Check dependencies
    print_info("Checking Python dependencies...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "show", "fastapi"],
        capture_output=True
    )
    if result.returncode == 0:
        print_success("Core dependencies installed")
    else:
        print_error("Core dependencies not installed")

    return 0


def cmd_word():
    """Test Word export functionality."""
    print_header("Testing Word Export")

    # Create sample feedback packet data
    sample_data = {
        "person": "John Doe",
        "time_range": "Q4 2023",
        "strengths": [
            "Excellent communication skills",
            "Strong leadership in team projects",
            "Proactive problem solving"
        ],
        "growth_opportunities": [
            "Could improve documentation practices",
            "Consider mentoring junior team members"
        ],
        "example_behaviors": [
            "Led the quarterly planning session effectively",
            "Resolved customer issue within SLA",
            "Collaborated cross-team on integration project"
        ],
        "recommended_feedback_text": "John consistently demonstrates strong leadership and technical skills. He excels at communication and problem-solving, making him a valuable team member. To further grow, John could focus on documentation and mentoring others.",
        "anonymous_version": "This team member consistently demonstrates strong leadership and technical skills. They excel at communication and problem-solving, making them a valuable contributor. To further grow, they could focus on documentation and mentoring others."
    }

    print_info("Creating sample Word document...")
    print_info("Data type: feedback_packet")

    try:
        from src.service.word_export import export_to_word
        filepath = export_to_word(sample_data, data_type="feedback_packet")
        print_success(f"Word document created: {filepath}")
        print_info("Opening document in Microsoft Word...")
        return 0
    except ImportError as e:
        print_error(f"python-docx not installed: {e}")
        print_info("Install with: pip install python-docx")
        return 1
    except Exception as e:
        print_error(f"Failed to create Word document: {e}")
        return 1


def cmd_notify():
    """Test notification functionality."""
    print_header("Testing Notifications")

    print_info("Sending test notification to all configured channels...")

    try:
        from src.service.notify import test_notifications
        results = test_notifications()

        successful = sum(1 for success in results.values() if success)
        total = len(results)

        if successful > 0:
            print_success(f"Notifications sent successfully to {successful}/{total} channels")
            for channel, success in results.items():
                status = "✓" if success else "✗"
                print(f"  {status} {channel}")
        else:
            print_error("No notifications were sent successfully")
            print_info("Check your environment variables:")
            print_info("  SLACK_WEBHOOK_URL - for Slack webhooks")
            print_info("  SLACK_BOT_TOKEN + SLACK_CHANNEL - for Slack bot")
            print_info("  TEAMS_WEBHOOK_URL - for Microsoft Teams")

        return 0 if successful > 0 else 1

    except Exception as e:
        print_error(f"Failed to send notifications: {e}")
        return 1


def cmd_help():
    """Show help."""
    print(f"""{Colors.BOLD}{Colors.CYAN}
Connect Agent - Developer CLI
{Colors.END}

{Colors.BOLD}Usage:{Colors.END}
  python dev.py <command>

{Colors.BOLD}Commands:{Colors.END}

  {Colors.GREEN}Quick Start:{Colors.END}
    api              Start FastAPI service (port 8000)
    ui               Start React web UI (port 3000)
    batch            Run batch processor
    test             Run all tests
    test-rubric      Run feedback rubric tests
    test-clustering  Run strength clustering tests
    test-api         Run API service tests

  {Colors.GREEN}Development:{Colors.END}
    install          Install all dependencies
    format           Format code
    lint             Run linters
    coverage         Generate coverage report
    clean            Clean build artifacts

  {Colors.GREEN}Utilities:{Colors.END}
    health           Check system health
    word             Test Word export functionality
    notify           Test notification functionality
    help             Show this message

{Colors.BOLD}Examples:{Colors.END}
  python dev.py api           # Start API service
  python dev.py ui            # Start web UI
  python dev.py batch         # Process batch files
  python dev.py test          # Run all tests
  python dev.py install       # Install dependencies

{Colors.BOLD}Tips:{Colors.END}
  • Run commands in separate terminals
  • Use 'health' to verify everything is working
  • Check OUTPUT for http://localhost:8000 and :3000
  • Press Ctrl+C to stop running services
""")
    return 0


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        cmd_help()
        return 0

    command = sys.argv[1].lower()

    commands = {
        "api": cmd_api,
        "ui": cmd_ui,
        "batch": cmd_batch,
        "test": cmd_test,
        "test-rubric": cmd_test_rubric,
        "test-clustering": cmd_test_clustering,
        "test-api": cmd_test_api,
        "coverage": cmd_coverage,
        "install": cmd_install,
        "format": cmd_format,
        "lint": cmd_lint,
        "clean": cmd_clean,
        "health": cmd_health,
        "word": cmd_word,
        "notify": cmd_notify,
        "help": cmd_help,
        "-h": cmd_help,
        "--help": cmd_help,
    }

    if command not in commands:
        print_error(f"Unknown command: {command}")
        cmd_help()
        return 1

    try:
        return commands[command]()
    except Exception as e:
        print_error(f"Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())