<div align="center">

# 🔐 SecureHash

**Password Hashing & Verification System**

*A comprehensive Information Assurance project demonstrating modern password security techniques with real-time attack simulations.*

</div>

---

## 📋 Table of Contents

- 🚀 Features
- 🏗️ Architecture
- 🔒 Security Analysis
- 📸 Screenshots
- ⚙️ Installation
- 🎮 Usage
- ⚔️ Attack Demos
- 🔌 API Documentation
- ✅ Security Checklist
- 📁 Project Structure
- 🛠️ Technologies
- 📄 Files Overview
- 🎓 Educational Value

---

## 🚀 Features

### 🔒 Core Security
- ✅ Argon2id password hashing (OWASP Gold Standard 2026)
- ✅ Unique salt per user (prevents rainbow tables)
- ✅ Pepper (server-side secret for defense in depth)
- ✅ TOTP 2-Factor Authentication (Google Authenticator compatible)
- ✅ Account lockout after 5 failed attempts (30-minute cooldown)
- ✅ Rate limiting (10 requests/minute per IP)
- ✅ CSRF protection on all forms
- ✅ Secure session cookies (HTTPOnly, SameSite, 30-min timeout)

### 🛡️ Input Protection
- ✅ Username validation (3-30 chars, alphanumeric only)
- ✅ Password validation (8-128 chars, DoS prevention)
- ✅ SQL injection pattern blocking
- ✅ Regex-based input sanitization

### 📊 Audit & Logging
- ✅ HMAC-signed audit logs (tamper detection)
- ✅ Log integrity verification
- ✅ Real-time security event tracking
- ✅ Registration, login, lockout, password change logging

### 🎮 Three Interfaces
| Interface | Technology | Best For |
|-----------|-----------|----------|
| 💻 CLI | Python + Colorama | Terminal demos |
| 🖥️ GUI | CustomTkinter | Desktop presentations |
| 🌐 Web App | Flask + HTML/CSS | Browser demonstrations |

---

## 🏗️ Architecture

```
👤 User Input Layer
         │
         ▼
🔍 Input Validation Layer
    • Regex sanitization
    • Length limits
    • SQL block
         │
         ▼
🔐 Authentication Layer
    • Argon2id hashing
    • Salt generation
    • Pepper
    • TOTP 2FA verification
    • Account lockout
         │
         ▼
💾 Database Layer
    • SQLite
    • Password history
    • User profiles
         │
         ▼
📋 Audit Logging Layer
    • HMAC signatures
    • Integrity verification
    • Tamper detection
    • Event analytics
```

---

## 🔒 Security Analysis

### 🔐 Password Hashing Pipeline

```
🔑 Raw Password
    │
    ▼
┌─────────────┐
|  🧂 Pepper   |  ← Server-side secret (not in DB)
|  (HMAC)     |
└─────────────┘
    │
    ▼
┌─────────────┐
|    🧂 Salt   |  ← Unique per user (stored in DB)
|  (16 bytes) |
└─────────────┘
    │
    ▼
┌─────────────┐
|  🔐 Argon2id |  ← Memory-hard, 3 iterations, 64MB
|   v=19      |
└─────────────┘
    │
    ▼
🔒 Final Hash (stored in database)
```

### ⚔️ Attack Resistance Comparison

| Attack Type | ⚠️ SHA-256 | ✅ Argon2id + Salt + Pepper |
|------------|-----------|---------------------------|
| 🌈 Rainbow Table | ❌ Vulnerable | ✅ Resistant |
| 💥 Brute Force | ❌ Fast (500K+ hashes/sec) | ✅ Slow (2-5 hashes/sec) |
| 📖 Dictionary | ❌ Vulnerable | ✅ Resistant |
| ⏱️ Timing Attack | ❌ Leaks info | ✅ Constant-time |
| 🎮 GPU Cracking | ❌ Fast | ✅ Memory-hard |

---

## 📸 Screenshots

### 🌐 Web Application

🏠 **Home Dashboard**
```
+---------------------------------------------+
|  🔐 SecureHash          |  📊 Dashboard       |
|  Password Security      |  ----------------   |
|                         |                     |
|  🏠 Home                |  📝 Register        |
|  📝 Register            |  🔑 Login           |
|  🔑 Login               |  🔬 Hash Inspector  |
|  🔬 Hash Inspector      |  ⚔️ Attack Demos   |
|  ⚔️ Attack Demos        |  👥 Users           |
|  👥 Users               |  📋 Audit Logs      |
|  📋 Audit Logs          |                     |
|                         |  [6 Feature Cards]  |
+---------------------------------------------+
```

⚔️ **Attack Demonstrations**
```
+---------------------------------------------+
|  ⚔️ Attack Demonstrations                   |
|                                             |
|  🎯 Target Password: [password123          ]  |
|  💡 Try: password123, abc, admin, xyz9       |
|                                             |
|  [🌈 Rainbow Table] [⏱️ Timing] [💥 Brute]  |
|                                             |
|  +-------------------------------------+    |
|  |  ❌ CRACKED! Password = 'password123'|    |
|  |  📊 Attempts: 3 | ⏱️ Time: 0.0002s   |    |
|  |  💡 Use Argon2id + unique salt...    |    |
|  +-------------------------------------+    |
+---------------------------------------------+
```

### 💻 CLI Interface

```
$ python main.py

============================================================
    🔐 PASSWORD HASHING & VERIFICATION SYSTEM
============================================================

📋 MAIN MENU
----------------------------------------
  1. 📝 Register New User
  2. 🔑 Login User
  3. 🔒 Change Password
  4. 🎲 Generate Secure Password
  5. 👥 List All Users
  6. 📊 View Audit Logs
  7. ⚔️ Attack Demonstrations
  8. 🔬 Hash Inspector
  9. 🚪 Exit
----------------------------------------
Choose option (1-9): 7

⚔️ ATTACK DEMONSTRATIONS
These demos show WHY secure hashing matters!

Available demos:
  1. 🌈 Rainbow Table Attack
  2. ⏱️ Timing Attack
  3. 💥 Brute Force Speed Comparison
  4. 🎯 Run ALL demos

Choose demo (1/2/3/4): 4

[Running all 3 attacks with real measurements...]
```

---

## ⚙️ Installation

### 📋 Prerequisites
- 🐍 Python 3.8 or higher
- 📦 pip package manager

### 📥 Step 1: Clone Repository
```bash
git clone https://github.com/yourusername/SecureHash.git
cd SecureHash
```

### 🏗️ Step 2: Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scriptsctivate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 📦 Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### 🔐 Step 4: Configure Environment

Create a `.env` file in the project root:

```env
# Generate with: python -c "import secrets; print(secrets.token_hex(32))"
PASSWORD_PEPPER=your_64_character_hex_string_here

# Generate with: python -c "import secrets; print(secrets.token_hex(32))"
SESSION_SECRET_KEY=your_64_character_session_key_here

# Generate with: python -c "import secrets; print(secrets.token_hex(32))"
LOG_INTEGRITY_KEY=your_64_character_log_key_here

DATABASE_PATH=users.db
```

⚠️ **IMPORTANT:** Never commit `.env` to git! Add it to `.gitignore`.

### 🚀 Step 5: Run the Application

🌐 **Web Application (Recommended for demos):**
```bash
python app.py
# Open browser: http://127.0.0.1:5000
```

🖥️ **Desktop GUI:**
```bash
pip install customtkinter
python gui.py
```

💻 **Command Line:**
```bash
python main.py
```

---

## 🎮 Usage

### 🌐 Web Application

1. 📝 **Register** a new user with strong password
2. 📱 **Enable 2FA** (optional) - scan QR code with Google Authenticator
3. 🔑 **Login** with credentials (and 2FA code if enabled)
4. 🔬 **Hash Inspector** - compare SHA-256 vs Argon2id
5. ⚔️ **Attack Demos** - test password strength against real attacks
6. 👥 **Users** - view all registered accounts
7. 📋 **Audit Logs** - review security events

### ⚔️ Attack Demonstrations

| Demo | 🎯 Input | ✅ Expected Result | ⏱️ Time |
|------|---------|------------------|--------|
| 🌈 Rainbow Table | `password123` | ❌ CRACKED (dictionary) | < 1ms |
| 🌈 Rainbow Table | `abc` | ❌ CRACKED (brute force) | ~2s |
| 🌈 Rainbow Table | `HelloWorld` | ✅ SAFE (not cracked) | ~5s |
| ⏱️ Timing Attack | any | 📊 Shows microsecond difference | < 1s |
| 💥 Brute Force | any | 📊 Shows 500,000x speed difference | ~3s |

---

## ⚔️ Attack Demos

### 🌈 Rainbow Table Attack
Demonstrates vulnerability of SHA-256 without salt:
- 📖 Dictionary of 100+ common passwords
- 💥 Brute force up to 4 characters (a-z, 0-9)
- ⏱️ Real-time attempt counter and timing
- 💡 Shows why Argon2id + salt is essential

### ⏱️ Timing Attack
Demonstrates information leakage:
- ⚠️ Naive string comparison vs constant-time comparison
- 📊 Microsecond precision measurements
- 💡 Shows why hmac.compare_digest() is required

### 💥 Brute Force Comparison
Demonstrates speed difference:
- ⚠️ SHA-256: 500,000+ hashes/second (BAD for passwords)
- ✅ Argon2id: 2-5 hashes/second (GOOD for passwords)
- 📊 500,000x slower = brute force impractical

---

## 🔌 API Documentation

### 🔐 Authentication Endpoints

#### 📝 Register User
```
POST /register
Content-Type: application/x-www-form-urlencoded

username=john&password=SecurePass123!&enable_2fa=on
```

📤 Response: Redirects to login page with flash message

#### 🔑 Login User
```
POST /login
Content-Type: application/x-www-form-urlencoded

username=john&password=SecurePass123!&totp_code=123456
```

📤 Response: Redirects to home page with session cookie

### ⚔️ Attack API

#### 🎯 Run Attack
```
POST /api/attack
Content-Type: application/json

{
  "type": "rainbow",
  "password": "password123"
}
```

📤 Response:
```json
{
  "success": true,
  "found": true,
  "method": "Dictionary Lookup",
  "password": "password123",
  "target_hash": "5e884898da280471...",
  "attempts": 3,
  "time": 0.0002,
  "message": "CRACKED via Dictionary! Password = 'password123'",
  "protection": "Use Argon2id + unique salt per user..."
}
```

### 🛠️ Utility Endpoints

#### 📊 Check Password Strength
```
POST /api/check_strength
Content-Type: application/json

{"password": "MyPassword123!"}
```

#### 🎲 Generate Secure Password
```
GET /api/generate_password
```

---

## ✅ Security Checklist

| # | 🔒 Feature | ✅ Status | 📋 Standard |
|---|-----------|----------|------------|
| 1 | Argon2id hashing | ✅ Implemented | OWASP 2026 |
| 2 | Unique salt per user | ✅ Implemented | NIST SP 800-63B |
| 3 | Pepper (server secret) | ✅ Implemented | Defense in Depth |
| 4 | TOTP 2FA | ✅ Implemented | RFC 6238 |
| 5 | Account lockout | ✅ Implemented | OWASP |
| 6 | Rate limiting | ✅ Implemented | OWASP |
| 7 | CSRF protection | ✅ Implemented | OWASP |
| 8 | Input validation | ✅ Implemented | OWASP ASVS |
| 9 | Secure session cookies | ✅ Implemented | OWASP |
| 10 | Security headers | ✅ Implemented | OWASP |
| 11 | HMAC audit logs | ✅ Implemented | Integrity |
| 12 | Timing attack protection | ✅ Implemented | Constant-time |
| 13 | SQL injection prevention | ✅ Implemented | OWASP |
| 14 | XSS protection | ✅ Implemented | OWASP |
| 15 | Clickjacking protection | ✅ Implemented | OWASP |

---

## 📁 Project Structure

```
🔐 SecureHash/
|
|-- 🌐 app.py                  # Flask web application
|-- 💻 main.py                 # CLI application
|-- 🖥️ gui.py                  # Desktop GUI (CustomTkinter)
|-- ⚙️ config.py               # Configuration & environment
|-- 🔒 security.py             # Argon2id hashing & verification
|-- 🔑 auth.py                 # Authentication & validation
|-- 💾 database.py             # SQLite database operations
|-- 📋 audit.py                # HMAC-signed audit logging
|-- ⚔️ demo_attacks.py         # Attack demonstration engine
|-- 📦 requirements.txt        # Python dependencies
|-- 🔐 .env                    # Environment variables (not in git)
|
|-- 📁 templates/              # HTML templates
|   |-- 🏠 base.html
|   |-- 🏠 index.html
|   |-- 📝 register.html
|   |-- 🔑 login.html
|   |-- 🔬 hash_inspector.html
|   |-- ⚔️ attack_demos.html
|   |-- 👥 users.html
|   |-- 📋 audit_logs.html
|
|-- 📁 static/
|   |-- 📁 css/
|   |   |-- 🎨 style.css       # Dark cybersecurity theme
|
|-- 📁 tests/                  # Unit tests (optional)
|-- 📄 README.md               # This file
```

---

## 🛠️ Technologies

| 🛠️ Technology | 🎯 Purpose | 📦 Version |
|-----------|---------|---------|
| 🐍 Python | Core language | 3.8+ |
| 🌐 Flask | Web framework | 2.3+ |
| 🔒 Argon2-cffi | Password hashing | 23.1+ |
| 📱 PyOTP | TOTP 2FA | 2.9+ |
| 📊 QRCode | 2FA QR generation | 7.4+ |
| ⏱️ Flask-Limiter | Rate limiting | 3.5+ |
| 🛡️ Flask-WTF | CSRF protection | 1.1+ |
| 🖥️ CustomTkinter | Desktop GUI | 5.0+ |
| 🎨 Colorama | CLI colors | 0.4+ |

---

## 📄 Files Overview

### 🔐 Core Files

| 📄 File | 🎯 Purpose | ⭐ Key Features |
|---------|-----------|----------------|
| **app.py** | 🌐 Flask web server | Routes, API endpoints, rate limiting, CSRF protection |
| **main.py** | 💻 CLI application | Terminal menu, interactive prompts, color output |
| **gui.py** | 🖥️ Desktop GUI | CustomTkinter interface, real-time attack demos |
| **config.py** | ⚙️ Configuration | Environment variables, pepper, session keys |
| **security.py** | 🔒 Hashing engine | Argon2id, salt generation, pepper application |
| **auth.py** | 🔑 Authentication | Register, login, password change, validation |
| **database.py** | 💾 Data storage | SQLite, user profiles, password history |
| **audit.py** | 📋 Logging system | HMAC-signed logs, integrity verification |
| **demo_attacks.py** | ⚔️ Attack engine | Rainbow table, timing attack, brute force |

### 📄 Template Files

| 📄 File | 🎯 Purpose |
|---------|-----------|
| **base.html** | 🏠 Base layout with navigation |
| **index.html** | 🏠 Home dashboard with feature cards |
| **register.html** | 📝 User registration form |
| **login.html** | 🔑 Login form with 2FA field |
| **hash_inspector.html** | 🔬 Hash comparison tool |
| **attack_demos.html** | ⚔️ Live attack demonstrations |
| **users.html** | 👥 Registered users list |
| **audit_logs.html** | 📋 Security event logs |

### ⚙️ Configuration Files

| 📄 File | 🎯 Purpose |
|---------|-----------|
| **requirements.txt** | 📦 Python package dependencies |
| **.env** | 🔐 Environment variables (sensitive) |
| **.gitignore** | 🚫 Files excluded from git |

---

## 🎓 Educational Value

This project demonstrates:

1. ⚠️ **Why SHA-256 is bad for passwords** - Fast = brute force vulnerable
2. ✅ **Why Argon2id is good** - Memory-hard = GPU/ASIC resistant
3. 🌈 **Rainbow tables** - Pre-computed attacks on unsalted hashes
4. ⏱️ **Timing attacks** - Information leakage through response time
5. 🛡️ **Defense in depth** - Multiple security layers
6. 📱 **2FA importance** - Second factor prevents password theft
7. ⏱️ **Rate limiting** - Prevents automated attacks
8. 📋 **Audit logging** - Accountability and forensics

---

<div align="center">

## 🔐 SecureHash

**Developed for Information Assurance Course**

*Secure by Design. Trusted by Default.*

🔒 🛡️ 📱 ⏱️ 📋

</div>

---

## License

This project is licensed under the MIT License - see the LICENSE file for details.
