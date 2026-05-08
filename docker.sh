#!/usr/bin/env bash
# Connect Agent - Docker Compose Shortcuts
# Requires docker-compose.yml in project root

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

print_header() {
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

# Check if docker-compose exists
check_docker_compose() {
    if ! command -v docker-compose &> /dev/null; then
        print_error "docker-compose not found. Please install Docker Compose."
        exit 1
    fi
}

# Check if docker-compose.yml exists
check_compose_file() {
    if [ ! -f "docker-compose.yml" ]; then
        print_error "docker-compose.yml not found in current directory."
        exit 1
    fi
}

# Start all services
cmd_up() {
    print_header "Starting Connect Agent Services"
    check_docker_compose
    check_compose_file
    
    print_info "Starting API and UI services..."
    docker-compose up --build
}

# Start services in background
cmd_up_detached() {
    print_header "Starting Connect Agent Services (Background)"
    check_docker_compose
    check_compose_file
    
    print_info "Starting API and UI services in background..."
    docker-compose up --build -d
    print_success "Services started!"
    print_info "API: http://localhost:8000"
    print_info "UI: http://localhost:3000"
    print_info "Stop with: docker-compose down"
}

# Stop services
cmd_down() {
    print_header "Stopping Connect Agent Services"
    check_docker_compose
    check_compose_file
    
    print_info "Stopping all services..."
    docker-compose down
    print_success "Services stopped"
}

# View logs
cmd_logs() {
    print_header "Connect Agent Service Logs"
    check_docker_compose
    check_compose_file
    
    if [ -n "$2" ]; then
        print_info "Showing logs for service: $2"
        docker-compose logs -f "$2"
    else
        print_info "Showing all service logs (Ctrl+C to stop)"
        docker-compose logs -f
    fi
}

# Restart services
cmd_restart() {
    print_header "Restarting Connect Agent Services"
    check_docker_compose
    check_compose_file
    
    print_info "Restarting all services..."
    docker-compose restart
    print_success "Services restarted"
}

# Build images
cmd_build() {
    print_header "Building Connect Agent Images"
    check_docker_compose
    check_compose_file
    
    print_info "Building Docker images..."
    docker-compose build
    print_success "Images built"
}

# Run tests in container
cmd_test() {
    print_header "Running Tests in Container"
    check_docker_compose
    check_compose_file
    
    print_info "Running test suite..."
    docker-compose run --rm api pytest tests/ -v --tb=short
}

# Test Word export in container
cmd_word() {
    print_header "Testing Word Export in Container"
    check_docker_compose
    check_compose_file
    
    print_info "Testing Word export functionality..."
    docker-compose run --rm api python -c "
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

# Test notification functionality in container
cmd_notify() {
    print_header "Testing Notifications in Container"
    check_docker_compose
    check_compose_file
    
    print_info "Testing notification functionality..."
    docker-compose run --rm api python -c "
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

# Shell access
cmd_shell() {
    print_header "Connect Agent Shell Access"
    check_docker_compose
    check_compose_file
    
    service=${2:-api}
    print_info "Opening shell in $service container..."
    docker-compose exec "$service" /bin/bash
}

# Clean up
cmd_clean() {
    print_header "Cleaning Up Docker Resources"
    check_docker_compose
    check_compose_file
    
    print_info "Removing containers, networks, and volumes..."
    docker-compose down -v --remove-orphans
    print_success "Cleanup complete"
}

# Status
cmd_status() {
    print_header "Connect Agent Service Status"
    check_docker_compose
    check_compose_file
    
    print_info "Service status:"
    docker-compose ps
}

# Help
cmd_help() {
    echo -e "${CYAN}
Connect Agent - Docker Compose Commands
${NC}

${CYAN}Usage:${NC}
  ./docker.sh <command> [options]

${GREEN}Services:${NC}
  up               Start all services (foreground)
  up-d             Start all services (background)
  down             Stop all services
  restart          Restart all services
  status           Show service status

${GREEN}Development:${NC}
  build            Build Docker images
  test             Run tests in container
  word             Test Word export in container
  notify           Test notifications in container
  logs [service]   View logs (all or specific service)
  shell [service]  Open shell in container (default: api)

${GREEN}Maintenance:${NC}
  clean            Remove containers, networks, volumes
  help             Show this message

${CYAN}Examples:${NC}
  ./docker.sh up-d          # Start services in background
  ./docker.sh logs api      # View API logs
  ./docker.sh shell ui      # Open shell in UI container
  ./docker.sh test          # Run tests
  ./docker.sh down          # Stop everything

${CYAN}Services:${NC}
  • api - FastAPI service (port 8000)
  • ui  - React web UI (port 3000)

${CYAN}Tips:${NC}
  • Use 'up-d' for background services
  • Check http://localhost:8000 and :3000
  • Use 'logs' to debug issues
  • Use 'shell' for debugging containers
"
}

# Main entry point
case "${1:-help}" in
    up)         cmd_up ;;
    up-d)       cmd_up_detached ;;
    down)       cmd_down ;;
    restart)    cmd_restart ;;
    build)      cmd_build ;;
    test)       cmd_test ;;
    word)       cmd_word ;;
    notify)     cmd_notify ;;
    logs)       cmd_logs "$@" ;;
    shell)      cmd_shell "$@" ;;
    clean)      cmd_clean ;;
    status)     cmd_status ;;
    help)       cmd_help ;;
    -h)         cmd_help ;;
    --help)     cmd_help ;;
    *)
        print_error "Unknown command: $1"
        cmd_help
        exit 1
        ;;
esac