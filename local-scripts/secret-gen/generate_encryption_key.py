#!/usr/bin/env python3
"""
Generate Encryption Key
Generates a secure Fernet encryption key for field-level encryption
and writes it directly to .env file without exposing it to console.

Note: Fernet keys are base64-encoded (not purely alphanumeric).

Usage:
    python3 generate_encryption_key.py [--force]

Options:
    --force    Overwrite existing key in .env file
"""

import sys
import argparse
from pathlib import Path
from typing import Dict
from cryptography.fernet import Fernet


def generate_encryption_key() -> str:
    """
    Generate a Fernet encryption key.
    
    Returns:
        A base64-encoded 32-byte key for Fernet encryption
    """
    return Fernet.generate_key().decode()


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
        description='Generate Fernet encryption key and write to .env file'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing key'
    )
    
    args = parser.parse_args()
    
    try:
        # Determine project root (3 levels up from this script)
        script_dir = Path(__file__).resolve().parent
        project_root = script_dir.parent.parent
        env_path = project_root / '.env'
        
        # Read existing .env
        env_vars = read_env_file(env_path)
        
        # Check if key already exists
        current_value = env_vars.get('ENCRYPTION_KEY', '')
        
        if current_value and not args.force:
            placeholders = ['generate-a-secure-key', 'generate-a-32-byte-key', 'your-encryption-key']
            is_placeholder = any(p in current_value.lower() for p in placeholders)
            
            if not is_placeholder:
                print("✓ ENCRYPTION_KEY already set (use --force to regenerate)")
                sys.exit(0)
        
        # Generate new key
        new_key = generate_encryption_key()
        env_vars['ENCRYPTION_KEY'] = new_key
        
        # Write to .env
        write_env_file(env_path, env_vars)
        
        print(f"✓ ENCRYPTION_KEY generated and written to {env_path}")
        print("  Format: Fernet (base64-encoded 32-byte key)")
        print("  Key value NOT displayed for security")
        
        sys.exit(0)
        
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
