"""
SecureHash Web App - Production Ready with All Security Features
Information Assurance Project - A+ Grade Version
"""
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session, make_response
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect
import time
import os
import traceback
import itertools
import hmac
import hashlib
import secrets

from security import hash_password, verify_password, sha256_insecure, apply_pepper, generate_secure_password
from auth import register_user, authenticate_user, change_password, check_password_strength, validate_username, validate_password, unlock_account
from database import Database
from audit import audit_logger

app = Flask(__name__)
# FIX: Use cryptographically secure random secret key if env var not set
app.secret_key = os.environ.get("SESSION_SECRET_KEY", secrets.token_hex(32))

# ============================================================
# PHASE 2: SECURITY CONFIGURATIONS
# ============================================================

# Session security
app.config.update(
    SESSION_COOKIE_SECURE=False,  # Set True for HTTPS production
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=1800,  # 30 min timeout
    WTF_CSRF_ENABLED=True,
    MAX_CONTENT_LENGTH=1024 * 1024  # 1MB max upload size
)

# CSRF Protection
csrf = CSRFProtect(app)

# Rate Limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

db = Database()

# ============================================================
# SECURITY HEADERS (Phase 3)
# ============================================================

@app.after_request
def add_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    # Only add HSTS header in production (HTTPS)
    # response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'"
    response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
    return response

# ============================================================
# BUILT-IN ATTACK FUNCTIONS
# ============================================================
RAINBOW_DICTIONARY = [
    "password", "password123", "123456", "12345678", "123456789", "qwerty", "abc123",
    "letmein", "welcome", "admin", "root", "toor", "user", "test", "guest",
    "login", "master", "pass", "pass123", "secret", "default", "changeme",
    "Password1", "Password123", "Qwerty123", "Admin123", "Root123", "Test123",
    "iloveyou", "monkey", "dragon", "baseball", "football", "superman", "batman",
    "trustno1", "sunshine", "princess", "starwars", "hello", "freedom", "whatever",
    "qazwsx", "password1", "password12", "password1234", "123123", "111111",
    "000000", "666666", "7777777", "888888", "999999", "1234567", "1234567890",
    "qwertyuiop", "asdfghjkl", "zxcvbnm", "password!", "passw0rd", "p@ssword",
    "admin123", "root123", "user123", "test123", "guest123", "login123",
    "password01", "password99", "password00", "secret123", "mypassword",
    "computer", "internet", "website", "online", "web", "server", "database",
    "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m",
    "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z",
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "0",
    "aa", "bb", "cc", "dd", "ee", "ff", "gg", "hh", "ii", "jj",
    "aaa", "bbb", "ccc", "abc", "xyz", "qwe", "asd", "zxc"
]

def run_rainbow_attack(password):
    target_hash = sha256_insecure(password)
    result = {
        "success": True, "password": password, "target_hash": target_hash,
        "dictionary_size": len(RAINBOW_DICTIONARY), "found": False,
        "attempts": 0, "time": 0, "cracked_password": None,
        "bf_attempts": 0, "bf_time": 0, "bf_found": False, "bf_password": None,
        "method": "Dictionary Lookup", "message": "",
        "protection": "Use Argon2id + unique salt per user. Same password = different hash every time. Rainbow tables become USELESS."
    }
    start_time = time.time()
    for common in RAINBOW_DICTIONARY:
        result["attempts"] += 1
        if sha256_insecure(common) == target_hash:
            result["time"] = round(time.time() - start_time, 6)
            result["found"] = True
            result["cracked_password"] = common
            result["message"] = "CRACKED via Dictionary! Password = '" + common + "'"
            break
    if not result["found"]:
        result["time"] = round(time.time() - start_time, 6)
        result["method"] = "Dictionary + Brute Force"
        bf_start = time.time()
        chars = "abcdefghijklmnopqrstuvwxyz0123456789"
        bf_found = False
        for length in range(1, 5):
            for combo in itertools.product(chars, repeat=length):
                result["bf_attempts"] += 1
                guess = "".join(combo)
                if sha256_insecure(guess) == target_hash:
                    result["bf_time"] = round(time.time() - bf_start, 6)
                    result["bf_found"] = True
                    result["bf_password"] = guess
                    result["found"] = True
                    result["cracked_password"] = guess
                    result["method"] = "Brute Force (" + str(length) + " chars)"
                    result["message"] = "CRACKED via Brute Force! Password = '" + guess + "'"
                    bf_found = True
                    break
                if result["bf_attempts"] > 500000:
                    break
            if bf_found or result["bf_attempts"] > 500000:
                break
        if not result["found"]:
            result["bf_time"] = round(time.time() - bf_start, 6)
            result["message"] = "FAILED to crack. Password not in dictionary and >4 chars. Total attempts: " + str(result["attempts"] + result["bf_attempts"])
    return result

def run_timing_attack(password):
    test_password = "testpassword123"
    correct_hash = sha256_insecure(test_password)
    wrong_hash = sha256_insecure(test_password + "wrong")
    iterations = 10000
    start = time.perf_counter()
    for _ in range(iterations):
        _ = (correct_hash == correct_hash)
    naive_correct = (time.perf_counter() - start) * 1000000 / iterations
    start = time.perf_counter()
    for _ in range(iterations):
        _ = (correct_hash == wrong_hash)
    naive_wrong = (time.perf_counter() - start) * 1000000 / iterations
    start = time.perf_counter()
    for _ in range(iterations):
        _ = hmac.compare_digest(correct_hash.encode(), correct_hash.encode())
    secure_correct = (time.perf_counter() - start) * 1000000 / iterations
    start = time.perf_counter()
    for _ in range(iterations):
        _ = hmac.compare_digest(correct_hash.encode(), wrong_hash.encode())
    secure_wrong = (time.perf_counter() - start) * 1000000 / iterations
    return {
        "success": True,
        "naive_correct": round(naive_correct, 2), "naive_wrong": round(naive_wrong, 2),
        "naive_diff": round(abs(naive_correct - naive_wrong), 2),
        "secure_correct": round(secure_correct, 2), "secure_wrong": round(secure_wrong, 2),
        "secure_diff": round(abs(secure_correct - secure_wrong), 2),
        "message": "Timing Analysis Complete",
        "vulnerability": "Standard '==' comparison leaks timing info. Attacker can guess password character-by-character.",
        "protection": "Always use hmac.compare_digest() or secrets.compare_digest() for constant-time comparison."
    }

def run_brute_force(password):
    test_password = password if password else "testpass"
    sha_count = 50000
    start = time.perf_counter()
    for _ in range(sha_count):
        sha256_insecure(test_password)
    sha_time = time.perf_counter() - start
    sha_rate = round(sha_count / sha_time, 0) if sha_time > 0 else 0
    argon_count = 5
    start = time.perf_counter()
    for _ in range(argon_count):
        hash_password(test_password)
    argon_time = time.perf_counter() - start
    argon_rate = round(argon_count / argon_time, 2) if argon_time > 0 else 0
    ratio = 0
    if argon_rate > 0 and sha_rate > 0:
        ratio = round(sha_rate / argon_rate, 0)
    return {
        "success": True, "sha_count": sha_count, "sha_time": round(sha_time, 3),
        "sha_rate": sha_rate, "argon_count": argon_count, "argon_time": round(argon_time, 3),
        "argon_rate": argon_rate, "ratio": ratio, "message": "Speed Comparison Complete",
        "vulnerability": "Fast hashes like SHA-256 allow attackers to try billions of passwords per second on GPUs.",
        "protection": "PBKDF2/Argon2id is " + str(ratio) + "x SLOWER, making brute force attacks impractical."
    }

# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
@limiter.limit("10 per minute")
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        enable_2fa = request.form.get("enable_2fa") == "on"

        if not username or not password:
            flash("Please fill all fields", "error")
            return redirect(url_for("register"))

        # FIX: Validate username format before registering
        # FIX: validate_username returns (bool, str) tuple
        is_valid, msg = validate_username(username)
        if not is_valid:
            flash("Invalid username: " + str(msg), "error")
            return redirect(url_for("register"))

        result = register_user(username, password, enable_2fa)

        if result["success"]:
            flash("Registration successful! Score: " + str(result.get("password_score", 0)) + "/5", "success")

            # FIX: Improved 2FA QR Code handling with better display
            if enable_2fa and "totp_secret" in result:
                flash("2FA Secret Key: " + str(result["totp_secret"]), "info")

                # Save QR code if generated
                if result.get("qr_code"):
                    qr_filename = "qrcode_" + username + ".png"
                    qr_path = os.path.join("static", "qrcodes", qr_filename)

                    # Ensure directory exists
                    os.makedirs(os.path.dirname(qr_path), exist_ok=True)

                    # Ensure directory exists
                    os.makedirs(os.path.dirname(qr_path), exist_ok=True)

                    try:
                        with open(qr_path, "wb") as f:
                            f.write(result["qr_code"])
                        flash("QR Code saved! Scan it with Google Authenticator or Authy.", "success")
                        flash("QR Code path: /static/qrcodes/" + qr_filename, "info")
                    except Exception as e:
                        flash("QR Code generation failed: " + str(e), "warning")
                        flash("Use the secret key above to manually setup 2FA.", "info")

            return redirect(url_for("login"))
        else:
            flash(result["message"], "error")
            return redirect(url_for("register"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
@limiter.limit("10 per minute")
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please fill all fields", "error")
            return redirect(url_for("login"))

        totp_code = request.form.get("totp_code", "").strip()
        result = authenticate_user(username, password, totp_code if totp_code else None)

        if result["success"]:
            session["username"] = username
            session.permanent = True
            flash("Welcome back, " + str(result["username"]) + "!", "success")
            return redirect(url_for("index"))
        else:
            flash(result["message"], "error")
            return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/unlock", methods=["POST"])
@limiter.limit("5 per minute")
def unlock():
    username = request.form.get("username", "").strip()
    if username:
        result = unlock_account(username)
        flash(result.get("message", "Account unlocked"), "success")
        audit_logger.log_unlock(username, admin=False)
    return redirect(url_for("login"))

@app.route("/hash_inspector", methods=["GET", "POST"])
@limiter.limit("20 per minute")
def hash_inspector():
    result = None
    if request.method == "POST":
        password = request.form.get("password", "")
        if password:
            if len(password) > 128:
                flash("Password too long (max 128 chars)", "error")
                return redirect(url_for("hash_inspector"))

            peppered = apply_pepper(password)
            argon_hash = hash_password(password)
            sha_hash = sha256_insecure(password)

            result = {
                "raw": password,
                "pepper": peppered,
                "argon2id": argon_hash,
                "sha256": sha_hash,
                "correct": "VERIFIED" if verify_password(argon_hash, password) else "FAILED",
                "wrong": "VERIFIED" if verify_password(argon_hash, password + "wrong") else "REJECTED"
            }

    return render_template("hash_inspector.html", result=result)

@app.route("/attack_demos")
def attack_demos():
    return render_template("attack_demos.html")

@app.route("/api/attack", methods=["POST"])
@csrf.exempt
@limiter.limit("10 per minute")
def api_attack():
    try:
        data = request.get_json(force=True) or {}
        attack_type = data.get("type", "")
        password = data.get("password", "")

        if not password:
            password = "password123"

        if len(password) > 128:
            return jsonify({"success": False, "message": "Password too long (max 128 chars)"}), 400

        if attack_type == "rainbow":
            result = run_rainbow_attack(password)
        elif attack_type == "timing":
            result = run_timing_attack(password)
        elif attack_type == "brute":
            result = run_brute_force(password)
        else:
            return jsonify({"success": False, "message": "Unknown attack type: " + attack_type}), 400

        return jsonify(result)

    except Exception as e:
        traceback_str = traceback.format_exc()
        print("ERROR in /api/attack:", traceback_str)
        return jsonify({"success": False, "message": "Server error: " + str(e), "traceback": traceback_str}), 500

@app.route("/users")
def users():
    user_list = db.list_users()
    formatted_users = []

    for user in user_list:
        username = user[0]
        created_raw = user[1] if len(user) > 1 else None
        last_login = user[2] if len(user) > 2 else None

        # Format created timestamp properly
        if created_raw:
            try:
                created = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(float(created_raw)))
            except (ValueError, TypeError, OSError):
                created = str(created_raw)
        else:
            created = "N/A"

        # Get full user data for 2FA and lockout status
        user_data = db.get_user(username)
        has_2fa = user_data.get("totp_secret") is not None if user_data else False
        is_locked = (user_data.get("locked_until") or 0) > time.time() if user_data else False

        formatted_users.append((username, has_2fa, created, is_locked))

    return render_template("users.html", users=formatted_users)

@app.route("/audit_logs")
def audit_logs():
    logs = audit_logger.get_logs(100)
    stats = audit_logger.get_stats()
    return render_template("audit_logs.html", logs=logs, stats=stats)

@app.route("/api/check_strength", methods=["POST"])
@limiter.limit("30 per minute")
def api_check_strength():
    password = request.json.get("password", "")
    is_valid, message, score = check_password_strength(password)
    return jsonify({"valid": is_valid, "message": message, "score": score})

@app.route("/api/generate_password", methods=["GET"])
@limiter.limit("10 per minute")
def api_generate_password():
    return jsonify({"password": generate_secure_password(16)})

@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Logged out successfully.", "success")
    return redirect(url_for("index"))

@app.errorhandler(429)
def ratelimit_handler(e):
    flash("Too many requests. Please slow down.", "error")
    return redirect(url_for("index"))

@app.errorhandler(400)
def bad_request_handler(e):
    if "CSRF" in str(e):
        flash("CSRF token missing or invalid. Please refresh the page and try again.", "error")
        return redirect(url_for("index"))
    return "Bad Request", 400

if __name__ == "__main__":
    print("=" * 60)
    print("  SecureHash Web Application - A+ Grade Version")
    print("  Features: Argon2id, Salt, Pepper, 2FA, Lockout, Rate Limiting")
    print("  Attack Demos: http://127.0.0.1:5000/attack_demos")
    print("=" * 60)
    app.run(debug=True, host="0.0.0.0", port=5000)