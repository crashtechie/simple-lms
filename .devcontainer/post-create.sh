#!/bin/bash
# Post-create script for Simple LMS development container
# Runs once after the container is created

set -e

echo "=========================================="
echo "Simple LMS - Post-Create Setup"
echo "=========================================="

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    echo -e "${GREEN}✓${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Create directory structure if it doesn't exist
echo ""
echo "Creating directory structure..."
mkdir -p application/backend
mkdir -p application/frontend
mkdir -p application/database
mkdir -p application/backend/tests
mkdir -p application/frontend/tests
mkdir -p application/database/tests
mkdir -p docs/design
mkdir -p docs/governance
mkdir -p docs/planning
mkdir -p docs/wiki
mkdir -p .kiro/specs
mkdir -p .kiro/steering
print_status "Directory structure created"

# Create Python virtual environment
echo ""
echo "Setting up Python virtual environment..."
if [ ! -d ".venv" ]; then
    python -m venv .venv
    print_status "Virtual environment created"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip setuptools wheel
print_status "pip upgraded"

# Install Python dependencies if requirements.txt exists
echo ""
if [ -f "requirements.txt" ]; then
    echo "Installing Python dependencies from requirements.txt..."
    pip install -r requirements.txt
    print_status "Python dependencies installed"
elif [ -f "application/backend/requirements.txt" ]; then
    echo "Installing Python dependencies from application/backend/requirements.txt..."
    pip install -r application/backend/requirements.txt
    print_status "Python dependencies installed"
else
    print_warning "No requirements.txt found - skipping Python dependency installation"
    echo "You can create requirements.txt later and run: pip install -r requirements.txt"
fi

# Install development dependencies
echo ""
echo "Installing Python development tools..."
pip install --no-cache-dir \
    black \
    isort \
    flake8 \
    pylint \
    mypy \
    pytest \
    pytest-django \
    pytest-cov \
    bandit \
    safety \
    django-debug-toolbar \
    django-extensions \
    ipython
print_status "Python development tools installed"

# Install Node dependencies if package.json exists
echo ""
if [ -f "application/frontend/package.json" ]; then
    echo "Installing Node.js dependencies..."
    cd application/frontend
    npm install
    cd ../..
    print_status "Node.js dependencies installed"
else
    print_warning "No package.json found in application/frontend - skipping Node dependency installation"
fi

# Set up git hooks directory
echo ""
echo "Setting up git hooks..."
mkdir -p .git/hooks
print_status "Git hooks directory created"

# Create pre-commit hook for code quality
cat > .git/hooks/pre-commit << 'EOF'
#!/bin/bash
# Pre-commit hook for Simple LMS

echo "Running pre-commit checks..."

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Run Black formatter check
echo "Checking Python formatting with Black..."
black --check application/backend/ 2>/dev/null || {
    echo "❌ Black formatting check failed. Run: black application/backend/"
    exit 1
}

# Run isort check
echo "Checking import sorting with isort..."
isort --check-only application/backend/ 2>/dev/null || {
    echo "❌ isort check failed. Run: isort application/backend/"
    exit 1
}

# Run flake8
echo "Running flake8 linter..."
flake8 application/backend/ 2>/dev/null || {
    echo "❌ flake8 check failed. Fix linting errors."
    exit 1
}

echo "✓ All pre-commit checks passed!"
EOF

chmod +x .git/hooks/pre-commit
print_status "Pre-commit hook created"

# Create .env.example if it doesn't exist
echo ""
if [ ! -f ".env.example" ]; then
    echo "Creating .env.example..."
    cat > .env.example << 'EOF'
# Simple LMS Environment Variables
# Copy this file to .env and update with your values

# Django
DJANGO_SECRET_KEY=your-secret-key-here-change-in-production
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DJANGO_SETTINGS_MODULE=config.settings.development

# Database
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/simple_lms
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=simple_lms
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# Security
ENCRYPTION_KEY=generate-a-secure-key-here
JWT_SECRET_KEY=generate-a-secure-jwt-secret-key

# Node
NODE_ENV=development

# Development
DEVELOPMENT=True
EOF
    print_status ".env.example created"
else
    print_warning ".env.example already exists"
fi

# Check if .env file exists
echo ""
if [ ! -f ".env" ]; then
    print_warning ".env file not found"
    echo ""
    echo "Creating .env from .env.example..."
    cp .env.example .env
    print_status ".env file created"
    echo ""
    echo "⚠️  IMPORTANT: Generate secure secrets for your .env file"
    echo ""
    echo "Run the secret generator:"
    echo "  python local-scripts/secret-gen/generate_secrets.py"
    echo ""
    echo "Or use the quick setup:"
    echo "  cd local-scripts/secret-gen && ./setup.sh"
    echo ""
else
    print_status ".env file exists"
    
    # Check if secrets are still placeholders
    if grep -q "your-secret-key-here\|generate-a-secure-key\|generate-a-secure-jwt" .env 2>/dev/null; then
        echo ""
        print_warning "Your .env file contains placeholder secrets"
        echo ""
        echo "Generate secure secrets:"
        echo "  python local-scripts/secret-gen/generate_secrets.py"
        echo ""
    fi
fi

# Create .editorconfig if it doesn't exist
echo ""
if [ ! -f ".editorconfig" ]; then
    echo "Creating .editorconfig..."
    cat > .editorconfig << 'EOF'
# EditorConfig for Simple LMS
# https://editorconfig.org

root = true

[*]
charset = utf-8
end_of_line = lf
insert_final_newline = true
trim_trailing_whitespace = true

[*.{py,pyi}]
indent_style = space
indent_size = 4
max_line_length = 120

[*.{js,jsx,ts,tsx,json,yml,yaml}]
indent_style = space
indent_size = 2

[*.md]
trim_trailing_whitespace = false
max_line_length = off

[Makefile]
indent_style = tab
EOF
    print_status ".editorconfig created"
else
    print_warning ".editorconfig already exists"
fi

# Display helpful information
echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Useful commands:"
echo "  manage          - Shortcut for Django manage.py"
echo "  test-backend    - Run backend tests"
echo "  test-frontend   - Run frontend tests"
echo "  lint-python     - Run Python linters"
echo "  lint-js         - Run JavaScript linters"
echo "  security-check  - Run security checks"
echo ""
echo "Next steps:"
echo "  1. Copy .env.example to .env and update values"
echo "  2. Run database migrations: manage migrate"
echo "  3. Create superuser: manage createsuperuser"
echo "  4. Start development: docker-compose up"
echo ""
echo "Documentation:"
echo "  - Project plan: docs/planning/project_plan/"
echo "  - Recommended tools: docs/planning/project_plan/recommended-tools.md"
echo "  - Workflow: docs/planning/project_plan/workflow.md"
echo ""
echo "=========================================="
