#!/usr/bin/env python3
"""
Generate PostgreSQL Password
Generates a secure 32-character alphanumeric password for PostgreSQL
and writes it directly to .env file without exposing it to console.

Usage:
    python3 generate_postgres_password.py [--length LENGTH] [--force]

Options:
    --length    Length of password (default: 32, min: 16, max: 128)
    --force     Overwrite existing password in .env file
"""

import secrets
import sys
import argparse
from pathlib import Path
from typing import Dict


def generate_postgres_password(length: int = 32) -> str:
    """
    Generate a secure PostgreSQL password.
    
    Args:
        length: Length of the password (default: 32)
    
    Returns:
        A secure random alphanumeric string
    """
    if length < 16:
        raise ValueError("Password length must be at least 16 characters")
    if length > 128:
        raise ValueError("Password length must not exceed 128 characters")
    
    chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
    return ''.join(secrets.choice(chars) for _ in range(length))


def read_env_file(env_path: Path) -> Dict[str, str]:
    """Read existing .env file."""
    env_vars = {}
    if not env_path.exists():
        return env_vars
    
    with open(env_path, 'r') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            if '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip()
    
    return env_vars


def write_env_file(env_path: Path, env_vars: Dict[str, str]) -> None:
    """Write environment variables to .env file."""
    lines = []
    
    if env_path.exists():
        with open(env_path, 'r') as f:
            lines = f.readlines()
    
    updated_lines = []
    updated_keys = set()
    
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            updated_lines.append(line)
            continue
        
        if '=' in stripped:
            key = stripped.split('=', 1)[0].strip()
            if key in env_vars:
                updated_lines.append(f"{key}={env_vars[key]}\n")
                updated_keys.add(key)
            else:
                updated_lines.append(line)
        else:
            updated_lines.append(line)
    
    for key, value in env_vars.items():
        if key not in updated_keys:
            updated_lines.append(f"{key}={value}\n")
    
    with open(env_path, 'w') as f:
        f.writelines(updated_lines)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Generate PostgreSQL password and write to .env file'
    )
    parser.add_argument(
        '--length',
        type=int,
        default=32,
        help='Length of password (default: 32, min: 16, max: 128)'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing password'
    )
    
    args = parser.parse_args()
    
    try:
        # Determine project root (3 levels up from this script)
        script_dir = Path(__file__).resolve().parent
        project_root = script_dir.parent.parent
        env_path = project_root / '.env'
        
        # Read existing .env
        env_vars = read_env_file(env_path)
        
        # Check if password already exists
        current_value = env_vars.get('POSTGRES_PASSWORD', '')
        
        if current_value and not args.force:
            # Allow 'postgres' for development, but warn
            if current_value == 'postgres':
                print("⚠ POSTGRES_PASSWORD is set to default 'postgres'")
                print("  (acceptable for development, use --force to change)")
                sys.exit(0)
            
            print("✓ POSTGRES_PASSWORD already set (use --force to regenerate)")
            sys.exit(0)
        
        # Generate new password
        new_password = generate_postgres_password(args.length)
        env_vars['POSTGRES_PASSWORD'] = new_password
        
        # Write to .env
        write_env_file(env_path, env_vars)
        
        print(f"✓ POSTGRES_PASSWORD generated and written to {env_path}")
        print(f"  Length: {args.length} characters (alphanumeric)")
        print("  Password value NOT displayed for security")
        
        sys.exit(0)
        
    except ValueError as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
