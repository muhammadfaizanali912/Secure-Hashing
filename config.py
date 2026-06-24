"""
Configuration Module - Secure Password Hashing System
All sensitive values loaded from environment variables
"""
import os
import secrets
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================
# CRITICAL: PEPPER MUST BE SET IN .env FILE
# Never auto-generate - it breaks all passwords on restart!
# ============================================================
PEPPER = os.environ.get("PASSWORD_PEPPER", "")
if not PEPPER:
    raise ValueError(
        "CRITICAL: PASSWORD_PEPPER environment variable is not set!\n"
        "1. Create a .env file in project root\n"
        "2. Add: PASSWORD_PEPPER=your_64_char_hex_string_here\n"
        "3. Generate one with: python -c \"import secrets; print(secrets.token_hex(32))\""
    )

# Ensure pepper is bytes
if isinstance(PEPPER, str):
    PEPPER = PEPPER.encode()

# Hashing configuration
HASH_ALGORITHM = "argon2id"
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30

# Session security
SESSION_SECRET_KEY = os.environ.get("SESSION_SECRET_KEY", secrets.token_hex(32))

# Log integrity key
LOG_INTEGRITY_KEY = os.environ.get("LOG_INTEGRITY_KEY", secrets.token_hex(32))

# Database
DATABASE_PATH = os.environ.get("DATABASE_PATH", "users.db")

print("[CONFIG] Loaded successfully. Pepper is set.")