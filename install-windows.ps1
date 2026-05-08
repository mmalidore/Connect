# Connect Agent - Windows Installer
# Run this script as Administrator to set up the Connect Activity & Feedback Intelligence Agent

param(
    [string]$InstallPath = "$env:ProgramFiles\ConnectAgent",
    [string]$PythonVersion = "3.9",
    [switch]$SkipShortcuts,
    [switch]$AutoStartApi,
    [switch]$Force
)

# Requires PowerShell 5.1 or later
#Requires -Version 5.1

# Set error action preference
$ErrorActionPreference = "Stop"

# Colors for output
$Green = "Green"
$Yellow = "Yellow"
$Red = "Red"
$Cyan = "Cyan"
$White = "White"

function Write-Header {
    param([string]$Text)
    Write-Host ""
    Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $Cyan
    Write-Host "  $Text" -ForegroundColor $Cyan
    Write-Host "═══════════════════════════════════════════════════════════════" -ForegroundColor $Cyan
    Write-Host ""
}

function Write-Success {
    param([string]$Text)
    Write-Host "✓ $Text" -ForegroundColor $Green
}

function Write-Warning {
    param([string]$Text)
    Write-Host "⚠ $Text" -ForegroundColor $Yellow
}

function Write-Error {
    param([string]$Text)
    Write-Host "✗ $Text" -ForegroundColor $Red
}

function Write-Info {
    param([string]$Text)
    Write-Host "ℹ $Text" -ForegroundColor $White
}

function Test-Administrator {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Get-PythonExecutable {
    # Check for python.exe in PATH
    try {
        $pythonPath = Get-Command python -ErrorAction Stop
        return $pythonPath.Source
    }
    catch {
        # Check for python3.exe
        try {
            $pythonPath = Get-Command python3 -ErrorAction Stop
            return $pythonPath.Source
        }
        catch {
            return $null
        }
    }
}

function Install-Python {
    Write-Info "Python not found. Installing Python $PythonVersion..."

    $pythonInstallerUrl = "https://www.python.org/ftp/python/$PythonVersion.0/python-$PythonVersion.0-amd64.exe"
    $installerPath = "$env:TEMP\python-installer.exe"

    try {
        Write-Info "Downloading Python installer..."
        Invoke-WebRequest -Uri $pythonInstallerUrl -OutFile $installerPath

        Write-Info "Running Python installer..."
        $process = Start-Process -FilePath $installerPath -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1" -Wait -PassThru

        if ($process.ExitCode -eq 0) {
            Write-Success "Python installed successfully"
            # Refresh PATH
            $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
        }
        else {
            throw "Python installation failed with exit code $($process.ExitCode)"
        }
    }
    catch {
        Write-Error "Failed to install Python: $_"
        throw
    }
    finally {
        if (Test-Path $installerPath) {
            Remove-Item $installerPath -Force
        }
    }
}

function Setup-VirtualEnvironment {
    param([string]$VenvPath)

    Write-Info "Setting up Python virtual environment at $VenvPath..."

    $pythonExe = Get-PythonExecutable
    if (-not $pythonExe) {
        throw "Python executable not found"
    }

    # Create virtual environment
    & $pythonExe -m venv $VenvPath

    # Activate and upgrade pip
    $activateScript = Join-Path $VenvPath "Scripts\Activate.ps1"
    & $activateScript

    # Upgrade pip
    & (Join-Path $VenvPath "Scripts\python.exe") -m pip install --upgrade pip

    Write-Success "Virtual environment created"
}

function Install-Requirements {
    param([string]$VenvPath, [string]$RequirementsPath)

    Write-Info "Installing Python requirements..."

    $pipExe = Join-Path $VenvPath "Scripts\pip.exe"
    & $pipExe install -r $RequirementsPath

    Write-Success "Python dependencies installed"
}

function Install-NodeDependencies {
    param([string]$WebPath)

    Write-Info "Installing Node.js dependencies..."

    if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
        Write-Warning "npm not found. Skipping Node.js dependencies installation."
        Write-Info "Please install Node.js manually and run 'npm install' in the web directory."
        return
    }

    Push-Location $WebPath
    try {
        & npm install
        Write-Success "Node.js dependencies installed"
    }
    finally {
        Pop-Location
    }
}

function Create-DesktopShortcut {
    param([string]$TargetPath, [string]$ShortcutName, [string]$Description)

    $shell = New-Object -ComObject WScript.Shell
    $desktopPath = [Environment]::GetFolderPath("Desktop")
    $shortcutPath = Join-Path $desktopPath "$ShortcutName.lnk"

    $shortcut = $shell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = $TargetPath
    $shortcut.WorkingDirectory = Split-Path $TargetPath
    $shortcut.Description = $Description
    $shortcut.Save()

    Write-Success "Desktop shortcut created: $ShortcutName"
}

function Register-EnvironmentVariables {
    Write-Info "Setting up environment variables..."

    # Create .env file template
    $envTemplate = @"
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
"@

    $envPath = Join-Path $InstallPath ".env.template"
    $envTemplate | Out-File -FilePath $envPath -Encoding UTF8

    Write-Success "Environment template created: $envPath"
    Write-Info "Copy .env.template to .env and configure your settings"
}

function Setup-AutoStart {
    param([string]$VenvPath)

    if (-not $AutoStartApi) {
        return
    }

    Write-Info "Setting up API auto-start..."

    $taskName = "ConnectAgent-API"
    $pythonExe = Join-Path $VenvPath "Scripts\python.exe"
    $apiScript = Join-Path $InstallPath "src\service\api.py"

    # Create scheduled task for auto-start
    $action = New-ScheduledTaskAction -Execute $pythonExe -Argument "-m uvicorn src.service.api:app --host 0.0.0.0 --port 8000"
    $trigger = New-ScheduledTaskTrigger -AtStartup
    $settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
    $principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType ServiceAccount

    try {
        Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Force
        Write-Success "API auto-start configured"
    }
    catch {
        Write-Warning "Failed to configure auto-start: $_"
        Write-Info "You can manually start the API with: python dev.py api"
    }
}

function Create-Uninstaller {
    $uninstallerScript = @"
# Connect Agent Uninstaller
Write-Host "Connect Agent Uninstaller" -ForegroundColor Cyan
Write-Host ""

# Stop services
Write-Host "Stopping services..." -ForegroundColor Yellow
Get-ScheduledTask -TaskName "ConnectAgent-API" -ErrorAction SilentlyContinue | Stop-ScheduledTask
Unregister-ScheduledTask -TaskName "ConnectAgent-API" -Confirm:`$false -ErrorAction SilentlyContinue

# Remove installation directory
Write-Host "Removing installation directory..." -ForegroundColor Yellow
Remove-Item "$InstallPath" -Recurse -Force -ErrorAction SilentlyContinue

# Remove desktop shortcuts
Write-Host "Removing desktop shortcuts..." -ForegroundColor Yellow
Remove-Item "`$env:USERPROFILE\Desktop\Connect Agent API.lnk" -ErrorAction SilentlyContinue
Remove-Item "`$env:USERPROFILE\Desktop\Connect Agent Web UI.lnk" -ErrorAction SilentlyContinue

Write-Host "✓ Uninstallation complete" -ForegroundColor Green
"@

    $uninstallerPath = Join-Path $InstallPath "uninstall.ps1"
    $uninstallerScript | Out-File -FilePath $uninstallerPath -Encoding UTF8

    Write-Success "Uninstaller created: $uninstallerPath"
}

# ===== Main Installation Logic =====

Write-Header "Connect Agent - Windows Installer"

# Check administrator privileges
if (-not (Test-Administrator)) {
    Write-Error "This installer requires administrator privileges."
    Write-Info "Please run PowerShell as Administrator and try again."
    exit 1
}

Write-Info "Install Path: $InstallPath"
Write-Info "Python Version: $PythonVersion"
Write-Info "Skip Shortcuts: $SkipShortcuts"
Write-Info "Auto-start API: $AutoStartApi"

# Check if already installed
if ((Test-Path $InstallPath) -and -not $Force) {
    Write-Warning "Connect Agent appears to already be installed at $InstallPath"
    $response = Read-Host "Continue anyway? (y/N)"
    if ($response -notmatch "^[Yy]") {
        Write-Info "Installation cancelled."
        exit 0
    }
}

try {
    # Check Python installation
    Write-Info "Checking Python installation..."
    $pythonExe = Get-PythonExecutable
    if (-not $pythonExe) {
        Install-Python
        $pythonExe = Get-PythonExecutable
    }

    if ($pythonExe) {
        $pythonVersion = & $pythonExe --version
        Write-Success "Python found: $pythonVersion"
    }
    else {
        throw "Failed to locate or install Python"
    }

    # Create installation directory
    Write-Info "Creating installation directory..."
    if (Test-Path $InstallPath) {
        Remove-Item $InstallPath -Recurse -Force
    }
    New-Item -ItemType Directory -Path $InstallPath -Force | Out-Null
    Write-Success "Installation directory created"

    # Download or copy project files (assuming this script is run from the project directory)
    Write-Info "Copying project files..."
    $sourcePath = Split-Path $MyInvocation.MyCommand.Path
    Copy-Item "$sourcePath\*" $InstallPath -Recurse -Force
    Write-Success "Project files copied"

    # Setup virtual environment
    $venvPath = Join-Path $InstallPath "venv"
    Setup-VirtualEnvironment -VenvPath $venvPath

    # Install requirements
    $requirementsPath = Join-Path $InstallPath "requirements.txt"
    if (Test-Path $requirementsPath) {
        Install-Requirements -VenvPath $venvPath -RequirementsPath $requirementsPath
    }

    # Install Node dependencies
    $webPath = Join-Path $InstallPath "web"
    if (Test-Path $webPath) {
        Install-NodeDependencies -WebPath $webPath
    }

    # Register environment variables
    Register-EnvironmentVariables

    # Setup auto-start if requested
    Setup-AutoStart -VenvPath $venvPath

    # Create desktop shortcuts
    if (-not $SkipShortcuts) {
        $pythonExe = Join-Path $venvPath "Scripts\python.exe"
        Create-DesktopShortcut -TargetPath $pythonExe -ShortcutName "Connect Agent API" -Description "Start Connect Agent API Service"
        Create-DesktopShortcut -TargetPath "cmd.exe" -ShortcutName "Connect Agent Web UI" -Description "Start Connect Agent Web UI"
    }

    # Create uninstaller
    Create-Uninstaller

    Write-Header "Installation Complete"

    Write-Success "Connect Agent installed successfully!"
    Write-Info ""
    Write-Info "Installation Path: $InstallPath"
    Write-Info "Virtual Environment: $venvPath"
    Write-Info ""
    Write-Info "Next Steps:"
    Write-Info "1. Copy $InstallPath\.env.template to $InstallPath\.env"
    Write-Info "2. Configure your API keys and notification settings in .env"
    Write-Info "3. Start the API: $venvPath\Scripts\python.exe dev.py api"
    Write-Info "4. Start the Web UI: cd $InstallPath\web && npm start"
    Write-Info ""
    Write-Info "Desktop shortcuts have been created for quick access."
    if ($AutoStartApi) {
        Write-Info "API service is configured to start automatically on system boot."
    }

}
catch {
    Write-Error "Installation failed: $_"
    Write-Info "Rolling back installation..."
    if (Test-Path $InstallPath) {
        Remove-Item $InstallPath -Recurse -Force
    }
    exit 1
}