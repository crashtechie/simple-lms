#!/usr/bin/env python3
"""
Generate Django Secret Key
Generates a secure 64-character alphanumeric secret key for Django
and writes it directly to .env file without exposing it to console.

Usage:
    python3 generate_django_secret.py [--force]

Options:
    --force    Overwrite existing secret in .env file
"""

import secrets
import sys
import argparse
from pathlib import Path
from typing import Dict


def generate_django_secret_key(length: int = 64) -> str:
    """
    Generate a secure Django secret key.
    
    Args:
        length: Length of the secret key (default: 64)
    
    Returns:
        A secure random alphanumeric string
    """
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
        description='Generate Django secret key and write to .env file'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing secret'
    )
    
    args = parser.parse_args()
    
    try:
        # Determine project root (3 levels up from this script)
        script_dir = Path(__file__).resolve().parent
        project_root = script_dir.parent.parent
        env_path = project_root / '.env'
        
        # Read existing .env
        env_vars = read_env_file(env_path)
        
        # Check if secret already exists
        current_value = env_vars.get('DJANGO_SECRET_KEY', '')
        
        if current_value and not args.force:
            placeholders = ['your-secret-key', 'change-this', 'your-unique-secret-key']
            is_placeholder = any(p in current_value.lower() for p in placeholders)
            
            if not is_placeholder:
                print("✓ DJANGO_SECRET_KEY already set (use --force to regenerate)")
                sys.exit(0)
        
        # Generate new secret
        new_secret = generate_django_secret_key()
        env_vars['DJANGO_SECRET_KEY'] = new_secret
        
        # Write to .env
        write_env_file(env_path, env_vars)
        
        print(f"✓ DJANGO_SECRET_KEY generated and written to {env_path}")
        print("  Secret value NOT displayed for security")
        
        sys.exit(0)
        
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
