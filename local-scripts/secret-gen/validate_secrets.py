#!/usr/bin/env python3
"""
Simple LMS Secret Validator
Validates secrets in .env file without exposing them.

Usage:
    python validate_secrets.py
"""

import os
import sys
import re
from pathlib import Path
from typing import Dict, List, Tuple
from cryptography.fernet import Fernet, InvalidToken


class SecretValidator:
    """Validate secrets in .env file."""
    
    def __init__(self, env_path: Path = None):
        """
        Initialize the validator.
        
        Args:
            env_path: Path to .env file (defaults to project root)
        """
        # Determine project root (3 levels up from this script)
        script_dir = Path(__file__).resolve().parent
        self.project_root = script_dir.parent.parent
        
        # Set .env path
        if env_path:
            self.env_path = Path(env_path)
        else:
            self.env_path = self.project_root / '.env'
        
        # Validation results
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.passed: List[str] = []
    
    def read_env_file(self) -> Dict[str, str]:
        """
        Read .env file.
        
        Returns:
            Dictionary of environment variables
        """
        env_vars = {}
        
        if not self.env_path.exists():
            self.errors.append(f".env file not found at {self.env_path}")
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
    
    def validate_required_secrets(self, env_vars: Dict[str, str]) -> None:
        """
        Validate that all required secrets are present.
        
        Args:
            env_vars: Dictionary of environment variables
        """
        required_secrets = [
            'DJANGO_SECRET_KEY',
            'ENCRYPTION_KEY',
        ]
        
        for secret in required_secrets:
            if secret not in env_vars or not env_vars[secret]:
                self.errors.append(f"Required secret '{secret}' is missing or empty")
            else:
                self.passed.append(f"Required secret '{secret}' is present")
    
    def validate_django_secret_key(self, value: str) -> None:
        """
        Validate Django secret key.
        
        Args:
            value: Secret key value
        """
        # Check minimum length
        if len(value) < 50:
            self.errors.append(
                f"DJANGO_SECRET_KEY is too short ({len(value)} chars, minimum 50)"
            )
            return
        
        # Check for placeholder values
        placeholders = [
            'your-secret-key',
            'change-this',
            'change-in-production',
            'your-unique-secret-key',
        ]
        
        for placeholder in placeholders:
            if placeholder in value.lower():
                self.errors.append(
                    f"DJANGO_SECRET_KEY contains placeholder text: '{placeholder}'"
                )
                return
        
        # Check that it only contains alphanumeric characters
        if not value.isalnum():
            self.errors.append(
                "DJANGO_SECRET_KEY should only contain alphanumeric characters "
                "(lowercase, uppercase, and numbers)"
            )
            return
        
        # Check entropy (should have mix of character types)
        has_lower = any(c.islower() for c in value)
        has_upper = any(c.isupper() for c in value)
        has_digit = any(c.isdigit() for c in value)
        
        entropy_score = sum([has_lower, has_upper, has_digit])
        
        if entropy_score < 3:
            self.warnings.append(
                "DJANGO_SECRET_KEY has low entropy (should contain lowercase, "
                "uppercase, and digits)"
            )
        else:
            self.passed.append("DJANGO_SECRET_KEY has sufficient length and entropy")
    
    def validate_encryption_key(self, value: str) -> None:
        """
        Validate encryption key (Fernet).
        
        Args:
            value: Encryption key value
        """
        # Check for placeholder values
        placeholders = [
            'generate-a-secure-key',
            'generate-a-32-byte-key',
            'your-encryption-key',
        ]
        
        for placeholder in placeholders:
            if placeholder in value.lower():
                self.errors.append(
                    f"ENCRYPTION_KEY contains placeholder text: '{placeholder}'"
                )
                return
        
        # Validate Fernet key format
        try:
            # Try to create a Fernet instance
            Fernet(value.encode())
            self.passed.append("ENCRYPTION_KEY is a valid Fernet key")
        except Exception as e:
            self.errors.append(
                f"ENCRYPTION_KEY is not a valid Fernet key: {str(e)}"
            )
    
    def validate_jwt_secret_key(self, value: str) -> None:
        """
        Validate JWT secret key.
        
        Args:
            value: JWT secret key value
        """
        # Check minimum length
        if len(value) < 32:
            self.errors.append(
                f"JWT_SECRET_KEY is too short ({len(value)} chars, minimum 32)"
            )
            return
        
        # Check for placeholder values
        placeholders = [
            'your-jwt-secret',
            'generate-a-secure-jwt',
            'change-this',
        ]
        
        for placeholder in placeholders:
            if placeholder in value.lower():
                self.errors.append(
                    f"JWT_SECRET_KEY contains placeholder text: '{placeholder}'"
                )
                return
        
        # Check that it only contains alphanumeric characters
        if not value.isalnum():
            self.warnings.append(
                "JWT_SECRET_KEY contains non-alphanumeric characters "
                "(recommended: alphanumeric only)"
            )
        
        self.passed.append("JWT_SECRET_KEY has sufficient length")
    
    def validate_database_password(self, value: str) -> None:
        """
        Validate database password.
        
        Args:
            value: Database password value
        """
        # In development, 'postgres' is acceptable
        if value == 'postgres':
            self.warnings.append(
                "POSTGRES_PASSWORD is set to default 'postgres' "
                "(acceptable for development, change for production)"
            )
            return
        
        # Check minimum length for custom passwords
        if len(value) < 16:
            self.warnings.append(
                f"POSTGRES_PASSWORD is short ({len(value)} chars, "
                "recommended minimum 16 for production)"
            )
        else:
            self.passed.append("POSTGRES_PASSWORD has sufficient length")
    
    def validate_all(self) -> bool:
        """
        Run all validations.
        
        Returns:
            True if all validations passed (no errors)
        """
        # Read .env file
        env_vars = self.read_env_file()
        
        if not env_vars and self.errors:
            return False
        
        # Validate required secrets
        self.validate_required_secrets(env_vars)
        
        # Validate individual secrets
        if 'DJANGO_SECRET_KEY' in env_vars:
            self.validate_django_secret_key(env_vars['DJANGO_SECRET_KEY'])
        
        if 'ENCRYPTION_KEY' in env_vars:
            self.validate_encryption_key(env_vars['ENCRYPTION_KEY'])
        
        if 'JWT_SECRET_KEY' in env_vars:
            self.validate_jwt_secret_key(env_vars['JWT_SECRET_KEY'])
        
        if 'POSTGRES_PASSWORD' in env_vars:
            self.validate_database_password(env_vars['POSTGRES_PASSWORD'])
        
        return len(self.errors) == 0
    
    def print_results(self) -> None:
        """Print validation results."""
        
        print("\n" + "="*60)
        print("Simple LMS Secret Validator - Results")
        print("="*60)
        
        # Print errors
        if self.errors:
            print(f"\n❌ {len(self.errors)} Error(s):")
            for error in self.errors:
                print(f"  • {error}")
        
        # Print warnings
        if self.warnings:
            print(f"\n⚠ {len(self.warnings)} Warning(s):")
            for warning in self.warnings:
                print(f"  • {warning}")
        
        # Print passed checks
        if self.passed:
            print(f"\n✓ {len(self.passed)} Check(s) Passed:")
            for check in self.passed:
                print(f"  • {check}")
        
        # Overall status
        print("\n" + "="*60)
        if self.errors:
            print("❌ VALIDATION FAILED")
            print("\nAction required:")
            print("• Fix the errors listed above")
            print("• Run: python local-scripts/secret-gen/generate_secrets.py")
        elif self.warnings:
            print("⚠ VALIDATION PASSED WITH WARNINGS")
            print("\nRecommendations:")
            print("• Review warnings above")
            print("• Consider regenerating secrets for production")
        else:
            print("✓ VALIDATION PASSED")
            print("\nAll secrets are properly configured!")
        
        print("="*60 + "\n")


def main():
    """Main entry point."""
    
    try:
        # Create validator
        validator = SecretValidator()
        
        # Run validation
        success = validator.validate_all()
        
        # Print results
        validator.print_results()
        
        # Exit with appropriate code
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
