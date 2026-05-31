#!/bin/bash

# ============================================================================
# AI Jail Agent v2.0 - Setup Script
# Prepares the environment for running the autonomous development agent
# ============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'  # No Color

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}AI Jail Agent v2.0 - Setup${NC}"
echo -e "${BLUE}================================${NC}\n"

# ============================================================================
# Check prerequisites
# ============================================================================
echo -e "${YELLOW}[1/5] Checking prerequisites...${NC}"

# Check Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}✗ Docker is not installed${NC}"
    echo "Please install Docker from: https://docs.docker.com/get-docker/"
    exit 1
fi
echo -e "${GREEN}✓ Docker is installed${NC}"

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}✗ Docker Compose is not installed${NC}"
    echo "Please install Docker Compose from: https://docs.docker.com/compose/install/"
    exit 1
fi
echo -e "${GREEN}✓ Docker Compose is installed${NC}"

# ============================================================================
# Create necessary directories
# ============================================================================
echo -e "\n${YELLOW}[2/5] Creating necessary directories...${NC}"

mkdir -p logs
mkdir -p reports
mkdir -p app-data
mkdir -p app-output

echo -e "${GREEN}✓ Directories created${NC}"

# ============================================================================
# Create initial PROJECT_REFERENCE.md if not exists
# ============================================================================
echo -e "\n${YELLOW}[3/5] Checking PROJECT_REFERENCE.md...${NC}"

if [ ! -f "PROJECT_REFERENCE.md" ]; then
    echo -e "${YELLOW}Creating default PROJECT_REFERENCE.md...${NC}"
    cat > PROJECT_REFERENCE.md << 'EOF'
# Project Reference - AI Jail Agent

## Objective
Define the main goal of your project here.

## Requirements
- List specific requirements
- Include acceptance criteria
- Define success metrics

## Implementation Details
- Describe the architecture
- Specify technology stack
- Document constraints

## Testing Strategy
Follow TDD (Test-Driven Development):
1. Write failing test first
2. Implement minimal code to pass
3. Refactor and optimize

## Notes
- Any additional notes
- Links to resources
- Contact information
EOF
    echo -e "${GREEN}✓ PROJECT_REFERENCE.md created${NC}"
else
    echo -e "${GREEN}✓ PROJECT_REFERENCE.md already exists${NC}"
fi

# ============================================================================
# Build Docker image
# ============================================================================
echo -e "\n${YELLOW}[4/5] Building Docker image...${NC}"
docker-compose build --no-cache agent

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Docker image built successfully${NC}"
else
    echo -e "${RED}✗ Failed to build Docker image${NC}"
    exit 1
fi

# ============================================================================
# Pull Ollama models (if Ollama is available)
# ============================================================================
echo -e "\n${YELLOW}[5/5] Checking Ollama setup...${NC}"

if command -v ollama &> /dev/null; then
    echo -e "${YELLOW}Ollama is installed on host. Pulling deepseek-coder model...${NC}"
    ollama pull deepseek-coder:1.3b &
    
    OLLAMA_PID=$!
    if wait $OLLAMA_PID 2>/dev/null; then
        echo -e "${GREEN}✓ Ollama model downloaded${NC}"
    else
        echo -e "${YELLOW}⚠ Ollama model download in progress (may take time)${NC}"
    fi
else
    echo -e "${YELLOW}⚠ Ollama not found on host. Will use Ollama container.${NC}"
    echo -e "${YELLOW}   This will download the model on first run.${NC}"
fi

# ============================================================================
# Summary
# ============================================================================
echo -e "\n${GREEN}================================${NC}"
echo -e "${GREEN}Setup completed successfully!${NC}"
echo -e "${GREEN}================================${NC}\n"

echo -e "Next steps:"
echo -e "1. Edit ${BLUE}PROJECT_REFERENCE.md${NC} with your project requirements"
echo -e "2. Run ${BLUE}./run.sh${NC} to start the agent"
echo -e "3. Monitor progress at ${BLUE}http://localhost:8000${NC}"
echo -e "\nFor more information, see ${BLUE}README.md${NC}"
