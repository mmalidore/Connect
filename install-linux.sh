#!/bin/bash
# Connect Agent - Linux Installer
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
DEFAULT_INSTALL_PATH="$HOME/.local/share/connect-agent"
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

detect_package_manager() {
    if check_command apt-get; then
        echo "apt"
    elif check_command dnf; then
        echo "dnf"
    elif check_command yum; then
        echo "yum"
    elif check_command pacman; then
        echo "pacman"
    elif check_command zypper; then
        echo "zypper"
    else
        echo "unknown"
    fi
}

install_python() {
    local package_manager="$1"

    print_info "Installing Python..."

    case "$package_manager" in
        apt)
            sudo apt-get update
            sudo apt-get install -y python3 python3-venv python3-pip
            ;;
        dnf)
            sudo dnf install -y python3 python3-pip
            ;;
        yum)
            sudo yum install -y python3 python3-pip
            ;;
        pacman)
            sudo pacman -S --noconfirm python python-pip
            ;;
        zypper)
            sudo zypper install -y python3 python3-pip
            ;;
        *)
            print_error "Unsupported package manager. Please install Python 3.8+ manually."
            return 1
            ;;
    esac

    print_success "Python installed"
}

install_nodejs() {
    local package_manager="$1"

    print_info "Installing Node.js..."

    case "$package_manager" in
        apt)
            curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash -
            sudo apt-get install -y nodejs
            ;;
        dnf)
            sudo dnf install -y nodejs npm
            ;;
        yum)
            curl -fsSL https://rpm.nodesource.com/setup_lts.x | sudo bash -
            sudo yum install -y nodejs
            ;;
        pacman)
            sudo pacman -S --noconfirm nodejs npm
            ;;
        zypper)
            sudo zypper install -y nodejs npm
            ;;
        *)
            print_error "Unsupported package manager. Please install Node.js manually."
            return 1
            ;;
    esac

    print_success "Node.js installed"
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

    cd "$web_path"
    npm install
    cd - >/dev/null

    print_success "Node.js dependencies installed"
}

create_desktop_shortcuts() {
    print_info "Creating desktop shortcuts..."

    local applications_dir="$HOME/.local/share/applications"

    mkdir -p "$applications_dir"

    # API desktop file
    cat > "$applications_dir/connect-agent-api.desktop" << EOF
[Desktop Entry]
Name=Connect Agent API
Comment=Start Connect Agent API Service
Exec=$INSTALL_PATH/venv/bin/python $INSTALL_PATH/dev.py api
Icon=utilities-terminal
Terminal=true
Type=Application
Categories=Development;
EOF

    # Web UI desktop file
    cat > "$applications_dir/connect-agent-web.desktop" << EOF
[Desktop Entry]
Name=Connect Agent Web UI
Comment=Start Connect Agent Web UI
Exec=sh -c "cd $INSTALL_PATH/web && npm start"
Icon=web-browser
Terminal=true
Type=Application
Categories=Development;
EOF

    # Update desktop database
    if check_command update-desktop-database; then
        update-desktop-database "$applications_dir"
    fi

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

setup_systemd_service() {
    local auto_start="$1"

    if [[ "$auto_start" != "true" ]]; then
        return
    fi

    print_info "Setting up API systemd service..."

    local service_file="/etc/systemd/system/connect-agent-api.service"
    local python_exe="$INSTALL_PATH/venv/bin/python"

    sudo tee "$service_file" > /dev/null << EOF
[Unit]
Description=Connect Agent API Service
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$INSTALL_PATH
ExecStart=$python_exe -m uvicorn src.service.api:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

    sudo systemctl daemon-reload
    sudo systemctl enable connect-agent-api
    sudo systemctl start connect-agent-api

    print_success "API systemd service configured and started"
}

create_uninstaller() {
    cat > "$INSTALL_PATH/uninstall.sh" << EOF
#!/bin/bash
# Connect Agent Uninstaller

echo "Connect Agent Uninstaller"
echo ""

# Stop services
echo "Stopping services..."
sudo systemctl stop connect-agent-api 2>/dev/null || true
sudo systemctl disable connect-agent-api 2>/dev/null || true
sudo rm -f /etc/systemd/system/connect-agent-api.service
sudo systemctl daemon-reload

# Remove installation directory
echo "Removing installation directory..."
rm -rf "$INSTALL_PATH"

# Remove desktop shortcuts
echo "Removing desktop shortcuts..."
rm -f ~/.local/share/applications/connect-agent-*.desktop
update-desktop-database ~/.local/share/applications 2>/dev/null || true

echo "✓ Uninstallation complete"
EOF

    chmod +x "$INSTALL_PATH/uninstall.sh"
    print_success "Uninstaller created: $INSTALL_PATH/uninstall.sh"
}

# ===== Main Installation Logic =====

print_header "Connect Agent - Linux Installer"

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

# Detect package manager
PACKAGE_MANAGER=$(detect_package_manager)
if [[ "$PACKAGE_MANAGER" == "unknown" ]]; then
    print_error "Could not detect package manager. Please install dependencies manually."
    exit 1
fi

print_info "Detected package manager: $PACKAGE_MANAGER"

try
    # Check Python installation
    print_info "Checking Python installation..."
    if ! check_command python3; then
        install_python "$PACKAGE_MANAGER"
    fi

    python3 --version
    print_success "Python is available"

    # Check Node.js installation
    print_info "Checking Node.js installation..."
    if ! check_command node || ! check_command npm; then
        install_nodejs "$PACKAGE_MANAGER"
    fi

    node --version
    npm --version
    print_success "Node.js is available"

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

    # Setup systemd service if requested
    setup_systemd_service "$AUTO_START_API"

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
        print_info "API service is configured to start automatically on boot."
    fi

catch
    print_error "Installation failed: $?"
    print_info "Rolling back installation..."
    rm -rf "$INSTALL_PATH"
    exit 1