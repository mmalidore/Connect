# Connect Agent - Developer Command Reference

This document outlines all the easy-to-use commands available for running the four core operations of the Connect Activity & Feedback Intelligence Agent:

1. **API Service** - FastAPI backend
2. **Web UI** - React frontend
3. **Batch Processing** - Agent processing loop
4. **Tests** - Test suite execution

## 🎯 Quick Start Commands

### API Service
```bash
# Start API service
make api                    # Makefile
python dev.py api          # Python CLI
./dev.sh api               # Shell script
feedback-api               # PowerShell (after setup)
npm run api                # From web/ directory
```

### Web UI
```bash
# Start React development server
make ui                     # Makefile
python dev.py ui           # Python CLI
./dev.sh ui                # Shell script
feedback-ui                # PowerShell (after setup)
npm start                  # From web/ directory (existing)
```

### Batch Processing
```bash
# Run agent processing loop
make batch                  # Makefile
python dev.py batch        # Python CLI
./dev.sh batch             # Shell script
feedback-batch             # PowerShell (after setup)
npm run batch              # From web/ directory
```

### Tests
```bash
# Run test suite
make test                   # Makefile
python dev.py test         # Python CLI
./dev.sh test              # Shell script
feedback-test              # PowerShell (after setup)
npm run test-all           # From web/ directory
```

## 📋 Complete Command Matrix

| Operation | Makefile | Python CLI | Shell Script | PowerShell | npm Scripts |
|-----------|----------|------------|--------------|------------|-------------|
| **API Service** | `make api` | `python dev.py api` | `./dev.sh api` | `feedback-api` | `npm run api` |
| **Web UI** | `make ui` | `python dev.py ui` | `./dev.sh ui` | `feedback-ui` | `npm start` |
| **Batch Processing** | `make batch` | `python dev.py batch` | `./dev.sh batch` | `feedback-batch` | `npm run batch` |
| **Tests** | `make test` | `python dev.py test` | `./dev.sh test` | `feedback-test` | `npm run test-all` |
| **Install Dependencies** | `make install` | `python dev.py install` | `./dev.sh install` | `feedback-install` | `npm run install-all` |
| **Health Check** | `make health` | `python dev.py health` | `./dev.sh health` | `feedback-health` | `npm run health` |
| **Format Code** | `make format` | `python dev.py format` | `./dev.sh format` | `feedback-format` | `npm run format` |
| **Lint Code** | `make lint` | `python dev.py lint` | `./dev.sh lint` | `feedback-lint` | `npm run lint` |
| **Coverage Report** | `make coverage` | `python dev.py coverage` | `./dev.sh coverage` | `feedback-coverage` | `npm run coverage` |
| **Clean Artifacts** | `make clean` | `python dev.py clean` | `./dev.sh clean` | `feedback-clean` | `npm run clean` |
| **Development Mode** | `make dev` | `python dev.py dev` | `./dev.sh dev` | `feedback-dev` | `npm run dev` |

## 🐳 Docker Compose (Optional)

If using Docker Compose for containerized development:

```bash
# Start services in background
./docker.sh up-d

# View logs
./docker.sh logs

# Stop services
./docker.sh down

# Run tests in container
./docker.sh test

# Open shell in API container
./docker.sh shell api
```

## 🛠️ VS Code Integration

All operations are available as VS Code tasks (Ctrl+Shift+P → "Tasks: Run Task"):

- **Connect: Start API Service**
- **Connect: Start Web UI**
- **Connect: Run Batch Processing**
- **Connect: Run All Tests**
- **Connect: Install Dependencies**
- **Connect: Health Check**
- And more...

## ⚙️ Setup Instructions

### PowerShell Aliases (Windows)
1. Run the setup script: `.\scripts\Connect-ProfileSetup.ps1`
2. Restart PowerShell or reload profile
3. Use commands like `feedback-api`, `feedback-ui`, etc.

### Docker Compose (Optional)
1. Ensure `docker-compose.yml` exists in project root
2. Make `docker.sh` executable: `chmod +x docker.sh`
3. Use `./docker.sh <command>`

## 🎨 Command Philosophy

- **Short & Memorable**: All commands are 3-4 characters when possible
- **Consistent**: Same command names across all interfaces
- **Cross-Platform**: Works on Windows, macOS, Linux
- **Colored Output**: Clear success/error feedback
- **Error Handling**: Graceful failure with helpful messages
- **No Code Changes**: All interfaces work with existing agent code

## 📚 Help Commands

```bash
# Get help for any interface
make help          # Makefile help
python dev.py --help    # Python CLI help
./dev.sh help      # Shell script help
feedback-help      # PowerShell help (after setup)
./docker.sh help   # Docker help
```

## 🚀 Development Workflow

Typical development session:

```bash
# Setup
python dev.py install    # Install all dependencies

# Development
python dev.py dev        # Start API + UI concurrently
# or
make dev

# Testing
python dev.py test       # Run tests
python dev.py coverage   # Check coverage

# Cleanup
python dev.py clean      # Remove artifacts
```

All commands provide colored output and clear status messages to keep you informed of what's happening.