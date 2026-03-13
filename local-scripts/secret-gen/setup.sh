#!/bin/bash
# Simple LMS Secret Generator Setup Script
# Installs dependencies and generates secrets

set -e

echo "=========================================="
echo "Simple LMS Secret Generator Setup"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip3 install -q -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Check if .env exists
PROJECT_ROOT="$(cd ../.. && pwd)"
ENV_FILE="${PROJECT_ROOT}/.env"

if [ -f "$ENV_FILE" ]; then
    echo -e "${YELLOW}⚠ .env file already exists${NC}"
    echo ""
    read -p "Do you want to regenerate secrets? (y/N): " -n 1 -r
    echo ""
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Regenerating secrets..."
        python3 generate_secrets.py --force
    else
        echo "Generating only missing secrets..."
        python3 generate_secrets.py
    fi
else
    echo "Creating .env file from .env.example..."
    if [ -f "${PROJECT_ROOT}/.env.example" ]; then
        cp "${PROJECT_ROOT}/.env.example" "$ENV_FILE"
        echo -e "${GREEN}✓ .env file created${NC}"
    else
        echo -e "${RED}❌ .env.example not found${NC}"
        exit 1
    fi
    echo ""
    
    echo "Generating secrets..."
    python3 generate_secrets.py
fi

echo ""
echo "Validating secrets..."
python3 validate_secrets.py

echo ""
echo -e "${GREEN}✓ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Review your .env file: ${ENV_FILE}"
echo "  2. Start development: docker-compose up"
echo ""
