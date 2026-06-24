"""
Attack Demonstration Module - Shows WHY SHA-256 is insecure vs Argon2id.
Educational purposes only - demonstrates vulnerabilities in weak hashing.
"""
import time
import hashlib
from security import sha256_insecure, hash_password, verify_password
from database import Database

db = Database()

class AttackDemo:
    """Demonstrates security vulnerabilities for educational purposes."""

    @staticmethod
    def rainbow_table_attack_demo():
        """Demonstrates SHA-256 vulnerability to rainbow table attacks."""
        print("\n" + "="*60)
        print("Rainbow Table Attack on SHA-256 (No Salt)")
        print("="*60)

        target_password = "password123"
        target_hash = sha256_insecure(target_password)

        print(f"\nTarget Hash: {target_hash}")

        rainbow_table = {
            "password": sha256_insecure("password"),
            "123456": sha256_insecure("123456"),
            "qwerty": sha256_insecure("qwerty"),
            "password123": sha256_insecure("password123"),
            "admin": sha256_insecure("admin"),
            "letmein": sha256_insecure("letmein"),
        }

        start_time = time.time()
        cracked = None
        for pwd, h in rainbow_table.items():
            if h == target_hash:
                cracked = pwd
                break

        elapsed = time.time() - start_time

        if cracked:
            print(f"CRACKED: Password = '{cracked}'")
            print(f"Time: {elapsed:.6f}s (INSTANT - no salt)")
        else:
            print("Not in table")

        print("\nProtection: Argon2id + unique salt per user")
        print("Pre-computed tables become useless")

    @staticmethod
    def timing_attack_demo():
        """Demonstrates timing attack vulnerability in string comparison."""
        print("\n" + "="*60)
        print("Timing Attack on String Comparison")
        print("="*60)

        test_password = "SecretPassword123!"
        test_hash = sha256_insecure(test_password)

        def naive_compare(stored, entered):
            return stored == entered

        def secure_compare(stored, entered):
            import hmac
            return hmac.compare_digest(stored, entered)

        trials = 1000

        # Naive comparison
        start = time.perf_counter()
        for _ in range(trials):
            naive_compare(test_hash, test_hash)
        naive_correct = (time.perf_counter() - start) / trials * 1e6

        wrong_hash = "0" + test_hash[1:]
        start = time.perf_counter()
        for _ in range(trials):
            naive_compare(test_hash, wrong_hash)
        naive_wrong = (time.perf_counter() - start) / trials * 1e6

        # Secure comparison
        start = time.perf_counter()
        for _ in range(trials):
            secure_compare(test_hash, test_hash)
        secure_correct = (time.perf_counter() - start) / trials * 1e6

        start = time.perf_counter()
        for _ in range(trials):
            secure_compare(test_hash, wrong_hash)
        secure_wrong = (time.perf_counter() - start) / trials * 1e6

        print(f"\nNaive '==' Comparison:")
        print(f"  Correct: {naive_correct:.2f} μs")
        print(f"  Wrong:   {naive_wrong:.2f} μs")
        print(f"  Diff:    {abs(naive_correct - naive_wrong):.2f} μs (VULNERABLE)")

        print(f"\nSecure hmac.compare_digest():")
        print(f"  Correct: {secure_correct:.2f} μs")
        print(f"  Wrong:   {secure_wrong:.2f} μs")
        print(f"  Diff:    {abs(secure_correct - secure_wrong):.2f} μs (SAFE)")

        print("\nLesson: Use hmac.compare_digest() for constant-time comparison")

    @staticmethod
    def brute_force_speed_demo():
        """Compares brute-force speed of SHA-256 vs Argon2id."""
        print("\n" + "="*60)
        print("Brute Force Speed Comparison")
        print("="*60)

        test_password = "abc"

        # SHA-256 speed
        print("\nSHA-256 (Fast - BAD for passwords)")
        start = time.time()
        iterations = 100000
        for i in range(iterations):
            sha256_insecure(f"attempt{i}")
        sha_time = time.time() - start
        sha_rate = iterations / sha_time
        print(f"  {iterations:,} hashes in {sha_time:.2f}s")
        print(f"  Rate: {sha_rate:,.0f} hashes/second")

        # Argon2id speed
        print("\nArgon2id (Slow - GOOD for passwords)")
        start = time.time()
        iterations = 10
        for i in range(iterations):
            hash_password(f"attempt{i}")
        argon_time = time.time() - start
        argon_rate = iterations / argon_time
        print(f"  {iterations} hashes in {argon_time:.2f}s")
        print(f"  Rate: {argon_rate:.2f} hashes/second")
        print(f"  {sha_rate/argon_rate:,.0f}x SLOWER than SHA-256")

        print("\nSummary:")
        print("  SHA-256: Designed for SPEED (file integrity)")
        print("  Argon2id: Designed for SLOWNESS (passwords)")