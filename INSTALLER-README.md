# Connect Agent - Unified Installer

This directory contains cross-platform installer scripts for the Connect Activity & Feedback Intelligence Agent.

## Available Installers

### Windows (`install-windows.ps1`)
- **Requirements**: PowerShell 5.1+, Python 3.8+
- **Installation Path**: `%LOCALAPPDATA%\ConnectAgent` (default)
- **Features**:
  - Automatic Python installation if not present
  - Virtual environment setup
  - Desktop shortcuts creation
  - Environment variable configuration
  - Optional auto-start service

### macOS (`install-macos.sh`)
- **Requirements**: macOS 10.10+, Xcode Command Line Tools
- **Installation Path**: `~/Applications/ConnectAgent` (default)
- **Features**:
  - Homebrew and Python installation
  - Virtual environment setup
  - Desktop shortcuts creation
  - Launch Agent configuration for auto-start
  - Environment variable configuration

### Linux (`install-linux.sh`)
- **Requirements**: systemd-based Linux distribution
- **Installation Path**: `~/.local/share/connect-agent` (default)
- **Features**:
  - Automatic package manager detection (apt, dnf, yum, pacman, zypper)
  - Python and Node.js installation
  - Virtual environment setup
  - Desktop shortcuts creation (.desktop files)
  - Systemd service configuration for auto-start
  - Environment variable configuration

## Installation Instructions

### Windows
```powershell
# Run in PowerShell as Administrator
.\install-windows.ps1

# Or specify custom path
.\install-windows.ps1 "C:\MyApps\ConnectAgent"

# With options
.\install-windows.ps1 --auto-start --force
```

### macOS
```bash
# Make executable and run
chmod +x install-macos.sh
./install-macos.sh

# Or specify custom path
./install-macos.sh ~/MyApps/ConnectAgent

# With options
./install-macos.sh --auto-start --skip-shortcuts
```

### Linux
```bash
# Make executable and run
chmod +x install-linux.sh
./install-linux.sh

# Or specify custom path
./install-linux.sh ~/.myapps/connect-agent

# With options
./install-linux.sh --auto-start --force
```

## Installation Options

All installers support the following command-line options:

- `--auto-start`: Configure the API service to start automatically on system boot/login
- `--skip-shortcuts`: Skip creating desktop/application shortcuts
- `--force`: Force installation even if the target directory already exists

## Post-Installation Setup

After installation, you need to configure your environment:

1. **Copy environment template**:
   ```bash
   cp .env.template .env
   ```

2. **Configure your settings in `.env`**:
   - `CONNECT_API_KEY`: Your API key
   - `SLACK_WEBHOOK_URL`: Slack webhook URL (optional)
   - `SLACK_BOT_TOKEN`: Slack bot token (optional)
   - `TEAMS_WEBHOOK_URL`: Microsoft Teams webhook URL (optional)

3. **Start the services**:
   - **API**: `python dev.py api`
   - **Web UI**: `cd web && npm start`

## Desktop Shortcuts

The installers create convenient shortcuts:

- **Windows**: Desktop shortcuts for API and Web UI
- **macOS**: Desktop command files for API and Web UI
- **Linux**: .desktop files in `~/.local/share/applications/`

## Auto-Start Configuration

When using `--auto-start`:

- **Windows**: Creates a scheduled task
- **macOS**: Configures a Launch Agent
- **Linux**: Creates a systemd service

## Uninstallation

Each installer creates an `uninstall.sh` (or `uninstall.ps1` on Windows) script in the installation directory that can be used to cleanly remove the application.

## Troubleshooting

### Common Issues

1. **Permission Errors**:
   - Windows: Run PowerShell as Administrator
   - macOS/Linux: Use `sudo` if installing system-wide

2. **Python Not Found**:
   - Installers will attempt to install Python automatically
   - On Linux, ensure your package manager is available

3. **Node.js Dependencies**:
   - Installers will install Node.js if not present
   - Web UI requires Node.js for development

4. **Firewall/Antivirus**:
   - May need to allow the application through firewall
   - Add installation directory to antivirus exclusions

### Manual Installation

If automated installers fail, you can install manually:

1. Create a virtual environment: `python3 -m venv venv`
2. Activate: `source venv/bin/activate` (Linux/macOS) or `venv\Scripts\activate` (Windows)
3. Install dependencies: `pip install -r requirements.txt`
4. Install web dependencies: `cd web && npm install`
5. Configure environment: `cp .env.template .env`
6. Start API: `python dev.py api`
7. Start Web UI: `cd web && npm start`

## Support

For issues with installation or usage, check the main project documentation or create an issue in the repository.