"""
Security Module - Password Hashing & Verification
Uses Argon2id with Salt and Pepper
"""
import os
import secrets
import hashlib
import hmac
from argon2 import PasswordHasher
from argon2.low_level import Type
from config import PEPPER

# Argon2id configuration
ph = PasswordHasher(
    time_cost=3,      # Number of iterations
    memory_cost=65536, # 64 MB
    parallelism=4,     # Number of parallel threads
    hash_len=32,       # Hash length
    salt_len=16,       # Salt length
    type=Type.ID       # Argon2id
)

def generate_salt():
    """Generate a cryptographically secure random salt."""
    return secrets.token_hex(16)

def apply_pepper(password):
    """Apply pepper to password before hashing."""
    if isinstance(PEPPER, str):
        pepper_bytes = PEPPER.encode()
    else:
        pepper_bytes = PEPPER
    # HMAC password with pepper
    return hmac.new(pepper_bytes, password.encode(), hashlib.sha256).hexdigest()

def hash_password(password):
    """Hash password with Argon2id + Salt + Pepper."""
    # Step 1: Apply pepper
    peppered = apply_pepper(password)
    # Step 2: Hash with Argon2id (automatically generates salt)
    password_hash = ph.hash(peppered)
    return password_hash

def verify_password(password_hash, password):
    """Verify password against hash with constant-time comparison."""
    try:
        peppered = apply_pepper(password)
        ph.verify(password_hash, peppered)
        return True
    except Exception:
        return False

def sha256_insecure(password):
    """Insecure SHA-256 hash (for demonstration only)."""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_secure_password(length=16):
    """Generate a secure random password."""
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def hash_needs_upgrade(password_hash):
    """Check if hash needs upgrade to newer parameters."""
    try:
        ph.check_needs_rehash(password_hash)
        return True
    except Exception:
        return False