#!/usr/bin/env python3
"""
========================================
Password Hashing & Verification System
Secure CLI Application
========================================

Features:
  ✅ Multi-User SQLite Database
  ✅ Argon2id Password Hashing with Pepper
  ✅ Password Strength Checker
  ✅ Rate Limiting & Account Lockout
  ✅ Security Audit Logging
  ✅ Secure Password Generator
  ✅ Password History (prevent reuse)
  ✅ TOTP 2-Factor Authentication
  ✅ Hash Upgrade Detection
  ✅ Rainbow Table Attack Demo (REAL - any password)
  ✅ Timing Attack Demo (REAL measurements)
  ✅ Brute Force Speed Comparison (REAL)

Usage:
  python main.py

Requirements:
  pip install -r requirements.txt
"""

import os
import sys
import base64
import time
import itertools
import hmac
import hashlib
from colorama import init, Fore, Style

# Initialize colorama for cross-platform colored output
init(autoreset=True)

from database import Database
from security import hash_password, verify_password, generate_secure_password, hash_needs_upgrade, sha256_insecure, apply_pepper
from auth import (
    register_user, authenticate_user, change_password,
    check_password_strength, is_account_locked
)
from audit import audit_logger

db = Database()

# ============================================================
# BUILT-IN ATTACK FUNCTIONS (No external dependency)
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
    print(Fore.CYAN + "\n" + "="*60)
    print(Fore.CYAN + "Rainbow Table / Dictionary Attack on SHA-256 (No Salt)")
    print(Fore.CYAN + "="*60)
    print(Fore.WHITE + "\nTarget Password: " + password)
    print(Fore.WHITE + "Target SHA-256:  " + target_hash)
    print(Fore.YELLOW + "\nDictionary Size: " + str(len(RAINBOW_DICTIONARY)) + " common passwords")

    found = False
    attempts = 0
    start_time = time.time()

    for common in RAINBOW_DICTIONARY:
        attempts += 1
        if sha256_insecure(common) == target_hash:
            elapsed = time.time() - start_time
            print(Fore.GREEN + "\n[+] FOUND in dictionary!")
            print(Fore.GREEN + "    Password: '" + common + "'")
            print(Fore.GREEN + "    Attempts: " + str(attempts))
            print(Fore.GREEN + "    Time: " + str(round(elapsed, 6)) + " seconds")
            found = True
            break

    if not found:
        elapsed = time.time() - start_time
        print(Fore.YELLOW + "\n[-] Not found in dictionary.")
        print(Fore.YELLOW + "    Dictionary attempts: " + str(attempts))
        print(Fore.YELLOW + "    Time: " + str(round(elapsed, 6)) + " seconds")
        print(Fore.YELLOW + "\n[*] Starting brute force (1-4 characters)...")

        bf_start = time.time()
        chars = "abcdefghijklmnopqrstuvwxyz0123456789"
        bf_found = False
        bf_attempts = 0

        for length in range(1, 5):
            for combo in itertools.product(chars, repeat=length):
                bf_attempts += 1
                guess = "".join(combo)
                if sha256_insecure(guess) == target_hash:
                    bf_elapsed = time.time() - bf_start
                    print(Fore.GREEN + "\n[+] CRACKED via brute force!")
                    print(Fore.GREEN + "    Password: '" + guess + "'")
                    print(Fore.GREEN + "    Length: " + str(length) + " characters")
                    print(Fore.GREEN + "    Brute force attempts: " + str(bf_attempts))
                    print(Fore.GREEN + "    Brute force time: " + str(round(bf_elapsed, 6)) + " seconds")
                    bf_found = True
                    found = True
                    break
                if bf_attempts > 500000:
                    break
            if bf_found or bf_attempts > 500000:
                break

        if not bf_found:
            bf_elapsed = time.time() - bf_start
            print(Fore.RED + "\n[-] FAILED to crack.")
            print(Fore.RED + "    Total attempts: " + str(attempts + bf_attempts))
            print(Fore.RED + "    Brute force time: " + str(round(bf_elapsed, 6)) + " seconds")
            print(Fore.RED + "    Password is not in dictionary and >4 characters.")

    print(Fore.CYAN + "\n" + "-"*60)
    print(Fore.CYAN + "PROTECTION:")
    print(Fore.CYAN + "  Use Argon2id + unique salt per user.")
    print(Fore.CYAN + "  Same password = different hash every time.")
    print(Fore.CYAN + "  Rainbow tables become USELESS.")
    print(Fore.CYAN + "="*60)

def run_timing_attack():
    test_password = "testpassword123"
    correct_hash = sha256_insecure(test_password)
    wrong_hash = sha256_insecure(test_password + "wrong")
    iterations = 10000

    print(Fore.CYAN + "\n" + "="*60)
    print(Fore.CYAN + "Timing Attack on String Comparison")
    print(Fore.CYAN + "="*60)
    print(Fore.WHITE + "\nTest password: " + test_password)
    print(Fore.WHITE + "Running " + str(iterations) + " iterations per test...")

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

    print(Fore.RED + "\nNaive '==' Comparison (VULNERABLE):")
    print(Fore.RED + "  Correct match: " + str(round(naive_correct, 2)) + " us")
    print(Fore.RED + "  Wrong match:   " + str(round(naive_wrong, 2)) + " us")
    print(Fore.RED + "  Difference:    " + str(round(abs(naive_correct - naive_wrong), 2)) + " us")

    print(Fore.GREEN + "\nSecure hmac.compare_digest() (SAFE):")
    print(Fore.GREEN + "  Correct match: " + str(round(secure_correct, 2)) + " us")
    print(Fore.GREEN + "  Wrong match:   " + str(round(secure_wrong, 2)) + " us")
    print(Fore.GREEN + "  Difference:    " + str(round(abs(secure_correct - secure_wrong), 2)) + " us")

    print(Fore.CYAN + "\n" + "-"*60)
    print(Fore.CYAN + "LESSON:")
    print(Fore.CYAN + "  Standard '==' leaks timing info.")
    print(Fore.CYAN + "  Attacker can guess password character-by-character.")
    print(Fore.CYAN + "  Always use hmac.compare_digest() for secrets.")
    print(Fore.CYAN + "="*60)

def run_brute_force():
    test_password = "testpass"

    print(Fore.CYAN + "\n" + "="*60)
    print(Fore.CYAN + "Brute Force Speed Comparison")
    print(Fore.CYAN + "="*60)
    print(Fore.WHITE + "\nTest password: " + test_password)

    sha_count = 50000
    print(Fore.YELLOW + "\n[*] Testing SHA-256 speed...")
    start = time.perf_counter()
    for _ in range(sha_count):
        sha256_insecure(test_password)
    sha_time = time.perf_counter() - start
    sha_rate = round(sha_count / sha_time, 0) if sha_time > 0 else 0
    print(Fore.RED + "\nSHA-256 (Fast - BAD for passwords):")
    print(Fore.RED + "  " + str(sha_count) + " hashes in " + str(round(sha_time, 2)) + " seconds")
    print(Fore.RED + "  Rate: " + str(sha_rate) + " hashes/second")

    argon_count = 5
    print(Fore.YELLOW + "\n[*] Testing Argon2id speed...")
    start = time.perf_counter()
    for _ in range(argon_count):
        hash_password(test_password)
    argon_time = time.perf_counter() - start
    argon_rate = round(argon_count / argon_time, 2) if argon_time > 0 else 0
    print(Fore.GREEN + "\nArgon2id (Slow - GOOD for passwords):")
    print(Fore.GREEN + "  " + str(argon_count) + " hashes in " + str(round(argon_time, 2)) + " seconds")
    print(Fore.GREEN + "  Rate: " + str(argon_rate) + " hashes/second")

    if argon_rate > 0 and sha_rate > 0:
        ratio = round(sha_rate / argon_rate, 0)
        print(Fore.CYAN + "\n" + "-"*60)
        print(Fore.CYAN + "RESULT:")
        print(Fore.CYAN + "  Argon2id is " + str(ratio) + "x SLOWER than SHA-256")
        print(Fore.CYAN + "="*60)

    print(Fore.CYAN + "\nSUMMARY:")
    print(Fore.CYAN + "  SHA-256: Designed for SPEED (file integrity)")
    print(Fore.CYAN + "  Argon2id: Designed for SLOWNESS (passwords)")
    print(Fore.CYAN + "="*60)

# ============================================================
# UI FUNCTIONS
# ============================================================

def print_banner():
    """Print the application banner."""
    print(Fore.CYAN + "="*60)
    print(Fore.CYAN + "    PASSWORD HASHING & VERIFICATION SYSTEM")
    print(Fore.CYAN + "="*60)

def print_menu():
    """Print the main menu."""
    print("\n" + Fore.YELLOW + "MAIN MENU")
    print(Fore.WHITE + "-" * 40)
    print("  1. Register New User")
    print("  2. Login User")
    print("  3. Change Password")
    print("  4. Generate Secure Password")
    print("  5. List All Users")
    print("  6. View Audit Logs")
    print("  7. Attack Demonstrations")
    print("  8. Hash Inspector (Show Hash Pipeline)")
    print("  9. Exit")
    print(Fore.WHITE + "-" * 40)

def register_flow():
    """User registration flow."""
    print("\n" + Fore.GREEN + "--- USER REGISTRATION ---")

    username = input("Enter username: ").strip()
    if not username:
        print(Fore.RED + "Username cannot be empty")
        return

    print(Fore.YELLOW + "\nPassword Requirements:")
    print("  Minimum 8 characters")
    print("  At least one uppercase letter")
    print("  At least one lowercase letter")
    print("  At least one digit")
    print("  At least one special character (!@#$%^&*)")
    print("  Cannot be a common weak password")

    import getpass
    password = getpass.getpass("\nCreate password: ")

    is_valid, message, score = check_password_strength(password)
    strength_colors = [Fore.RED, Fore.RED, Fore.YELLOW, Fore.YELLOW, Fore.GREEN, Fore.GREEN]
    strength_labels = ["Very Weak", "Weak", "Fair", "Good", "Strong", "Very Strong"]
    print("\nPassword Strength: " + strength_colors[score] + strength_labels[score] + " (" + str(score) + "/5)")

    if not is_valid:
        print(Fore.RED + message)
        return

    enable_2fa = input("\nEnable 2-Factor Authentication (TOTP)? (y/n): ").lower().strip() == "y"

    result = register_user(username, password, enable_2fa)

    if result["success"]:
        print(Fore.GREEN + "\nRegistration Successful!")
        print("   Username: " + username)

        if enable_2fa:
            print(Fore.CYAN + "\n2FA Setup:")
            print("   Scan the QR code with Google Authenticator or similar app")
            print("   Secret Key: " + str(result.get('totp_secret', 'N/A')))

            qr_data = result.get("qr_code")
            if qr_data:
                qr_path = "qrcode_" + username + ".png"
                with open(qr_path, "wb") as f:
                    f.write(qr_data)
                print("   QR Code saved to: " + qr_path)

        audit_logger.log_registration(username, True, enable_2fa)
    else:
        print(Fore.RED + "\nRegistration Failed: " + result['message'])
        audit_logger.log_registration(username, False, enable_2fa)

def login_flow():
    """User login flow."""
    print("\n" + Fore.GREEN + "--- USER LOGIN ---")

    username = input("Enter username: ").strip()
    if not username:
        print(Fore.RED + "Username cannot be empty")
        return

    locked, lock_msg = is_account_locked(username)
    if locked:
        print(Fore.RED + "\n" + lock_msg)
        audit_logger.log_lockout(username, 15)
        return

    import getpass
    password = getpass.getpass("Enter password: ")

    user = db.get_user(username)
    needs_2fa = user and user.get("totp_secret")

    totp_code = None
    if needs_2fa:
        totp_code = input("Enter 2FA code from authenticator app: ").strip()

    result = authenticate_user(username, password, totp_code)

    if result["success"]:
        print(Fore.GREEN + "\nLogin Successful!")
        print("   Welcome, " + username + "!")

        if user and hash_needs_upgrade(user["password_hash"]):
            print(Fore.YELLOW + "\nYour password hash has been upgraded to stronger parameters.")

        audit_logger.log_login_attempt(username, True)
    else:
        print(Fore.RED + "\nLogin Failed: " + result['message'])
        audit_logger.log_login_attempt(username, False)

def change_password_flow():
    """Password change flow."""
    print("\n" + Fore.GREEN + "--- CHANGE PASSWORD ---")

    username = input("Enter username: ").strip()
    if not username:
        print(Fore.RED + "Username cannot be empty")
        return

    import getpass
    old_password = getpass.getpass("Current password: ")

    user = db.get_user(username)
    if not user or not verify_password(user["password_hash"], old_password):
        print(Fore.RED + "Current password is incorrect")
        audit_logger.log_password_change(username, False)
        return

    print(Fore.YELLOW + "\nPassword Requirements:")
    print("  Minimum 8 characters")
    print("  Uppercase, lowercase, digit, special character")
    print("  Cannot reuse last 5 passwords")

    new_password = getpass.getpass("New password: ")
    confirm_password = getpass.getpass("Confirm new password: ")

    if new_password != confirm_password:
        print(Fore.RED + "Passwords do not match")
        return

    result = change_password(username, old_password, new_password)

    if result["success"]:
        print(Fore.GREEN + "\nPassword changed successfully!")
        audit_logger.log_password_change(username, True)
    else:
        print(Fore.RED + "\n" + result['message'])
        audit_logger.log_password_change(username, False)

def generate_password_flow():
    """Secure password generator."""
    print("\n" + Fore.GREEN + "--- SECURE PASSWORD GENERATOR ---")

    try:
        length = int(input("Enter password length (default 16): ") or "16")
        if length < 8:
            print(Fore.YELLOW + "Minimum 8 characters recommended")
            length = 8
    except ValueError:
        length = 16

    password = generate_secure_password(length)

    print(Fore.CYAN + "\nGenerated Password: " + password)

    is_valid, message, score = check_password_strength(password)
    strength_colors = [Fore.RED, Fore.RED, Fore.YELLOW, Fore.YELLOW, Fore.GREEN, Fore.GREEN]
    strength_labels = ["Very Weak", "Weak", "Fair", "Good", "Strong", "Very Strong"]
    print("Strength: " + strength_colors[score] + strength_labels[score] + " (" + str(score) + "/5)")

    print(Fore.YELLOW + "\nTip: Use a password manager to store this securely.")

def list_users_flow():
    """List all registered users."""
    print("\n" + Fore.GREEN + "--- REGISTERED USERS ---")

    users = db.list_users()
    if not users:
        print(Fore.YELLOW + "No users registered yet.")
        return

    print("\n" + "{:<20} {:<20} {:<20}".format("Username", "Created", "Last Login"))
    print("-" * 60)
    for username, created, last_login in users:
        last = last_login if last_login else "Never"
        print("{:<20} {:<20} {:<20}".format(username, created, last))
    print("\nTotal users: " + str(len(users)))

def view_logs_flow():
    """View security audit logs."""
    print("\n" + Fore.GREEN + "--- SECURITY AUDIT LOGS ---")

    logs = audit_logger.get_logs(100)
    if not logs:
        print(Fore.YELLOW + "No logs found.")
        return

    print("\nShowing last " + str(len(logs)) + " entries:\n")
    for entry in logs:
        if "FAILURE" in entry:
            print(Fore.RED + entry.strip())
        elif "SUCCESS" in entry:
            print(Fore.GREEN + entry.strip())
        else:
            print(entry.strip())

def attack_demos_flow():
    """Run attack demonstration scenarios."""
    print("\n" + Fore.RED + "ATTACK DEMONSTRATIONS")
    print(Fore.YELLOW + "These demos show WHY secure hashing matters!\n")

    print("Available demos:")
    print("  1. Rainbow Table Attack (SHA-256 vs Argon2id)")
    print("  2. Timing Attack (Naive vs Constant-time comparison)")
    print("  3. Brute Force Speed Comparison")
    print("  4. Run ALL demos")

    choice = input("\nChoose demo (1/2/3/4): ").strip()

    if choice == "1":
        password = input("\nEnter password to attack (default: password123): ").strip()
        if not password:
            password = "password123"
        run_rainbow_attack(password)
    elif choice == "2":
        run_timing_attack()
    elif choice == "3":
        run_brute_force()
    elif choice == "4":
        password = input("\nEnter password for rainbow table (default: password123): ").strip()
        if not password:
            password = "password123"
        run_rainbow_attack(password)
        input("\nPress Enter to continue...")
        run_timing_attack()
        input("\nPress Enter to continue...")
        run_brute_force()
    else:
        print(Fore.RED + "Invalid choice")


def hash_inspector_flow():
    """Educational Hash Inspector - Shows the complete hashing pipeline."""
    print("\n" + Fore.CYAN + "HASH INSPECTOR")
    print(Fore.WHITE + "=" * 65)

    password = input("Enter a password to hash: ")
    if not password:
        print(Fore.RED + "Password cannot be empty")
        return

    print("\nRaw Password: " + password)

    peppered = apply_pepper(password)
    print("After Pepper: " + peppered)

    argon_hash = hash_password(password)
    print("Argon2id Hash: " + argon_hash)

    sha_hash = sha256_insecure(password)
    print("SHA-256 Hash: " + sha_hash)

    is_valid = verify_password(argon_hash, password)
    print("Correct Password: " + ("VERIFIED" if is_valid else "FAILED"))
    wrong_check = verify_password(argon_hash, password + "wrong")
    print("Wrong Password: " + ("REJECTED" if not wrong_check else "ERROR"))

def main():
    """Main application loop."""
    print_banner()

    while True:
        print_menu()
        choice = input(Fore.YELLOW + "Choose option (1-9): " + Style.RESET_ALL).strip()

        if choice == "1":
            register_flow()
        elif choice == "2":
            login_flow()
        elif choice == "3":
            change_password_flow()
        elif choice == "4":
            generate_password_flow()
        elif choice == "5":
            list_users_flow()
        elif choice == "6":
            view_logs_flow()
        elif choice == "7":
            attack_demos_flow()
        elif choice == "8":
            hash_inspector_flow()
        elif choice == "9":
            print(Fore.CYAN + "\nExiting program. Stay secure!")
            break
        else:
            print(Fore.RED + "\nInvalid choice. Please enter 1-9.")

if __name__ == "__main__":
    main()