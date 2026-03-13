#!/usr/bin/env python3
"""
Simple LMS Secret Generator
Generates secure secrets for .env file without exposing them to console.

Usage:
    python generate_secrets.py [--force]

Options:
    --force    Overwrite existing secrets in .env file
"""

import os
import sys
import secrets
import argparse
from pathlib import Path
from typing import Dict, Optional
from cryptography.fernet import Fernet


class SecretGenerator:
    """Generate and manage secrets for Simple LMS."""
    
    def __init__(self, env_path: Optional[Path] = None, force: bool = False):
        """
        Initialize the secret generator.
        
        Args:
            env_path: Path to .env file (defaults to project root)
            force: Whether to overwrite existing secrets
        """
        self.force = force
        
        # Determine project root (3 levels up from this script)
        script_dir = Path(__file__).resolve().parent
        self.project_root = script_dir.parent.parent
        
        # Set .env path
        if env_path:
            self.env_path = Path(env_path)
        else:
            self.env_path = self.project_root / '.env'
        
        # .env.example path for reference
        self.env_example_path = self.project_root / '.env.example'
        
        # Track what was generated
        self.generated_secrets: Dict[str, str] = {}
        self.skipped_secrets: list = []
        self.updated_secrets: list = []
    
    def generate_django_secret_key(self) -> str:
        """
        Generate a Django secret key.
        
        Returns:
            A secure random string suitable for Django SECRET_KEY
        """
        # Django secret key: 64 characters, alphanumeric only (no special chars)
        chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        return ''.join(secrets.choice(chars) for _ in range(64))
    
    def generate_encryption_key(self) -> str:
        """
        Generate a Fernet encryption key.
        
        Returns:
            A base64-encoded 32-byte key for Fernet encryption
        """
        return Fernet.generate_key().decode()
    
    def generate_jwt_secret_key(self) -> str:
        """
        Generate a JWT secret key.
        
        Returns:
            A secure random string for JWT signing
        """
        # JWT secret: 64 characters, alphanumeric only
        chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        return ''.join(secrets.choice(chars) for _ in range(64))
    
    def generate_database_password(self) -> str:
        """
        Generate a secure database password.
        
        Returns:
            A secure random password for database
        """
        # Database password: 32 characters, alphanumeric only
        chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        return ''.join(secrets.choice(chars) for _ in range(32))
    
    def read_env_file(self) -> Dict[str, str]:
        """
        Read existing .env file.
        
        Returns:
            Dictionary of environment variables
        """
        env_vars = {}
        
        if not self.env_path.exists():
            return env_vars
        
        with open(self.env_path, 'r') as f:
            for line in f:
                line = line.strip()
                
                # Skip comments and empty lines
                if not line or line.startswith('#'):
                    continue
                
                # Parse key=value
                if '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
        
        return env_vars
    
    def write_env_file(self, env_vars: Dict[str, str]) -> None:
        """
        Write environment variables to .env file.
        
        Args:
            env_vars: Dictionary of environment variables
        """
        # Read the original file to preserve comments and structure
        lines = []
        
        if self.env_path.exists():
            with open(self.env_path, 'r') as f:
                lines = f.readlines()
        elif self.env_example_path.exists():
            # If .env doesn't exist, use .env.example as template
            with open(self.env_example_path, 'r') as f:
                lines = f.readlines()
        
        # Update lines with new values
        updated_lines = []
        updated_keys = set()
        
        for line in lines:
            stripped = line.strip()
            
            # Preserve comments and empty lines
            if not stripped or stripped.startswith('#'):
                updated_lines.append(line)
                continue
            
            # Update existing key=value pairs
            if '=' in stripped:
                key = stripped.split('=', 1)[0].strip()
                
                if key in env_vars:
                    updated_lines.append(f"{key}={env_vars[key]}\n")
                    updated_keys.add(key)
                else:
                    updated_lines.append(line)
            else:
                updated_lines.append(line)
        
        # Add any new keys that weren't in the original file
        for key, value in env_vars.items():
            if key not in updated_keys:
                updated_lines.append(f"{key}={value}\n")
        
        # Write to file
        with open(self.env_path, 'w') as f:
            f.writelines(updated_lines)
    
    def should_generate_secret(self, key: str, current_value: str) -> bool:
        """
        Determine if a secret should be generated.
        
        Args:
            key: Environment variable key
            current_value: Current value in .env
        
        Returns:
            True if secret should be generated
        """
        # Always generate if force flag is set
        if self.force:
            return True
        
        # Generate if value is empty
        if not current_value:
            return True
        
        # Generate if value is a placeholder
        placeholders = [
            'your-secret-key-here',
            'your-unique-secret-key',
            'change-this',
            'change-in-production',
            'generate-a-secure-key',
            'generate-a-32-byte-key',
            'your-generated-secret-key',
        ]
        
        for placeholder in placeholders:
            if placeholder in current_value.lower():
                return True
        
        return False
    
    def generate_all_secrets(self) -> None:
        """Generate all required secrets and update .env file."""
        
        # Read existing .env file
        env_vars = self.read_env_file()
        
        # Define secrets to generate
        secrets_config = {
            'DJANGO_SECRET_KEY': {
                'generator': self.generate_django_secret_key,
                'description': 'Django secret key'
            },
            'ENCRYPTION_KEY': {
                'generator': self.generate_encryption_key,
                'description': 'Field-level encryption key'
            },
            'JWT_SECRET_KEY': {
                'generator': self.generate_jwt_secret_key,
                'description': 'JWT signing key'
            },
            'POSTGRES_PASSWORD': {
                'generator': self.generate_database_password,
                'description': 'PostgreSQL database password'
            },
        }
        
        # Generate secrets
        for key, config in secrets_config.items():
            current_value = env_vars.get(key, '')
            
            if self.should_generate_secret(key, current_value):
                # Generate new secret
                new_secret = config['generator']()
                env_vars[key] = new_secret
                self.generated_secrets[key] = config['description']
                
                if current_value:
                    self.updated_secrets.append(key)
            else:
                self.skipped_secrets.append(key)
        
        # Write updated .env file
        self.write_env_file(env_vars)
    
    def print_summary(self) -> None:
        """Print summary of operations (without exposing secrets)."""
        
        print("\n" + "="*60)
        print("Simple LMS Secret Generator - Summary")
        print("="*60)
        
        if self.generated_secrets:
            print(f"\n✓ Generated {len(self.generated_secrets)} secret(s):")
            for key, description in self.generated_secrets.items():
                status = "updated" if key in self.updated_secrets else "created"
                print(f"  • {key} ({description}) - {status}")
        
        if self.skipped_secrets:
            print(f"\n⊘ Skipped {len(self.skipped_secrets)} existing secret(s):")
            for key in self.skipped_secrets:
                print(f"  • {key} (already set)")
        
        print(f"\n✓ Secrets written to: {self.env_path}")
        
        if self.skipped_secrets and not self.force:
            print("\nℹ Use --force to regenerate existing secrets")
        
        print("\n" + "="*60)
        print("SECURITY NOTICE:")
        print("• Keep your .env file secure and never commit it to git")
        print("• Backup your .env file in a secure location")
        print("• Rotate secrets regularly in production")
        print("="*60 + "\n")


def main():
    """Main entry point."""
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Generate secure secrets for Simple LMS .env file'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing secrets'
    )
    parser.add_argument(
        '--env-path',
        type=str,
        help='Path to .env file (default: project root)'
    )
    
    args = parser.parse_args()
    
    try:
        # Create generator
        generator = SecretGenerator(
            env_path=Path(args.env_path) if args.env_path else None,
            force=args.force
        )
        
        # Generate secrets
        generator.generate_all_secrets()
        
        # Print summary
        generator.print_summary()
        
        sys.exit(0)
        
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
