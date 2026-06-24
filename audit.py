"""
Audit Logging Module with Integrity Protection
Features: Event logging, HMAC signatures, Log verification
"""
import os
import time
import hmac
import hashlib
from config import LOG_INTEGRITY_KEY

class AuditLogger:
    def __init__(self, log_file="audit.log"):
        self.log_file = log_file
        self.key = LOG_INTEGRITY_KEY.encode() if isinstance(LOG_INTEGRITY_KEY, str) else LOG_INTEGRITY_KEY

    def _generate_mac(self, entry):
        """Generate HMAC for log entry integrity."""
        return hmac.new(self.key, entry.encode(), hashlib.sha256).hexdigest()[:16]

    def _verify_mac(self, entry, mac):
        """Verify HMAC for a log entry."""
        expected = self._generate_mac(entry)
        return hmac.compare_digest(expected, mac)

    def log_event(self, event_type, username, details, success=True):
        """Log an event with HMAC signature."""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        status = "SUCCESS" if success else "FAILURE"
        entry = f"{timestamp} | {event_type} | {username} | {status} | {details}"
        mac = self._generate_mac(entry)
        signed_entry = f"{entry} | HMAC:{mac}\n"

        with open(self.log_file, "a") as f:
            f.write(signed_entry)

    def log_registration(self, username, success, has_2fa=False):
        details = f"2FA={'YES' if has_2fa else 'NO'}"
        self.log_event("REGISTER", username, details, success)

    def log_login_attempt(self, username, success):
        self.log_event("LOGIN", username, "Authentication attempt", success)

    def log_password_change(self, username, success):
        self.log_event("PASSWORD_CHANGE", username, "Password change attempt", success)

    def log_lockout(self, username, duration_minutes):
        self.log_event("LOCKOUT", username, f"Account locked for {duration_minutes} minutes", False)

    def log_unlock(self, username, admin=False):
        source = "Admin" if admin else "User"
        self.log_event("UNLOCK", username, f"Account unlocked by {source}", True)

    def get_logs(self, limit=100):
        """Get recent logs."""
        try:
            with open(self.log_file, "r") as f:
                lines = f.readlines()
            return lines[-limit:]
        except FileNotFoundError:
            return []

    def verify_logs(self):
        """
        Verify integrity of all log entries.
        Returns: (is_valid, tampered_count, total_count)
        """
        try:
            with open(self.log_file, "r") as f:
                lines = f.readlines()
        except FileNotFoundError:
            return True, 0, 0

        tampered = 0
        total = 0

        for line in lines:
            line = line.strip()
            if not line:
                continue
            total += 1

            if "HMAC:" not in line:
                tampered += 1
                continue

            parts = line.rsplit(" | HMAC:", 1)
            if len(parts) != 2:
                tampered += 1
                continue

            entry, mac = parts
            if not self._verify_mac(entry, mac):
                tampered += 1

        return tampered == 0, tampered, total

    def get_stats(self):
        """Get log statistics."""
        logs = self.get_logs(1000)
        success = sum(1 for l in logs if "SUCCESS" in l)
        failure = sum(1 for l in logs if "FAILURE" in l)
        is_valid, tampered, total = self.verify_logs()
        return {
            "total": total,
            "success": success,
            "failure": failure,
            "tampered": tampered,
            "integrity_valid": is_valid
        }

# Global instance
audit_logger = AuditLogger()