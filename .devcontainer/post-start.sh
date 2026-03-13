#!/bin/bash
# Post-start script for Simple LMS development container
# Runs every time the container starts

set -e

echo "=========================================="
echo "Simple LMS - Container Started"
echo "=========================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

# Wait for PostgreSQL to be ready
echo ""
echo "Waiting for PostgreSQL to be ready..."
max_attempts=30
attempt=0
until pg_isready -h localhost -p 5432 -U postgres > /dev/null 2>&1 || [ $attempt -eq $max_attempts ]; do
    attempt=$((attempt + 1))
    echo "Waiting for PostgreSQL... (attempt $attempt/$max_attempts)"
    sleep 1
done

if [ $attempt -eq $max_attempts ]; then
    echo "❌ PostgreSQL is not ready after $max_attempts attempts"
    exit 1
fi

print_status "PostgreSQL is ready"

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
    print_status "Virtual environment activated"
fi

# Display system information
echo ""
echo "=========================================="
echo "System Information"
echo "=========================================="
echo "Python version: $(python --version)"
echo "Node version: $(node --version)"
echo "npm version: $(npm --version)"
echo "PostgreSQL version: $(psql --version | head -n 1)"
echo "Working directory: $(pwd)"
echo ""

# Display database connection info
echo "=========================================="
echo "Database Connection"
echo "=========================================="
echo "Host: localhost"
echo "Port: 5432"
echo "Database: simple_lms"
echo "User: postgres"
echo ""

# Display helpful reminders
echo "=========================================="
echo "Quick Start Commands"
echo "=========================================="
echo ""
echo "Django Management:"
echo "  manage migrate              - Run database migrations"
echo "  manage createsuperuser      - Create admin user"
echo "  manage runserver 0.0.0.0:8000 - Start Django dev server"
echo "  manage shell                - Open Django shell"
echo "  manage test                 - Run Django tests"
echo ""
echo "Testing:"
echo "  test-backend                - Run backend tests with pytest"
echo "  test-frontend               - Run frontend tests"
echo "  pytest --cov                - Run tests with coverage"
echo ""
echo "Code Quality:"
echo "  lint-python                 - Format and lint Python code"
echo "  lint-js                     - Lint JavaScript code"
echo "  security-check              - Run security scans"
echo ""
echo "Database:"
echo "  psql -h localhost -U postgres -d simple_lms  - Connect to database"
echo ""
echo "=========================================="
echo "Ready for development! 🚀"
echo "=========================================="
echo ""
