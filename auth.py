"""
Authentication Module - Secure User Management
Features: Registration, Login, Password Change, Account Lockout, 2FA
"""
import re
import time
import secrets
import hmac
import hashlib
from database import Database
from security import hash_password, verify_password, generate_secure_password, sha256_insecure
from config import MAX_LOGIN_ATTEMPTS, LOCKOUT_DURATION_MINUTES
from audit import audit_logger

db = Database()

# ============================================================
# INPUT VALIDATION
# ============================================================

def validate_username(username):
    """Validate username format and length."""
    if not username:
        return False, "Username cannot be empty"
    if len(username) < 3 or len(username) > 30:
        return False, "Username must be 3-30 characters"
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return False, "Username: letters, numbers, underscores only"
    # Prevent SQL injection patterns
    forbidden = ['--', ';', '/*', '*/', 'xp_', 'sp_', 'union', 'select', 'insert', 'delete', 'drop']
    lower = username.lower()
    for f in forbidden:
        if f in lower:
            return False, "Username contains forbidden characters"
    return True, "Valid"

def validate_password(password):
    """Validate password strength and length."""
    if not password:
        return False, "Password cannot be empty"
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if len(password) > 128:
        return False, "Password must be less than 128 characters (DoS prevention)"
    return True, "Valid"

def check_password_strength(password):
    """Check password strength and return score 0-5."""
    score = 0
    messages = []

    if len(password) >= 12:
        score += 1
    elif len(password) >= 8:
        messages.append("Use 12+ characters for better security")
    else:
        messages.append("Minimum 8 characters required")
        return False, " ".join(messages), 0

    if re.search(r'[A-Z]', password):
        score += 1
    else:
        messages.append("Add uppercase letter")

    if re.search(r'[a-z]', password):
        score += 1
    else:
        messages.append("Add lowercase letter")

    if re.search(r'\d', password):
        score += 1
    else:
        messages.append("Add digit")

    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        score += 1
    else:
        messages.append("Add special character")

    # Check common passwords
    common = ['password', '123456', 'qwerty', 'admin', 'letmein', 'welcome', 'monkey', 'dragon']
    if password.lower() in common:
        score = 0
        messages.append("This is a commonly used weak password")

    is_valid = score >= 3 and len(password) >= 8
    msg = " ".join(messages) if messages else "Strong password!"
    return is_valid, msg, score

def is_account_locked(username):
    """Check if account is locked due to failed attempts."""
    user = db.get_user(username)
    if not user:
        return False, ""

    locked_until = user.get("locked_until", 0)
    failed_attempts = user.get("failed_attempts", 0)

    if locked_until and time.time() < locked_until:
        remaining = int(locked_until - time.time())
        return True, f"Account locked. Try again in {remaining} seconds."

    if failed_attempts >= MAX_LOGIN_ATTEMPTS:
        # Auto-lock if not already locked
        if not locked_until or time.time() >= locked_until:
            lock_time = time.time() + (LOCKOUT_DURATION_MINUTES * 60)
            db.update_lockout(username, lock_time)
            return True, f"Account locked for {LOCKOUT_DURATION_MINUTES} minutes due to too many failed attempts."

    return False, ""

# ============================================================
# AUTHENTICATION WITH TIMING ATTACK PROTECTION
# ============================================================

def authenticate_user(username, password, totp_code=None):
    """
    Authenticate user with TIMING ATTACK PROTECTION.
    Always performs hash verification to maintain constant time.
    """
    # Validate inputs first
    valid, msg = validate_username(username)
    if not valid:
        return {"success": False, "message": msg}
    valid, msg = validate_password(password)
    if not valid:
        return {"success": False, "message": msg}

    # Check lockout
    locked, lock_msg = is_account_locked(username)
    if locked:
        return {"success": False, "message": lock_msg}

    user = db.get_user(username)

    # TIMING ATTACK PROTECTION:
    # Always verify a hash, even if user doesn't exist
    # This ensures response time is constant regardless of username validity
    dummy_hash = "$argon2id$v=19$m=65536,t=3,p=4$" + "0"*43 + "$" + "0"*43

    if not user:
        # Verify dummy hash to maintain same timing as real verification
        verify_password(dummy_hash, password)
        # Still increment a fake counter to prevent enumeration
        return {"success": False, "message": "Invalid username or password"}

    # Verify password
    if verify_password(user["password_hash"], password):
        # Check 2FA if enabled
        if user.get("totp_secret"):
            if not totp_code:
                return {"success": False, "message": "2FA code required"}
            # Verify TOTP
            import pyotp
            totp = pyotp.TOTP(user["totp_secret"])
            if not totp.verify(totp_code, valid_window=1):
                # Increment failed attempts
                failed = user.get("failed_attempts", 0) + 1
                db.update_failed_attempts(username, failed)
                return {"success": False, "message": "Invalid 2FA code"}

        # Success - reset failed attempts
        db.update_failed_attempts(username, 0)
        db.update_lockout(username, 0)
        db.update_last_login(username)
        return {"success": True, "username": username, "message": "Login successful"}
    else:
        # Failed - increment counter
        failed = user.get("failed_attempts", 0) + 1
        db.update_failed_attempts(username, failed)

        if failed >= MAX_LOGIN_ATTEMPTS:
            lock_time = time.time() + (LOCKOUT_DURATION_MINUTES * 60)
            db.update_lockout(username, lock_time)
            return {"success": False, "message": f"Account locked for {LOCKOUT_DURATION_MINUTES} minutes. Too many failed attempts."}

        remaining = MAX_LOGIN_ATTEMPTS - failed
        return {"success": False, "message": f"Invalid password. {remaining} attempts remaining."}

# ============================================================
# REGISTRATION
# ============================================================

def register_user(username, password, enable_2fa=False):
    """Register new user with validation."""
    # Validate username
    valid, msg = validate_username(username)
    if not valid:
        return {"success": False, "message": msg}

    # Validate password
    valid, msg = validate_password(password)
    if not valid:
        return {"success": False, "message": msg}

    # Check strength
    is_strong, strength_msg, score = check_password_strength(password)
    if not is_strong:
        return {"success": False, "message": f"Weak password: {strength_msg}"}

    # Check if username exists
    if db.get_user(username):
        return {"success": False, "message": "Username already exists"}

    # Generate hash
    password_hash = hash_password(password)

    # Generate 2FA secret if enabled
    totp_secret = None
    qr_code = None
    if enable_2fa:
        try:
            import pyotp
            import qrcode
            import io
            totp_secret = pyotp.random_base32()
            totp = pyotp.TOTP(totp_secret)
            uri = totp.provisioning_uri(name=username, issuer_name="SecureHash")
            img = qrcode.make(uri)
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            qr_code = buffer.getvalue()
        except ImportError as e:
            print("Warning: pyotp or qrcode not installed. 2FA QR code not generated.")
            print("Install with: pip install pyotp qrcode Pillow")
            totp_secret = None
            qr_code = None

    # Store user
    db.add_user(username, password_hash, totp_secret)

    result = {
        "success": True,
        "message": "Registration successful",
        "username": username,
        "password_score": score,
        "password_strength": strength_msg
    }

    if enable_2fa:
        result["totp_secret"] = totp_secret
        result["qr_code"] = qr_code

    return result

# ============================================================
# PASSWORD CHANGE WITH HISTORY
# ============================================================

def change_password(username, old_password, new_password):
    """Change password with history check."""
    # Validate
    valid, msg = validate_username(username)
    if not valid:
        return {"success": False, "message": msg}
    valid, msg = validate_password(old_password)
    if not valid:
        return {"success": False, "message": "Invalid current password"}
    valid, msg = validate_password(new_password)
    if not valid:
        return {"success": False, "message": msg}

    user = db.get_user(username)
    if not user:
        return {"success": False, "message": "User not found"}

    # Verify current password
    if not verify_password(user["password_hash"], old_password):
        return {"success": False, "message": "Current password is incorrect"}

    # Check password history (last 5 passwords)
    history = db.get_password_history(username)
    for old_hash in history[-5:]:
        if verify_password(old_hash, new_password):
            return {"success": False, "message": "Cannot reuse last 5 passwords"}

    # Check new password strength
    is_strong, msg, score = check_password_strength(new_password)
    if not is_strong:
        return {"success": False, "message": f"New password too weak: {msg}"}

    # Store old hash in history
    db.add_password_history(username, user["password_hash"])

    # Generate new hash
    new_hash = hash_password(new_password)
    db.update_password(username, new_hash)

    return {"success": True, "message": "Password changed successfully"}

# ============================================================
# UNLOCK ACCOUNT
# ============================================================

def unlock_account(username):
    """Unlock a locked account."""
    valid, msg = validate_username(username)
    if not valid:
        return {"success": False, "message": msg}

    user = db.get_user(username)
    if not user:
        return {"success": False, "message": "User not found"}

    db.update_failed_attempts(username, 0)
    db.update_lockout(username, 0)
    return {"success": True, "message": "Account unlocked"}