#!/bin/bash
# Connect Agent - macOS Installer
# Run this script to set up the Connect Activity & Feedback Intelligence Agent

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Default installation path
DEFAULT_INSTALL_PATH="$HOME/Applications/ConnectAgent"
INSTALL_PATH="${1:-$DEFAULT_INSTALL_PATH}"

# Helper functions
print_header() {
    echo ""
    echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
    printf "${CYAN}%*s${NC}\n" $(( (${#1} + 62) / 2)) "$1"
    echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
    echo ""
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

check_command() {
    if ! command -v "$1" >/dev/null 2>&1; then
        print_error "$1 is not installed or not in PATH"
        return 1
    fi
    return 0
}

install_homebrew() {
    print_info "Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

    # Add Homebrew to PATH for this session
    if [[ -f /opt/homebrew/bin/brew ]]; then
        eval "$(/opt/homebrew/bin/brew shellenv)"
    elif [[ -f /usr/local/bin/brew ]]; then
        eval "$(/usr/local/bin/brew shellenv)"
    fi

    print_success "Homebrew installed"
}

install_python() {
    print_info "Installing Python..."

    if ! check_command brew; then
        install_homebrew
    fi

    brew install python@3.9
    print_success "Python installed"

    # Ensure Python is in PATH
    PYTHON_PATH="$(brew --prefix python@3.9)/bin/python3"
    if [[ ! -f "$PYTHON_PATH" ]]; then
        PYTHON_PATH="$(brew --prefix python@3.11)/bin/python3"
    fi

    echo "export PATH=\"$PYTHON_PATH:\$PATH\"" >> ~/.zshrc
    echo "export PATH=\"$PYTHON_PATH:\$PATH\"" >> ~/.bash_profile
    export PATH="$PYTHON_PATH:$PATH"
}

setup_virtual_environment() {
    local venv_path="$1"

    print_info "Setting up Python virtual environment at $venv_path..."

    python3 -m venv "$venv_path"

    # Activate virtual environment
    source "$venv_path/bin/activate"

    # Upgrade pip
    python -m pip install --upgrade pip

    print_success "Virtual environment created"
}

install_requirements() {
    local venv_path="$1"
    local requirements_path="$2"

    print_info "Installing Python requirements..."

    source "$venv_path/bin/activate"
    pip install -r "$requirements_path"

    print_success "Python dependencies installed"
}

install_node_dependencies() {
    local web_path="$1"

    print_info "Installing Node.js dependencies..."

    if ! check_command npm; then
        print_warning "npm not found. Installing Node.js..."
        if check_command brew; then
            brew install node
        else
            print_error "Please install Node.js manually and run 'npm install' in the web directory."
            return 1
        fi
    fi

    cd "$web_path"
    npm install
    cd - >/dev/null

    print_success "Node.js dependencies installed"
}

create_desktop_shortcuts() {
    print_info "Creating desktop shortcuts..."

    local apps_dir="$HOME/Desktop"

    # API shortcut
    cat > "$apps_dir/Connect Agent API.command" << EOF
#!/bin/bash
cd "$INSTALL_PATH"
source venv/bin/activate
python dev.py api
EOF
    chmod +x "$apps_dir/Connect Agent API.command"

    # Web UI shortcut
    cat > "$apps_dir/Connect Agent Web UI.command" << EOF
#!/bin/bash
cd "$INSTALL_PATH/web"
npm start
EOF
    chmod +x "$apps_dir/Connect Agent Web UI.command"

    print_success "Desktop shortcuts created"
}

register_environment_variables() {
    print_info "Setting up environment variables..."

    # Create .env file template
    cat > "$INSTALL_PATH/.env.template" << 'EOF'
# Connect Agent Environment Configuration
# Copy this file to .env and configure your settings

# API Configuration
CONNECT_API_KEY=your-api-key-here

# Notification Configuration (Optional)
# Slack webhook URL for notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK

# Slack bot token for advanced notifications
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_CHANNEL=#general

# Microsoft Teams webhook URL
TEAMS_WEBHOOK_URL=https://outlook.office.com/webhook/YOUR/TEAMS/WEBHOOK

# Word Export Configuration
WORD_EXPORT_DIR=./output
EOF

    print_success "Environment template created: $INSTALL_PATH/.env.template"
    print_info "Copy .env.template to .env and configure your settings"
}

setup_launch_agent() {
    local auto_start="$1"

    if [[ "$auto_start" != "true" ]]; then
        return
    fi

    print_info "Setting up API auto-start..."

    local plist_path="$HOME/Library/LaunchAgents/com.connectagent.api.plist"
    local python_exe="$INSTALL_PATH/venv/bin/python"

    cat > "$plist_path" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.connectagent.api</string>
    <key>ProgramArguments</key>
    <array>
        <string>$python_exe</string>
        <string>-m</string>
        <string>uvicorn</string>
        <string>src.service.api:app</string>
        <string>--host</string>
        <string>0.0.0.0</string>
        <string>--port</string>
        <string>8000</string>
    </array>
    <key>WorkingDirectory</key>
    <string>$INSTALL_PATH</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>$HOME/Library/Logs/connect-agent-api.log</string>
    <key>StandardErrorPath</key>
    <string>$HOME/Library/Logs/connect-agent-api-error.log</string>
</dict>
</plist>
EOF

    launchctl load "$plist_path"
    print_success "API auto-start configured"
}

create_uninstaller() {
    cat > "$INSTALL_PATH/uninstall.sh" << EOF
#!/bin/bash
# Connect Agent Uninstaller

echo "Connect Agent Uninstaller"
echo ""

# Stop services
echo "Stopping services..."
launchctl unload ~/Library/LaunchAgents/com.connectagent.api.plist 2>/dev/null || true

# Remove installation directory
echo "Removing installation directory..."
rm -rf "$INSTALL_PATH"

# Remove desktop shortcuts
echo "Removing desktop shortcuts..."
rm -f ~/Desktop/Connect\ Agent\ API.command
rm -f ~/Desktop/Connect\ Agent\ Web\ UI.command

echo "✓ Uninstallation complete"
EOF

    chmod +x "$INSTALL_PATH/uninstall.sh"
    print_success "Uninstaller created: $INSTALL_PATH/uninstall.sh"
}

# ===== Main Installation Logic =====

print_header "Connect Agent - macOS Installer"

# Parse command line arguments
AUTO_START_API=false
SKIP_SHORTCUTS=false
FORCE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        --auto-start)
            AUTO_START_API=true
            shift
            ;;
        --skip-shortcuts)
            SKIP_SHORTCUTS=true
            shift
            ;;
        --force)
            FORCE=true
            shift
            ;;
        *)
            INSTALL_PATH="$1"
            shift
            ;;
    esac
done

print_info "Install Path: $INSTALL_PATH"
print_info "Auto-start API: $AUTO_START_API"
print_info "Skip Shortcuts: $SKIP_SHORTCUTS"

# Check if already installed
if [[ -d "$INSTALL_PATH" && "$FORCE" != "true" ]]; then
    print_warning "Connect Agent appears to already be installed at $INSTALL_PATH"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_info "Installation cancelled."
        exit 0
    fi
fi

# Check macOS version
if [[ "$(sw_vers -productVersion | cut -d. -f1)" -lt 10 ]]; then
    print_error "macOS 10.10 or later is required"
    exit 1
fi

try
    # Check Python installation
    print_info "Checking Python installation..."
    if ! check_command python3; then
        install_python
    fi

    python3 --version
    print_success "Python is available"

    # Check Xcode Command Line Tools
    print_info "Checking Xcode Command Line Tools..."
    if ! xcode-select -p >/dev/null 2>&1; then
        print_info "Installing Xcode Command Line Tools..."
        xcode-select --install
        print_info "Please complete the Xcode Command Line Tools installation, then re-run this script."
        exit 1
    fi

    # Create installation directory
    print_info "Creating installation directory..."
    rm -rf "$INSTALL_PATH"
    mkdir -p "$INSTALL_PATH"
    print_success "Installation directory created"

    # Copy project files (assuming this script is run from the project directory)
    print_info "Copying project files..."
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    cp -r "$SCRIPT_DIR"/* "$INSTALL_PATH"/ 2>/dev/null || cp -r ./* "$INSTALL_PATH"/
    print_success "Project files copied"

    # Setup virtual environment
    VENV_PATH="$INSTALL_PATH/venv"
    setup_virtual_environment "$VENV_PATH"

    # Install requirements
    REQUIREMENTS_PATH="$INSTALL_PATH/requirements.txt"
    if [[ -f "$REQUIREMENTS_PATH" ]]; then
        install_requirements "$VENV_PATH" "$REQUIREMENTS_PATH"
    fi

    # Install Node dependencies
    WEB_PATH="$INSTALL_PATH/web"
    if [[ -d "$WEB_PATH" ]]; then
        install_node_dependencies "$WEB_PATH"
    fi

    # Register environment variables
    register_environment_variables

    # Setup auto-start if requested
    setup_launch_agent "$AUTO_START_API"

    # Create desktop shortcuts
    if [[ "$SKIP_SHORTCUTS" != "true" ]]; then
        create_desktop_shortcuts
    fi

    # Create uninstaller
    create_uninstaller

    print_header "Installation Complete"

    print_success "Connect Agent installed successfully!"
    echo ""
    print_info "Installation Path: $INSTALL_PATH"
    print_info "Virtual Environment: $VENV_PATH"
    echo ""
    print_info "Next Steps:"
    print_info "1. Copy $INSTALL_PATH/.env.template to $INSTALL_PATH/.env"
    print_info "2. Configure your API keys and notification settings in .env"
    print_info "3. Start the API: source $VENV_PATH/bin/activate && python dev.py api"
    print_info "4. Start the Web UI: cd $INSTALL_PATH/web && npm start"
    echo ""
    print_info "Desktop shortcuts have been created for quick access."
    if [[ "$AUTO_START_API" == "true" ]]; then
        print_info "API service is configured to start automatically on login."
    fi

catch
    print_error "Installation failed: $?"
    print_info "Rolling back installation..."
    rm -rf "$INSTALL_PATH"
    exit 1