#!/bin/bash
# PostgreSQL initialization script for Simple LMS
# This script runs when the PostgreSQL container is first created

set -e

echo "=========================================="
echo "Initializing Simple LMS Database"
echo "=========================================="

# Create database if it doesn't exist
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Enable required extensions
    CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
    CREATE EXTENSION IF NOT EXISTS "pgcrypto";
    
    -- Create schemas for organization
    CREATE SCHEMA IF NOT EXISTS accounts;
    CREATE SCHEMA IF NOT EXISTS security;
    CREATE SCHEMA IF NOT EXISTS audit;
    
    -- Grant permissions
    GRANT ALL PRIVILEGES ON SCHEMA accounts TO $POSTGRES_USER;
    GRANT ALL PRIVILEGES ON SCHEMA security TO $POSTGRES_USER;
    GRANT ALL PRIVILEGES ON SCHEMA audit TO $POSTGRES_USER;
    
    -- Set search path
    ALTER DATABASE $POSTGRES_DB SET search_path TO public, accounts, security, audit;
    
    -- Display success message
    SELECT 'Simple LMS database initialized successfully!' AS status;
EOSQL

echo "✓ Database initialization complete"
echo "✓ Extensions enabled: uuid-ossp, pgcrypto"
echo "✓ Schemas created: accounts, security, audit"
echo "=========================================="
