#!/bin/bash
# =============================================================================
# Environment Variable Validation Script
# =============================================================================
# This script validates that all required environment variables are set
# before starting the application. It ensures fail-fast behavior.
# =============================================================================

set -e

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Track validation status
VALIDATION_FAILED=0

echo "=========================================="
echo "Environment Variable Validation"
echo "=========================================="
echo ""

# Function to check if a variable is set and not empty
check_var() {
    local var_name=$1
    local var_value="${!var_name}"
    local is_secret=$2
    
    if [ -z "$var_value" ]; then
        echo -e "${RED}✗ MISSING${NC}: $var_name"
        VALIDATION_FAILED=1
    elif [ "$var_value" = "your-unique-secret-key-here-change-this" ] || \
         [ "$var_value" = "generate-a-32-byte-fernet-key-here" ] || \
         [ "$var_value" = "generate-a-secure-jwt-secret-key-here" ]; then
        echo -e "${YELLOW}⚠ DEFAULT${NC}: $var_name (using placeholder value)"
        VALIDATION_FAILED=1
    else
        if [ "$is_secret" = "true" ]; then
            echo -e "${GREEN}✓ SET${NC}: $var_name (value hidden)"
        else
            echo -e "${GREEN}✓ SET${NC}: $var_name = $var_value"
        fi
    fi
}

echo "Django Configuration:"
echo "--------------------"
check_var "DJANGO_SECRET_KEY" "true"
check_var "DJANGO_DEBUG" "false"
check_var "DJANGO_ALLOWED_HOSTS" "false"
echo ""

echo "Database Configuration:"
echo "----------------------"
check_var "DATABASE_URL" "true"
check_var "POSTGRES_HOST" "false"
check_var "POSTGRES_PORT" "false"
check_var "POSTGRES_DB" "false"
check_var "POSTGRES_USER" "false"
check_var "POSTGRES_PASSWORD" "true"
echo ""

echo "Security Keys:"
echo "-------------"
check_var "ENCRYPTION_KEY" "true"
check_var "JWT_SECRET_KEY" "true"
echo ""

echo "Frontend Configuration:"
echo "----------------------"
check_var "NODE_ENV" "false"
check_var "REACT_APP_API_URL" "false"
check_var "REACT_APP_ENV" "false"
echo ""

echo "=========================================="
if [ $VALIDATION_FAILED -eq 1 ]; then
    echo -e "${RED}VALIDATION FAILED${NC}"
    echo ""
    echo "Please ensure all required environment variables are set in .env file."
    echo "Run: python local-scripts/secret-gen/generate_secrets.py"
    echo "to generate secure keys automatically."
    echo "=========================================="
    exit 1
else
    echo -e "${GREEN}VALIDATION PASSED${NC}"
    echo "All required environment variables are set."
    echo "=========================================="
    exit 0
fi
