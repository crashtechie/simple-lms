# Simple LMS Secret Generator

Secure Python scripts to generate cryptographic secrets for Simple LMS without exposing them to the console.

## Overview

These scripts generate secure secrets and write them directly to your `.env` file, following security best practices:

- ✅ Secrets never printed to console
- ✅ Cryptographically secure random generation
- ✅ Preserves existing .env structure and comments
- ✅ Skips already-set secrets (unless --force)
- ✅ Uses industry-standard algorithms

## Prerequisites

```bash
# Install required Python package
pip install cryptography
```

## Usage

### Generate All Secrets

```bash
# From project root
python local-scripts/secret-gen/generate_secrets.py

# Or make it executable
chmod +x local-scripts/secret-gen/generate_secrets.py
./local-scripts/secret-gen/generate_secrets.py
```

### Force Regenerate Secrets

```bash
# Regenerate all secrets, even if already set
python local-scripts/secret-gen/generate_secrets.py --force
```

### Custom .env Path

```bash
# Specify custom .env file location
python local-scripts/secret-gen/generate_secrets.py --env-path /path/to/.env
```

## Generated Secrets

The script generates the following secrets:

### DJANGO_SECRET_KEY
- **Purpose:** Django cryptographic signing
- **Algorithm:** 64 characters, alphanumeric only (a-z, A-Z, 0-9)
- **Used for:** Session signing, CSRF tokens, password reset tokens

### ENCRYPTION_KEY
- **Purpose:** Field-level encryption (AES-256)
- **Algorithm:** Fernet (base64-encoded 32-byte key)
- **Used for:** Encrypting PII in database (email addresses, etc.)
- **Note:** Fernet keys use base64 encoding (includes +, /, =)

### JWT_SECRET_KEY
- **Purpose:** JWT token signing
- **Algorithm:** 64 characters, alphanumeric only (a-z, A-Z, 0-9)
- **Used for:** Signing and verifying JWT authentication tokens

### POSTGRES_PASSWORD
- **Purpose:** PostgreSQL database authentication
- **Algorithm:** 32 characters, alphanumeric only (a-z, A-Z, 0-9)
- **Used for:** Database connection authentication
- **Note:** Alphanumeric only to avoid URL encoding issues

## How It Works

1. **Reads existing .env file** (or uses .env.example as template)
2. **Identifies secrets that need generation:**
   - Empty values
   - Placeholder values (e.g., "your-secret-key-here")
   - All values if --force flag is used
3. **Generates cryptographically secure secrets**
4. **Updates .env file** while preserving structure and comments
5. **Prints summary** (without exposing actual secret values)

## Security Features

### Secure Random Generation

```python
# Uses Python's secrets module (cryptographically secure)
import secrets

# Django secret key (alphanumeric only)
chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
secrets.choice(chars)  # Cryptographically secure choice

# JWT secret key (alphanumeric only)
secrets.choice(chars)  # Cryptographically secure choice

# Encryption key (Fernet - includes base64 chars)
Fernet.generate_key()  # Industry-standard Fernet key
```

### No Console Exposure

Secrets are never printed to stdout or stderr. Only summary information is displayed:

```
✓ Generated 3 secret(s):
  • DJANGO_SECRET_KEY (Django secret key) - created
  • ENCRYPTION_KEY (Field-level encryption key) - created
  • JWT_SECRET_KEY (JWT signing key) - created
```

### Preserves Existing Secrets

By default, the script will not overwrite existing secrets. Use `--force` to regenerate.

## Example Output

```bash
$ python local-scripts/secret-gen/generate_secrets.py

============================================================
Simple LMS Secret Generator - Summary
============================================================

✓ Generated 3 secret(s):
  • DJANGO_SECRET_KEY (Django secret key) - created
  • ENCRYPTION_KEY (Field-level encryption key) - created
  • JWT_SECRET_KEY (JWT signing key) - created

✓ Secrets written to: /path/to/simple-lms/.env

============================================================
SECURITY NOTICE:
• Keep your .env file secure and never commit it to git
• Backup your .env file in a secure location
• Rotate secrets regularly in production
============================================================
```

## File Structure

```
local-scripts/secret-gen/
├── README.md                      # This file
├── generate_secrets.py            # Main secret generator (all secrets)
├── generate_django_secret.py      # Individual: Django secret key
├── generate_jwt_secret.py         # Individual: JWT secret key
├── generate_postgres_password.py  # Individual: PostgreSQL password
├── generate_encryption_key.py     # Individual: Encryption key
├── validate_secrets.py            # Secret validation script
└── requirements.txt               # Python dependencies
```

## Individual Secret Generators

For specific use cases, you can generate individual secrets. All scripts write directly to `.env` file without exposing secrets to console.

### Django Secret Key

```bash
python3 local-scripts/secret-gen/generate_django_secret.py

# Force regenerate existing secret
python3 local-scripts/secret-gen/generate_django_secret.py --force
```

### JWT Secret Key

```bash
python3 local-scripts/secret-gen/generate_jwt_secret.py

# Force regenerate existing secret
python3 local-scripts/secret-gen/generate_jwt_secret.py --force
```

### PostgreSQL Password

```bash
# Default: 32 characters
python3 local-scripts/secret-gen/generate_postgres_password.py

# Custom length (16-128 characters)
python3 local-scripts/secret-gen/generate_postgres_password.py --length 64

# Force regenerate existing password
python3 local-scripts/secret-gen/generate_postgres_password.py --force
```

### Encryption Key

```bash
python3 local-scripts/secret-gen/generate_encryption_key.py

# Force regenerate existing key
python3 local-scripts/secret-gen/generate_encryption_key.py --force
```

**Security Note:** Individual generators write directly to `.env` file and never print secrets to console. They will skip generation if a secret already exists (use `--force` to override).

## Validation

After generating secrets, validate them:

```bash
python local-scripts/secret-gen/validate_secrets.py
```

This will check:
- All required secrets are present
- Secrets meet minimum length requirements
- Secrets are not placeholder values
- Encryption key is valid Fernet key
- Django secret key has sufficient entropy

## Best Practices

### Development

1. **Generate secrets once** when setting up development environment
2. **Don't commit .env** to version control (already in .gitignore)
3. **Share .env.example** with team (without actual secrets)
4. **Each developer generates their own secrets**

### Production

1. **Use secrets management service:**
   - AWS Secrets Manager
   - HashiCorp Vault
   - Azure Key Vault
   - Google Secret Manager

2. **Rotate secrets regularly:**
   - Database passwords: Every 90 days
   - API keys: Every 180 days
   - Encryption keys: Plan rotation strategy

3. **Backup secrets securely:**
   - Encrypted backup storage
   - Access control
   - Audit logging

4. **Never expose secrets:**
   - Don't print to logs
   - Don't send in error messages
   - Don't include in URLs
   - Don't commit to git

## Troubleshooting

### ModuleNotFoundError: No module named 'cryptography'

**Solution:**
```bash
pip install cryptography
```

### Permission denied

**Solution:**
```bash
# Make script executable
chmod +x local-scripts/secret-gen/generate_secrets.py

# Or run with python
python local-scripts/secret-gen/generate_secrets.py
```

### .env file not found

**Solution:**
```bash
# Create .env from example
cp .env.example .env

# Then run generator
python local-scripts/secret-gen/generate_secrets.py
```

### Secrets not updating

**Solution:**
```bash
# Use --force to regenerate existing secrets
python local-scripts/secret-gen/generate_secrets.py --force
```

## Security Considerations

### Why Not Use Environment Variables?

Environment variables can be:
- Exposed in process listings
- Logged by system tools
- Inherited by child processes
- Visible in error messages

The .env file approach:
- ✅ Isolated to application
- ✅ Not visible in process listings
- ✅ Can be encrypted at rest
- ✅ Easier to manage and rotate

### Why Not Use Docker Secrets?

Docker secrets are excellent for production but:
- More complex for local development
- Require Docker Swarm or Kubernetes
- Overkill for development environment

For production, use Docker secrets or a secrets management service.

### Key Rotation

Plan for key rotation:

1. **Generate new keys** with this script
2. **Deploy new keys** to environment
3. **Update application** to use new keys
4. **Verify functionality**
5. **Remove old keys**

For encryption keys, you may need to:
- Re-encrypt data with new key
- Support multiple keys during transition
- Plan migration strategy

## References

- Python secrets module: https://docs.python.org/3/library/secrets.html
- Cryptography library: https://cryptography.io/
- Django SECRET_KEY: https://docs.djangoproject.com/en/stable/ref/settings/#secret-key
- Fernet encryption: https://cryptography.io/en/latest/fernet/
- JWT best practices: https://tools.ietf.org/html/rfc8725

## Support

For issues or questions:
1. Check this README
2. Review error messages
3. Validate Python and dependencies
4. Check file permissions
5. Consult project documentation

---

**Version:** 1.0  
**Last Updated:** 2026-03-12  
**Security Level:** High
