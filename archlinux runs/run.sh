#!/bin/bash

# ============================================================================
# AI Jail Agent v2.0 - Run Script
# Starts the autonomous development agent with Docker Compose
# ============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'  # No Color

# Default values
COMMAND="${1:-up}"  # up, down, logs, shell, rebuild
MAX_ITERATIONS="${2:-100}"
DEBUG="${DEBUG:-false}"

# ============================================================================
# Help function
# ============================================================================
show_help() {
    cat << EOF
${BLUE}AI Jail Agent v2.0 - Docker Compose Runner${NC}

Usage: $0 [COMMAND] [OPTIONS]

Commands:
    ${GREEN}up${NC}          Start the agent (default)
    ${GREEN}down${NC}        Stop the agent
    ${GREEN}restart${NC}     Restart the agent
    ${GREEN}logs${NC}        Show logs from agent
    ${GREEN}logs-web${NC}    Show logs from web interface
    ${GREEN}logs-ollama${NC} Show logs from Ollama
    ${GREEN}shell${NC}       Open shell in agent container
    ${GREEN}rebuild${NC}     Rebuild Docker image
    ${GREEN}test${NC}        Run tests
    ${GREEN}clean${NC}       Clean up containers and volumes
    ${GREEN}status${NC}      Show status of services
    ${GREEN}help${NC}        Show this help message

Environment Variables:
    ${CYAN}DEBUG${NC}         Enable debug mode (true/false, default: false)
    ${CYAN}MAX_ITERATIONS${NC} Maximum iterations for agent (default: 100)

Examples:
    $0 up                    # Start agent with default settings
    $0 logs                  # Show agent logs
    $0 down                  # Stop all services
    DEBUG=true $0 up         # Start with debug enabled
    $0 rebuild               # Rebuild Docker images

${BLUE}Monitor Progress:${NC}
    - Web UI:      http://localhost:8000
    - Logs:        ./logs/
    - Reports:     ./reports/
    - Progress:    PROGRESS.md

EOF
}

# ============================================================================
# Check prerequisites
# ============================================================================
check_prerequisites() {
    if ! command -v docker-compose &> /dev/null; then
        echo -e "${RED}✗ docker-compose is not installed${NC}"
        exit 1
    fi
    
    if [ ! -f "PROJECT_REFERENCE.md" ]; then
        echo -e "${RED}✗ PROJECT_REFERENCE.md not found${NC}"
        echo "  Run './setup.sh' first to create it"
        exit 1
    fi
}

# ============================================================================
# Command implementations
# ============================================================================

cmd_up() {
    echo -e "${BLUE}Starting AI Jail Agent...${NC}\n"
    
    # Check if reference is empty
    if [ ! -s "PROJECT_REFERENCE.md" ]; then
        echo -e "${RED}✗ PROJECT_REFERENCE.md is empty${NC}"
        echo "  Please define your project requirements in PROJECT_REFERENCE.md"
        exit 1
    fi
    
    export MAX_ITERATIONS
    export DEBUG
    
    docker-compose up -d
    
    if [ $? -eq 0 ]; then
        echo -e "\n${GREEN}✓ Services started${NC}"
        echo -e "\nAccess points:"
        echo -e "  ${CYAN}Web UI:${NC}    http://localhost:8000"
        echo -e "  ${CYAN}API:${NC}       http://localhost:8000/docs"
        echo -e "  ${CYAN}Health:${NC}    http://localhost:8000/health"
        echo ""
        echo -e "Monitor the agent with:"
        echo -e "  ${CYAN}$0 logs${NC}        - Show agent logs"
        echo -e "  ${CYAN}$0 logs-web${NC}    - Show web interface logs"
        echo -e "  ${CYAN}tail -f logs/*.log${NC} - Monitor all logs"
        echo ""
    else
        echo -e "${RED}✗ Failed to start services${NC}"
        exit 1
    fi
}

cmd_down() {
    echo -e "${BLUE}Stopping AI Jail Agent...${NC}"
    docker-compose down
    echo -e "${GREEN}✓ Services stopped${NC}"
}

cmd_restart() {
    echo -e "${BLUE}Restarting AI Jail Agent...${NC}"
    docker-compose restart
    echo -e "${GREEN}✓ Services restarted${NC}"
}

cmd_logs() {
    docker-compose logs -f agent
}

cmd_logs_web() {
    docker-compose logs -f web
}

cmd_logs_ollama() {
    docker-compose logs -f ollama
}

cmd_shell() {
    echo -e "${BLUE}Opening shell in agent container...${NC}"
    docker-compose exec agent /bin/bash
}

cmd_rebuild() {
    echo -e "${BLUE}Rebuilding Docker images...${NC}"
    docker-compose build --no-cache
    echo -e "${GREEN}✓ Rebuild completed${NC}"
}

cmd_test() {
    echo -e "${BLUE}Running tests...${NC}"
    docker-compose run --rm agent pytest tests/ -v
}

cmd_clean() {
    echo -e "${YELLOW}Warning: This will remove all containers and volumes${NC}"
    read -p "Continue? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${BLUE}Cleaning up...${NC}"
        docker-compose down -v
        echo -e "${GREEN}✓ Cleanup completed${NC}"
    else
        echo "Cancelled"
    fi
}

cmd_status() {
    echo -e "${BLUE}Service Status:${NC}\n"
    docker-compose ps
    
    echo ""
    echo -e "${BLUE}Checking connectivity:${NC}"
    
    # Check health endpoints
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Web interface is responding${NC}"
    else
        echo -e "${RED}✗ Web interface is not responding${NC}"
    fi
    
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Ollama is responding${NC}"
    else
        echo -e "${YELLOW}⚠ Ollama is not responding (may be loading)${NC}"
    fi
}

# ============================================================================
# Main
# ============================================================================
main() {
    check_prerequisites
    
    case "$COMMAND" in
        up)
            cmd_up
            ;;
        down)
            cmd_down
            ;;
        restart)
            cmd_restart
            ;;
        logs)
            cmd_logs
            ;;
        logs-web)
            cmd_logs_web
            ;;
        logs-ollama)
            cmd_logs_ollama
            ;;
        shell)
            cmd_shell
            ;;
        rebuild)
            cmd_rebuild
            ;;
        test)
            cmd_test
            ;;
        clean)
            cmd_clean
            ;;
        status)
            cmd_status
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            echo -e "${RED}Unknown command: $COMMAND${NC}"
            echo "Run '$0 help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
