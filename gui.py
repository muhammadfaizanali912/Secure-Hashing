"""
SecureHash GUI — Professional Cyber Security Edition
FontAwesome icons version (requires FontAwesome font installed)
Information Assurance Project
"""
import customtkinter as ctk
import time
import itertools
import hmac
import hashlib

from security import hash_password, verify_password, sha256_insecure, apply_pepper, generate_secure_password
from auth import register_user, authenticate_user, check_password_strength
from database import Database
from audit import audit_logger

# ===== PROFESSIONAL THEME =====
ctk.set_appearance_mode("Dark")

# Professional color palette
COLOR_BG = "#0f1117"
COLOR_PANEL = "#1a1d26"
COLOR_PANEL_HOVER = "#232838"
COLOR_PRIMARY = "#3b82f6"
COLOR_PRIMARY_HOVER = "#2563eb"
COLOR_SUCCESS = "#22c55e"
COLOR_WARNING = "#f59e0b"
COLOR_DANGER = "#ef4444"
COLOR_INFO = "#06b6d4"
COLOR_TEXT = "#f1f5f9"
COLOR_TEXT_MUTED = "#64748b"
COLOR_BORDER = "#2d3748"
COLOR_CARD = "#1e2330"
COLOR_INPUT = "#161922"


class SecureHashApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SecureHash v2.0 | Password Hashing & Verification System")
        self.geometry("1400x850")
        self.minsize(1200, 750)
        self.configure(fg_color=COLOR_BG)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.db = Database()
        self._current_page = None
        self._build_sidebar()
        self._build_content_area()
        self.show_home()

    # ===== SIDEBAR =====
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self, width=280, corner_radius=0,
            fg_color=COLOR_PANEL,
            border_width=0
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(1, weight=1)

        accent = ctk.CTkFrame(self.sidebar, height=3, fg_color=COLOR_PRIMARY, corner_radius=0)
        accent.grid(row=0, column=0, sticky="ew")

        self.sidebar_scroll = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=COLOR_BORDER,
            scrollbar_button_hover_color=COLOR_PRIMARY,
            width=260
        )
        self.sidebar_scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        self.sidebar_scroll.grid_columnconfigure(0, weight=1)

        # Logo
        logo_frame = ctk.CTkFrame(self.sidebar_scroll, fg_color="transparent", height=120)
        logo_frame.grid(row=0, column=0, padx=10, pady=(25, 5), sticky="ew")
        logo_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            logo_frame, text="SecureHash",
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=COLOR_PRIMARY
        ).grid(row=0, column=0)

        ctk.CTkLabel(
            logo_frame, text="Password Hashing & Verification",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=COLOR_TEXT_MUTED
        ).grid(row=1, column=0, pady=(4, 0))

        ctk.CTkLabel(
            logo_frame, text="Argon2id + Salt + Pepper + 2FA",
            font=ctk.CTkFont(family="Segoe UI", size=9),
            text_color=COLOR_TEXT_MUTED
        ).grid(row=2, column=0, pady=(2, 15))

        div = ctk.CTkFrame(self.sidebar_scroll, height=1, fg_color=COLOR_BORDER, corner_radius=0)
        div.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 15))

        # Menu with FontAwesome icons
        self.menu_buttons = {}
        menu_items = [
            ("🏠", "Dashboard", "System overview & status", self.show_home),
            ("📝", "Register", "Create new secure account", self.show_register),
            ("🔑", "Login", "Authenticate with credentials", self.show_login),
            ("🔍", "Hash Inspector", "View hashing pipeline", self.show_hash_inspector),
            ("⚔️", "Attack Demos", "Penetration test simulations", self.show_attack_demos),
            ("👥", "Users", "Registered accounts directory", self.show_users),
            ("📋", "Audit Logs", "Security monitoring & events", self.show_audit_logs),
        ]

        for idx, (icon, title, desc, command) in enumerate(menu_items, start=2):
            btn_frame = ctk.CTkFrame(self.sidebar_scroll, fg_color="transparent", height=64)
            btn_frame.grid(row=idx, column=0, padx=8, pady=3, sticky="ew")
            btn_frame.grid_columnconfigure(1, weight=1)
            btn_frame.bind("<Button-1>", lambda e, cmd=command, name=title: self._on_menu_click(cmd, name))

            icon_lbl = ctk.CTkLabel(
                btn_frame, text=icon,
                font=ctk.CTkFont(family="FontAwesome", size=16),
                text_color=COLOR_TEXT_MUTED, width=30
            )
            icon_lbl.grid(row=0, column=0, rowspan=2, padx=(15, 8), pady=10, sticky="w")
            icon_lbl.bind("<Button-1>", lambda e, cmd=command, name=title: self._on_menu_click(cmd, name))

            lbl = ctk.CTkLabel(
                btn_frame, text=title,
                font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
                text_color=COLOR_TEXT, anchor="w"
            )
            lbl.grid(row=0, column=1, padx=2, pady=(10, 0), sticky="w")
            lbl.bind("<Button-1>", lambda e, cmd=command, name=title: self._on_menu_click(cmd, name))

            sub = ctk.CTkLabel(
                btn_frame, text=desc,
                font=ctk.CTkFont(family="Segoe UI", size=9),
                text_color=COLOR_TEXT_MUTED, anchor="w"
            )
            sub.grid(row=1, column=1, padx=2, pady=(0, 10), sticky="w")
            sub.bind("<Button-1>", lambda e, cmd=command, name=title: self._on_menu_click(cmd, name))

            for widget in [btn_frame, icon_lbl, lbl, sub]:
                widget.bind("<Enter>", lambda e, f=btn_frame, i=icon_lbl, t=title: (
                    f.configure(fg_color=COLOR_PANEL_HOVER),
                    i.configure(text_color=COLOR_PRIMARY) if t != self._current_page else None
                ))
                widget.bind("<Leave>", lambda e, f=btn_frame, i=icon_lbl, n=title: (
                    f.configure(fg_color=COLOR_PANEL_HOVER if n == self._current_page else "transparent"),
                    i.configure(text_color=COLOR_PRIMARY if n == self._current_page else COLOR_TEXT_MUTED)
                ))

            self.menu_buttons[title] = (btn_frame, icon_lbl)

        # Status
        status_frame = ctk.CTkFrame(self.sidebar_scroll, fg_color=COLOR_CARD, corner_radius=10, height=100)
        status_frame.grid(row=9, column=0, padx=10, pady=(15, 10), sticky="ew")
        status_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            status_frame, text="SYSTEM STATUS",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color=COLOR_SUCCESS
        ).grid(row=0, column=0, pady=(14, 6))

        ctk.CTkLabel(
            status_frame, text="Secure  |  Encrypted  |  Active",
            font=ctk.CTkFont(family="Segoe UI", size=9),
            text_color=COLOR_TEXT_MUTED
        ).grid(row=1, column=0, pady=(0, 4))

        ctk.CTkLabel(
            status_frame, text="OWASP Compliant  |  NIST SP 800-63B",
            font=ctk.CTkFont(family="Segoe UI", size=8),
            text_color=COLOR_TEXT_MUTED
        ).grid(row=2, column=0, pady=(0, 14))

        exit_btn = ctk.CTkButton(
            self.sidebar_scroll, text="Exit Application",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color=COLOR_DANGER, hover_color="#dc2626",
            height=44, corner_radius=8,
            command=self.destroy
        )
        exit_btn.grid(row=10, column=0, padx=10, pady=(5, 20), sticky="ew")

        # Sidebar Up/Down buttons
        scroll_btn_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", width=40)
        scroll_btn_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
        scroll_btn_frame.grid_columnconfigure((0, 1), weight=1)

        up_btn = ctk.CTkButton(
            scroll_btn_frame, text="⬆️  Up",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            height=32,
            fg_color=COLOR_CARD,
            hover_color=COLOR_PRIMARY,
            text_color=COLOR_TEXT,
            corner_radius=6,
            command=lambda: self.sidebar_scroll._parent_canvas.yview_scroll(-3, "units")
        )
        up_btn.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        down_btn = ctk.CTkButton(
            scroll_btn_frame, text="⬇️  Down",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            height=32,
            fg_color=COLOR_CARD,
            hover_color=COLOR_PRIMARY,
            text_color=COLOR_TEXT,
            corner_radius=6,
            command=lambda: self.sidebar_scroll._parent_canvas.yview_scroll(3, "units")
        )
        down_btn.grid(row=0, column=1, padx=(4, 0), sticky="ew")

    def _on_menu_click(self, command, name):
        self._current_page = name
        for btn_name, (btn_frame, icon_lbl) in self.menu_buttons.items():
            is_active = btn_name == name
            btn_frame.configure(fg_color=COLOR_PANEL_HOVER if is_active else "transparent")
            icon_lbl.configure(text_color=COLOR_PRIMARY if is_active else COLOR_TEXT_MUTED)
        command()

    def _build_content_area(self):
        self.content = ctk.CTkFrame(
            self, corner_radius=0,
            fg_color=COLOR_BG,
            border_width=0
        )
        self.content.grid(row=0, column=1, padx=0, pady=0, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def _create_header(self, title, subtitle=""):
        header = ctk.CTkFrame(self.content, fg_color="transparent", height=90)
        header.grid(row=0, column=0, padx=40, pady=(35, 5), sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        accent = ctk.CTkFrame(header, height=2, fg_color=COLOR_PRIMARY, corner_radius=0)
        accent.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        ctk.CTkLabel(
            header, text=title,
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color=COLOR_TEXT
        ).grid(row=1, column=0, sticky="w")

        if subtitle:
            ctk.CTkLabel(
                header, text=subtitle,
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=COLOR_TEXT_MUTED
            ).grid(row=2, column=0, sticky="w", pady=(6, 0))

        return header

    def _create_scrollable_content(self):
        container = ctk.CTkFrame(self.content, fg_color="transparent")
        container.grid(row=1, column=0, padx=40, pady=20, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        scroll_frame = ctk.CTkScrollableFrame(
            container,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=COLOR_BORDER,
            scrollbar_button_hover_color=COLOR_PRIMARY,
        )
        scroll_frame.grid(row=0, column=0, sticky="nsew")

        btn_frame = ctk.CTkFrame(container, fg_color="transparent", width=40)
        btn_frame.grid(row=0, column=1, padx=(8, 0), sticky="ns")
        btn_frame.grid_rowconfigure(0, weight=1)
        btn_frame.grid_rowconfigure(1, weight=0)
        btn_frame.grid_rowconfigure(2, weight=1)

        up_btn = ctk.CTkButton(
            btn_frame, text="⬆️",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            width=32, height=32,
            fg_color=COLOR_CARD,
            hover_color=COLOR_PRIMARY,
            text_color=COLOR_TEXT,
            corner_radius=6,
            command=lambda: scroll_frame._parent_canvas.yview_scroll(-5, "units")
        )
        up_btn.grid(row=1, column=0, pady=(0, 4))

        down_btn = ctk.CTkButton(
            btn_frame, text="⬇️",
            font=ctk.CTkFont(family="Segoe UI", size=14),
            width=32, height=32,
            fg_color=COLOR_CARD,
            hover_color=COLOR_PRIMARY,
            text_color=COLOR_TEXT,
            corner_radius=6,
            command=lambda: scroll_frame._parent_canvas.yview_scroll(5, "units")
        )
        down_btn.grid(row=2, column=0, pady=(4, 0))

        return scroll_frame

    # ===== HOME =====
    def show_home(self):
        self._clear_content()
        self._create_header("Dashboard", "Password Hashing and Verification System ")

        stats_frame = ctk.CTkFrame(self.content, fg_color="transparent", height=80)
        stats_frame.grid(row=1, column=0, padx=40, pady=(20, 25), sticky="ew")
        stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        stats = [
            ("🔒", "Argon2id", "Memory-Hard KDF", COLOR_PRIMARY),
            ("🧂", "Salt + Pepper", "Unique + Global Secret", COLOR_INFO),
            ("🔑", "2FA / TOTP", "Time-based OTP", COLOR_SUCCESS),
            ("⏱️", "Rate Limiting", "Account Lockout", COLOR_WARNING),
        ]

        for idx, (icon, title, status, color) in enumerate(stats):
            card = ctk.CTkFrame(stats_frame, corner_radius=12, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
            card.grid(row=0, column=idx, padx=8, pady=5, sticky="nsew")

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.pack(pady=14, padx=16)

            ctk.CTkLabel(inner, text=icon, font=ctk.CTkFont(family="FontAwesome", size=20), text_color=color).pack()
            ctk.CTkLabel(inner, text=title, font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), text_color=color).pack(pady=(6, 2))
            ctk.CTkLabel(inner, text=status, font=ctk.CTkFont(family="Segoe UI", size=9), text_color=COLOR_TEXT_MUTED).pack()

        cards_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        cards_frame.grid(row=2, column=0, padx=40, pady=10, sticky="nsew")
        cards_frame.grid_columnconfigure((0, 1, 2), weight=1)
        cards_frame.grid_rowconfigure((0, 1), weight=1)

        features = [
            ("👤", "Register", "Create accounts with Argon2id hashing and real-time strength meter", COLOR_SUCCESS),
            ("🔒", "Login", "Secure authentication with account lockout and 2FA verification", COLOR_PRIMARY),
            ("🔍", "Hash Inspector", "Step-by-step visualization of the hashing pipeline", COLOR_INFO),
            ("💥", "Attack Demos", "Educational rainbow table, timing, and brute-force simulations", COLOR_DANGER),
            ("👥", "User Directory", "View all registered accounts with 2FA and lockout status", COLOR_WARNING),
            ("📋", "Audit Logs", "HMAC-signed tamper-proof security event monitoring", COLOR_TEXT_MUTED),
        ]

        for idx, (icon, title, desc, color) in enumerate(features):
            row, col = divmod(idx, 3)
            card = ctk.CTkFrame(cards_frame, corner_radius=14, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)

            top_accent = ctk.CTkFrame(card, height=3, fg_color=color, corner_radius=0)
            top_accent.grid(row=0, column=0, sticky="ew")

            inner = ctk.CTkFrame(card, fg_color="transparent")
            inner.grid(row=1, column=0, pady=(20, 18), padx=20)

            ctk.CTkLabel(inner, text=icon, font=ctk.CTkFont(family="FontAwesome", size=28), text_color=color).pack()
            ctk.CTkLabel(inner, text=title, font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"), text_color=color).pack(pady=(10, 6))
            ctk.CTkLabel(inner, text=desc, font=ctk.CTkFont(family="Segoe UI", size=10), wraplength=260, text_color=COLOR_TEXT_MUTED).pack()

    # ===== REGISTER =====
    def show_register(self):
        self._clear_content()
        self._create_header("User Registration", "Create new secure account with Argon2id hashing")

        scroll = self._create_scrollable_content()

        form = ctk.CTkFrame(scroll, corner_radius=14, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
        form.pack(fill="x", padx=0, pady=10)
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form, text="Username", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_PRIMARY).grid(row=0, column=0, padx=28, pady=22, sticky="w")
        self.reg_user = ctk.CTkEntry(form, placeholder_text="Enter username", width=400, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_INPUT, border_color=COLOR_BORDER, corner_radius=8)
        self.reg_user.grid(row=0, column=1, padx=14, pady=22, sticky="w")

        ctk.CTkLabel(form, text="Password", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_PRIMARY).grid(row=1, column=0, padx=28, pady=22, sticky="w")
        self.reg_pass = ctk.CTkEntry(form, placeholder_text="Enter password", show="*", width=400, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_INPUT, border_color=COLOR_BORDER, corner_radius=8)
        self.reg_pass.grid(row=1, column=1, padx=14, pady=22, sticky="w")

        gen_btn = ctk.CTkButton(form, text="Generate", width=130, height=40, font=ctk.CTkFont(family="Segoe UI", size=11), fg_color=COLOR_INFO, hover_color="#0891b2", text_color="white", corner_radius=8, command=self._generate_reg_password)
        gen_btn.grid(row=1, column=2, padx=14, pady=22)

        ctk.CTkLabel(form, text="Strength", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_PRIMARY).grid(row=2, column=0, padx=28, pady=10, sticky="w")
        self.strength_bar = ctk.CTkProgressBar(form, width=400, height=10, corner_radius=5, fg_color=COLOR_INPUT, progress_color=COLOR_DANGER)
        self.strength_bar.grid(row=2, column=1, padx=14, pady=10, sticky="w")
        self.strength_bar.set(0)

        self.strength_lbl = ctk.CTkLabel(form, text="Weak", font=ctk.CTkFont(family="Segoe UI", size=11), text_color=COLOR_DANGER)
        self.strength_lbl.grid(row=3, column=1, padx=14, pady=(0, 20), sticky="w")

        self.reg_pass.bind("<KeyRelease>", lambda e: self._update_strength())

        self.reg_2fa = ctk.CTkCheckBox(form, text="  Enable Two-Factor Authentication (TOTP)", font=ctk.CTkFont(family="Segoe UI", size=11), text_color=COLOR_TEXT, fg_color=COLOR_SUCCESS, hover_color=COLOR_SUCCESS, border_color=COLOR_BORDER)
        self.reg_2fa.grid(row=4, column=1, padx=14, pady=20, sticky="w")

        ctk.CTkButton(form, text="Register Account", width=260, height=48, font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"), fg_color=COLOR_SUCCESS, hover_color="#16a34a", text_color="white", corner_radius=8, command=self._do_register).grid(row=5, column=1, padx=14, pady=28, sticky="w")

        self.reg_result = ctk.CTkLabel(form, text="", font=ctk.CTkFont(family="Segoe UI", size=12), wraplength=700)
        self.reg_result.grid(row=6, column=1, padx=14, pady=20, sticky="w")

    def _update_strength(self):
        pwd = self.reg_pass.get()
        if not pwd:
            self.strength_bar.set(0)
            self.strength_lbl.configure(text="Weak", text_color=COLOR_DANGER)
            self.strength_bar.configure(progress_color=COLOR_DANGER)
            return

        is_valid, msg, score = check_password_strength(pwd)
        self.strength_bar.set(score / 5)

        colors = [COLOR_DANGER, COLOR_WARNING, "#eab308", COLOR_SUCCESS, "#15803d"]
        labels = ["Very Weak", "Weak", "Fair", "Strong", "Very Strong"]
        self.strength_lbl.configure(text=labels[score - 1] + " (" + str(score) + "/5)", text_color=colors[score - 1])
        self.strength_bar.configure(progress_color=colors[score - 1])

    def _generate_reg_password(self):
        pwd = generate_secure_password(16)
        self.reg_pass.delete(0, "end")
        self.reg_pass.insert(0, pwd)
        self._update_strength()

    def _do_register(self):
        username = self.reg_user.get().strip()
        password = self.reg_pass.get()
        enable_2fa = self.reg_2fa.get()

        if not username or not password:
            self.reg_result.configure(text="Please fill all fields", text_color=COLOR_DANGER)
            return

        result = register_user(username, password, enable_2fa)

        if result["success"]:
            msg = "Account created successfully | Score: " + str(result.get("password_score", 0)) + "/5"

            # FIX: Show 2FA secret and QR code info in GUI
            if enable_2fa and result.get("totp_secret"):
                msg = msg + "\n\n2FA Secret Key: " + str(result["totp_secret"])
                msg = msg + "\n\nEnter this key in Google Authenticator/Authy"

                # If QR code bytes available, save to file and notify
                if result.get("qr_code"):
                    try:
                        import os
                        qr_dir = os.path.join("static", "qrcodes")
                        os.makedirs(qr_dir, exist_ok=True)
                        qr_path = os.path.join(qr_dir, "qrcode_" + username + ".png")
                        with open(qr_path, "wb") as f:
                            f.write(result["qr_code"])
                        msg = msg + "\n\nQR Code saved to: " + qr_path
                    except Exception as e:
                        msg = msg + "\n\nQR Code save failed: " + str(e)

            self.reg_result.configure(text=msg, text_color=COLOR_SUCCESS)
            self.reg_user.delete(0, "end")
            self.reg_pass.delete(0, "end")
            self.strength_bar.set(0)
            self.strength_lbl.configure(text="Weak", text_color=COLOR_DANGER)
        else:
            self.reg_result.configure(text=str(result["message"]), text_color=COLOR_DANGER)

    # ===== LOGIN =====
    def show_login(self):
        self._clear_content()
        self._create_header("User Login", "Authenticate with credentials and 2FA verification")

        scroll = self._create_scrollable_content()

        form = ctk.CTkFrame(scroll, corner_radius=14, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
        form.pack(fill="x", padx=0, pady=10)
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form, text="Username", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_PRIMARY).grid(row=0, column=0, padx=28, pady=22, sticky="w")
        self.login_user = ctk.CTkEntry(form, placeholder_text="Enter username", width=400, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_INPUT, border_color=COLOR_BORDER, corner_radius=8)
        self.login_user.grid(row=0, column=1, padx=14, pady=22, sticky="w")

        ctk.CTkLabel(form, text="Password", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_PRIMARY).grid(row=1, column=0, padx=28, pady=22, sticky="w")
        self.login_pass = ctk.CTkEntry(form, placeholder_text="Enter password", show="*", width=400, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_INPUT, border_color=COLOR_BORDER, corner_radius=8)
        self.login_pass.grid(row=1, column=1, padx=14, pady=22, sticky="w")

        # ===== 2FA CODE BOX ADDED HERE =====
        ctk.CTkLabel(form, text="2FA Code", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_PRIMARY).grid(row=2, column=0, padx=28, pady=22, sticky="w")
        self.login_2fa = ctk.CTkEntry(
            form, 
            placeholder_text="Enter 6-digit TOTP code (if enabled)", 
            width=400, 
            height=44, 
            font=ctk.CTkFont(family="Segoe UI", size=12), 
            fg_color=COLOR_INPUT, 
            border_color=COLOR_BORDER, 
            corner_radius=8
        )
        self.login_2fa.grid(row=2, column=1, padx=14, pady=22, sticky="w")
        # ===================================

        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.grid(row=3, column=1, padx=14, pady=14, sticky="w")

        ctk.CTkButton(btn_frame, text="Login", width=150, height=44, font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"), fg_color=COLOR_SUCCESS, hover_color="#16a34a", text_color="white", corner_radius=8, command=self._do_login).grid(row=0, column=0, padx=(0, 16))
        ctk.CTkButton(btn_frame, text="Unlock Account", width=150, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_WARNING, hover_color="#d97706", text_color="white", corner_radius=8, command=self._do_unlock).grid(row=0, column=1, padx=5)

        self.login_result = ctk.CTkLabel(form, text="", font=ctk.CTkFont(family="Segoe UI", size=12), wraplength=700)
        self.login_result.grid(row=4, column=1, padx=14, pady=20, sticky="w")

    def _do_login(self):
        username = self.login_user.get().strip()
        password = self.login_pass.get()
        totp_code = self.login_2fa.get().strip()

        if not username or not password:
            self.login_result.configure(text="Please fill all fields", text_color=COLOR_DANGER)
            return

        # Pass 2FA code to backend if user entered one
        if totp_code:
            result = authenticate_user(username, password, totp_code=totp_code)
        else:
            result = authenticate_user(username, password)

        if result["success"]:
            self.login_result.configure(text="Login successful\nWelcome, " + str(result["username"]) + "!", text_color=COLOR_SUCCESS)
            self.login_2fa.delete(0, "end")
        else:
            self.login_result.configure(text=str(result["message"]), text_color=COLOR_DANGER)

    def _do_unlock(self):
        username = self.login_user.get().strip()
        if not username:
            self.login_result.configure(text="Enter username to unlock", text_color=COLOR_DANGER)
            return

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET failed_attempts=0, locked_until=NULL WHERE username=?", (username,))
        conn.commit()
        conn.close()

        self.login_result.configure(text="Account '" + username + "' unlocked successfully", text_color=COLOR_WARNING)

    # ===== HASH INSPECTOR =====
    def show_hash_inspector(self):
        self._clear_content()
        self._create_header("Hash Inspector", "Step-by-step hashing pipeline visualization")

        scroll = self._create_scrollable_content()

        frame = ctk.CTkFrame(scroll, corner_radius=14, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
        frame.pack(fill="x", padx=0, pady=10)
        frame.grid_columnconfigure(0, weight=1)

        input_frame = ctk.CTkFrame(frame, fg_color="transparent")
        input_frame.grid(row=0, column=0, padx=24, pady=20, sticky="ew")

        ctk.CTkLabel(input_frame, text="Password", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_PRIMARY).grid(row=0, column=0, padx=10)
        self.hash_input = ctk.CTkEntry(input_frame, placeholder_text="Enter password to analyze", width=440, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_INPUT, border_color=COLOR_BORDER, corner_radius=8)
        self.hash_input.grid(row=0, column=1, padx=10)

        ctk.CTkButton(input_frame, text="Analyze", width=140, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_HOVER, text_color="white", corner_radius=8, command=self._do_hash_analysis).grid(row=0, column=2, padx=10)

        self.hash_output = ctk.CTkTextbox(frame, width=950, height=500, font=ctk.CTkFont(family="Consolas", size=12), fg_color=COLOR_BG, border_color=COLOR_BORDER, text_color=COLOR_TEXT, corner_radius=8)
        self.hash_output.grid(row=1, column=0, padx=24, pady=20, sticky="nsew")
        self.hash_output.insert("0.0", ">>> Enter a password and click Analyze to view the hashing pipeline...\n")
        self.hash_output.configure(state="disabled")

    def _do_hash_analysis(self):
        password = self.hash_input.get()
        if not password:
            return

        self.hash_output.configure(state="normal")
        self.hash_output.delete("0.0", "end")

        self.hash_output.insert("end", ">>> [ RAW PASSWORD ]\n" + password + "\n\n")

        peppered = apply_pepper(password)
        self.hash_output.insert("end", ">>> [ AFTER PEPPER APPLICATION ]\n" + peppered + "\n\n")

        argon_hash = hash_password(password)
        self.hash_output.insert("end", ">>> [ ARGON2id HASH (SECURE) ]\n" + argon_hash + "\n\n")

        sha_hash = sha256_insecure(password)
        self.hash_output.insert("end", ">>> [ SHA-256 HASH (INSECURE) ]\n" + sha_hash + "\n\n")

        correct = "VERIFIED" if verify_password(argon_hash, password) else "FAILED"
        wrong = "VERIFIED" if verify_password(argon_hash, password + "wrong") else "REJECTED"
        self.hash_output.insert("end", ">>> [ VERIFICATION TESTS ]\n")
        self.hash_output.insert("end", "    Correct Password: " + correct + "\n")
        self.hash_output.insert("end", "    Wrong Password:   " + wrong + "\n")

        self.hash_output.configure(state="disabled")

    # ===== ATTACK DEMOS =====
    def show_attack_demos(self):
        self._clear_content()
        self._create_header("Attack Demonstrations", "Educational penetration tests — why SHA-256 fails for passwords")

        scroll = self._create_scrollable_content()

        frame = ctk.CTkFrame(scroll, corner_radius=14, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
        frame.pack(fill="x", padx=0, pady=10)
        frame.grid_columnconfigure(0, weight=1)

        warning = ctk.CTkFrame(frame, fg_color="#2a1515", corner_radius=8, border_width=1, border_color=COLOR_DANGER)
        warning.grid(row=0, column=0, padx=24, pady=(20, 14), sticky="ew")
        ctk.CTkLabel(warning, text="WARNING: These are EDUCATIONAL demonstrations only. Never use on real systems without authorization.",
                    font=ctk.CTkFont(family="Segoe UI", size=10), text_color=COLOR_DANGER).pack(pady=14)

        input_frame = ctk.CTkFrame(frame, fg_color="transparent")
        input_frame.grid(row=1, column=0, padx=24, pady=14, sticky="ew")

        ctk.CTkLabel(input_frame, text="Target Password", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=COLOR_DANGER).grid(row=0, column=0, padx=10)
        self.attack_input = ctk.CTkEntry(input_frame, placeholder_text="Enter password to crack", width=400, height=44, font=ctk.CTkFont(family="Segoe UI", size=12), fg_color=COLOR_INPUT, border_color=COLOR_DANGER, corner_radius=8)
        self.attack_input.grid(row=0, column=1, padx=10)
        ctk.CTkLabel(input_frame, text="(We hash it, then attempt to crack the hash)", font=ctk.CTkFont(family="Segoe UI", size=10), text_color=COLOR_TEXT_MUTED).grid(row=1, column=1, padx=10, pady=(4, 0), sticky="w")

        btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
        btn_frame.grid(row=2, column=0, padx=24, pady=20)

        ctk.CTkButton(btn_frame, text="Rainbow Table", width=190, height=48, font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"), fg_color=COLOR_DANGER, hover_color="#dc2626", text_color="white", corner_radius=8, command=self._run_rainbow).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btn_frame, text="Timing Attack", width=190, height=48, font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"), fg_color=COLOR_WARNING, hover_color="#d97706", text_color="white", corner_radius=8, command=self._run_timing).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btn_frame, text="Brute Force", width=190, height=48, font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"), fg_color=COLOR_INFO, hover_color="#0891b2", text_color="white", corner_radius=8, command=self._run_brute).grid(row=0, column=2, padx=10)

        self.attack_output = ctk.CTkTextbox(frame, width=950, height=440, font=ctk.CTkFont(family="Consolas", size=12), fg_color=COLOR_BG, border_color=COLOR_BORDER, text_color=COLOR_TEXT, corner_radius=8)
        self.attack_output.grid(row=3, column=0, padx=24, pady=20, sticky="nsew")
        self.attack_output.insert("0.0", ">>> Enter a target password above, then select an attack vector...\n")
        self.attack_output.configure(state="disabled")

    def _run_rainbow(self):
        password = self.attack_input.get()
        if not password:
            password = "password123"

        target_hash = sha256_insecure(password)

        self.attack_output.configure(state="normal")
        self.attack_output.delete("0.0", "end")

        self.attack_output.insert("end", ">>> [ RAINBOW TABLE + DICTIONARY ATTACK ]\n")
        self.attack_output.insert("end", "=" * 60 + "\n\n")
        self.attack_output.insert("end", "[ TARGET ] Password: " + password + "\n")
        self.attack_output.insert("end", "[ HASH ]   SHA-256:  " + target_hash + "\n\n")

        dictionary = [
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
            "computer", "internet", "website", "online", "web", "server", "database"
        ]

        self.attack_output.insert("end", "[ DICTIONARY ] Size: " + str(len(dictionary)) + " passwords\n")
        self.attack_output.insert("end", "[ STATUS ]     Searching...\n\n")
        self.attack_output.update()

        found = False
        start_time = time.time()
        attempts = 0

        for common in dictionary:
            attempts += 1
            if sha256_insecure(common) == target_hash:
                elapsed = time.time() - start_time
                self.attack_output.insert("end", ">>> [ CRACKED! ] Password = '" + common + "'\n")
                self.attack_output.insert("end", "    Attempts: " + str(attempts) + "\n")
                self.attack_output.insert("end", "    Time:     " + str(round(elapsed, 4)) + " seconds\n\n")
                found = True
                break

        if not found:
            elapsed = time.time() - start_time
            self.attack_output.insert("end", "[ FAILED ] Not found in dictionary\n")
            self.attack_output.insert("end", "    Attempts: " + str(attempts) + "\n")
            self.attack_output.insert("end", "    Time:     " + str(round(elapsed, 4)) + " seconds\n\n")

            self.attack_output.insert("end", ">>> [ BRUTE FORCE ] Trying 1-4 characters...\n")
            self.attack_output.update()

            chars = "abcdefghijklmnopqrstuvwxyz0123456789"
            bf_start = time.time()
            bf_attempts = 0
            bf_found = False

            for length in range(1, 5):
                for combo in itertools.product(chars, repeat=length):
                    bf_attempts += 1
                    guess = "".join(combo)
                    if sha256_insecure(guess) == target_hash:
                        bf_elapsed = time.time() - bf_start
                        self.attack_output.insert("end", ">>> [ BRUTE FORCED! ] Password = '" + guess + "'\n")
                        self.attack_output.insert("end", "    Attempts: " + str(bf_attempts) + "\n")
                        self.attack_output.insert("end", "    Time:     " + str(round(bf_elapsed, 4)) + " seconds\n\n")
                        bf_found = True
                        break
                if bf_found:
                    break

            if not bf_found:
                bf_elapsed = time.time() - bf_start
                self.attack_output.insert("end", "[ FAILED ] Brute force exhausted (1-4 chars)\n")
                self.attack_output.insert("end", "    Attempts: " + str(bf_attempts) + "\n")
                self.attack_output.insert("end", "    Time:     " + str(round(bf_elapsed, 4)) + " seconds\n\n")

        self.attack_output.insert("end", "=" * 60 + "\n")
        self.attack_output.insert("end", ">>> [ PROTECTION ] Argon2id + unique salt\n")
        self.attack_output.insert("end", "    Same password = Different hash every time\n")
        self.attack_output.insert("end", "    Rainbow tables + brute force become USELESS\n")
        self.attack_output.configure(state="disabled")

    def _run_timing(self):
        self.attack_output.configure(state="normal")
        self.attack_output.delete("0.0", "end")

        self.attack_output.insert("end", ">>> [ TIMING ATTACK MEASUREMENT ]\n")
        self.attack_output.insert("end", "=" * 60 + "\n\n")

        password = "testpassword123"
        correct_hash = sha256_insecure(password)
        wrong_hash = sha256_insecure(password + "wrong")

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

        self.attack_output.insert("end", ">>> [ NAIVE == COMPARISON ] (INSECURE)\n")
        self.attack_output.insert("end", "    Correct password: " + str(round(naive_correct, 2)) + " us\n")
        self.attack_output.insert("end", "    Wrong password:   " + str(round(naive_wrong, 2)) + " us\n")
        self.attack_output.insert("end", "    Difference:       " + str(round(abs(naive_correct - naive_wrong), 2)) + " us\n\n")

        self.attack_output.insert("end", ">>> [ HMAC.COMPARE_DIGEST ] (SECURE)\n")
        self.attack_output.insert("end", "    Correct password: " + str(round(secure_correct, 2)) + " us\n")
        self.attack_output.insert("end", "    Wrong password:   " + str(round(secure_wrong, 2)) + " us\n")
        self.attack_output.insert("end", "    Difference:       " + str(round(abs(secure_correct - secure_wrong), 2)) + " us\n\n")

        self.attack_output.insert("end", ">>> [ CONCLUSION ] hmac.compare_digest() prevents timing side-channel leaks\n")
        self.attack_output.configure(state="disabled")

    def _run_brute(self):
        self.attack_output.configure(state="normal")
        self.attack_output.delete("0.0", "end")

        self.attack_output.insert("end", ">>> [ BRUTE FORCE SPEED COMPARISON ]\n")
        self.attack_output.insert("end", "=" * 60 + "\n\n")

        password = "testpass"

        sha_count = 50000
        start = time.perf_counter()
        for _ in range(sha_count):
            sha256_insecure(password)
        sha_time = time.perf_counter() - start
        sha_rate = round(sha_count / sha_time, 0)

        self.attack_output.insert("end", ">>> [ SHA-256 ] (Fast — BAD for passwords)\n")
        self.attack_output.insert("end", "    " + str(sha_count) + " hashes in " + str(round(sha_time, 2)) + "s\n")
        self.attack_output.insert("end", "    Rate: " + str(sha_rate) + " hashes/second\n\n")

        argon_count = 5
        start = time.perf_counter()
        for _ in range(argon_count):
            hash_password(password)
        argon_time = time.perf_counter() - start
        argon_rate = round(argon_count / argon_time, 2) if argon_time > 0 else 0

        self.attack_output.insert("end", ">>> [ Argon2id ] (Slow — GOOD for passwords)\n")
        self.attack_output.insert("end", "    " + str(argon_count) + " hashes in " + str(round(argon_time, 2)) + "s\n")
        self.attack_output.insert("end", "    Rate: " + str(argon_rate) + " hashes/second\n")

        if argon_rate > 0 and sha_rate > 0:
            ratio = round(sha_rate / argon_rate, 0)
            self.attack_output.insert("end", "    " + str(ratio) + "x SLOWER than SHA-256\n\n")
        else:
            self.attack_output.insert("end", "    MUCH SLOWER than SHA-256\n\n")

        self.attack_output.insert("end", ">>> [ SUMMARY ]\n")
        self.attack_output.insert("end", "    SHA-256:  Designed for SPEED (file integrity)\n")
        self.attack_output.insert("end", "    Argon2id: Designed for SLOWNESS (passwords)\n")
        self.attack_output.insert("end", "    Slow = Attackers can try fewer passwords\n")
        self.attack_output.configure(state="disabled")

    # ===== USERS =====
    def show_users(self):
        self._clear_content()
        self._create_header("Registered Users", "All accounts in the system")

        scroll = self._create_scrollable_content()

        frame = ctk.CTkFrame(scroll, corner_radius=14, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
        frame.pack(fill="x", padx=0, pady=10)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkButton(frame, text="Refresh", width=120, font=ctk.CTkFont(family="Segoe UI", size=11), fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_HOVER, text_color="white", corner_radius=8, command=self._load_users).grid(row=0, column=0, padx=24, pady=14, sticky="w")

        self.users_text = ctk.CTkTextbox(frame, width=950, height=540, font=ctk.CTkFont(family="Consolas", size=12), fg_color=COLOR_BG, border_color=COLOR_BORDER, text_color=COLOR_TEXT, corner_radius=8)
        self.users_text.grid(row=1, column=0, padx=24, pady=14, sticky="nsew")

        self._load_users()

    def _load_users(self):
        self.users_text.configure(state="normal")
        self.users_text.delete("0.0", "end")

        users = self.db.list_users()
        if not users:
            self.users_text.insert("end", ">>> No users registered yet.\n")
        else:
            self.users_text.insert("end", "USERNAME".ljust(22) + "2FA".ljust(16) + "CREATED".ljust(25) + "STATUS".ljust(15) + "\n")
            self.users_text.insert("end", "-" * 82 + "\n")
            for user in users:
                # FIX: Handle both tuple and dict formats from database
                if isinstance(user, (list, tuple)):
                    username = str(user[0]) if len(user) > 0 else "N/A"
                    created = str(user[1]) if len(user) > 1 else "N/A"
                    # For tuple format, we need to get full user data for 2FA status
                    user_data = self.db.get_user(username)
                    has_2fa = "Enabled" if user_data and user_data.get("totp_secret") else "Disabled"
                    is_locked = (user_data.get("locked_until") or 0) > time.time() if user_data else False
                    status = "Locked" if is_locked else "Active"
                else:
                    username = str(user.get("username", "N/A"))
                    has_2fa = "Enabled" if user.get("totp_secret") else "Disabled"
                    created = str(user.get("created_at", "N/A"))
                    status = "Active" if not user.get("locked_until") else "Locked"

                self.users_text.insert("end", username.ljust(22) + has_2fa.ljust(16) + created.ljust(25) + status.ljust(15) + "\n")

        self.users_text.configure(state="disabled")

    # ===== AUDIT LOGS =====
    def show_audit_logs(self):
        self._clear_content()
        self._create_header("Security Audit Logs", "HMAC-signed tamper-proof monitoring")

        scroll = self._create_scrollable_content()

        frame = ctk.CTkFrame(scroll, corner_radius=14, fg_color=COLOR_CARD, border_width=1, border_color=COLOR_BORDER)
        frame.pack(fill="x", padx=0, pady=10)
        frame.grid_columnconfigure(0, weight=1)

        self.stats_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.stats_frame.grid(row=0, column=0, padx=24, pady=14, sticky="w")

        ctk.CTkButton(frame, text="Refresh", width=120, font=ctk.CTkFont(family="Segoe UI", size=11), fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_HOVER, text_color="white", corner_radius=8, command=self._load_logs).grid(row=1, column=0, padx=24, pady=8, sticky="w")

        self.logs_text = ctk.CTkTextbox(frame, width=950, height=520, font=ctk.CTkFont(family="Consolas", size=11), fg_color=COLOR_BG, border_color=COLOR_BORDER, text_color=COLOR_TEXT, corner_radius=8)
        self.logs_text.grid(row=2, column=0, padx=24, pady=14, sticky="nsew")

        self._load_logs()

    def _load_logs(self):
        self.logs_text.configure(state="normal")
        self.logs_text.delete("0.0", "end")

        logs = audit_logger.get_logs(100)
        if not logs:
            self.logs_text.insert("end", ">>> No audit events recorded yet.\n")
        else:
            success = sum(1 for l in logs if "SUCCESS" in l)
            failure = sum(1 for l in logs if "FAILURE" in l)

            for widget in self.stats_frame.winfo_children():
                widget.destroy()

            ctk.CTkLabel(self.stats_frame, text="Total: " + str(len(logs)) + "  |  Success: " + str(success) + "  |  Failure: " + str(failure),
                        font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"), text_color=COLOR_SUCCESS).grid(row=0, column=0)

            for log in logs:
                self.logs_text.insert("end", log)

        self.logs_text.configure(state="disabled")


if __name__ == "__main__":
    app = SecureHashApp()
    app.mainloop()