# ui/login.py — Login window

import hashlib, os, sys
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
from ui._theme import *
from utils.db import execute_query

BASE_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")


def ensure_users_table():
    """Create the users table and add default accounts if missing."""
    try:
        execute_query("""
            CREATE TABLE IF NOT EXISTS Utilisateurs (
                id_user       INT AUTO_INCREMENT PRIMARY KEY,
                username      VARCHAR(50)  NOT NULL UNIQUE,
                password_hash VARCHAR(64)  NOT NULL,
                role          ENUM('admin','user') NOT NULL DEFAULT 'user',
                nom_affiche   VARCHAR(100)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        execute_query("""
            INSERT IGNORE INTO Utilisateurs (username, password_hash, role, nom_affiche) VALUES
            ('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin', 'Administrateur'),
            ('user',  '12dea96fec20593566ab75692c9949596833adc9cb60f0bdea37d435b7d85cfd', 'user',  'Utilisateur')
        """)
    except Exception:
        pass


def authenticate(username, password):
    h = hashlib.sha256(password.encode()).hexdigest()
    return execute_query(
        "SELECT * FROM Utilisateurs WHERE username=%s AND password_hash=%s",
        (username, h), fetch="one")


class LoginWindow(ctk.CTkToplevel):

    def __init__(self, parent, on_success):
        super().__init__(parent)
        self.on_success = on_success
        self.title("Connexion")
        self.resizable(False, False)
        self.grab_set()
        self.configure(fg_color=BG_PAGE)
        self.protocol("WM_DELETE_WINDOW", lambda: sys.exit(0))
        self._build_ui()
        # Center on screen
        self.update_idletasks()
        w, h = 420, 540
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _build_ui(self):
        # ── Top banner with logo ──────────────────────────────
        top = ctk.CTkFrame(self, corner_radius=0, fg_color=PURPLE_DARK, height=155)
        top.pack(fill="x")
        top.pack_propagate(False)
        try:
            img = Image.open(LOGO_PATH)
            s = min(img.size); w, h = img.size
            img = img.crop(((w-s)//2, (h-s)//2, (w+s)//2, (h+s)//2))
            ctk.CTkLabel(top, image=ctk.CTkImage(img, size=(80, 80)), text="").pack(pady=(16, 2))
        except Exception:
            ctk.CTkLabel(top, text="📚", font=ctk.CTkFont(size=48)).pack(pady=(18, 2))
        ctk.CTkLabel(top, text="Biblio Manager",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=15, weight="bold"),
            text_color=WHITE).pack()

        # ── White card ────────────────────────────────────────
        card = ctk.CTkFrame(self, corner_radius=24, fg_color=WHITE,
                            border_width=2, border_color=BORDER)
        card.pack(fill="both", expand=True, padx=24, pady=16)

        ctk.CTkLabel(card, text="Bon retour ! 👋",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=20, weight="bold"),
            text_color=PURPLE_DARK).pack(pady=(14, 2))
       

        # Helper: label + entry
        def labeled_entry(label_text, placeholder, show=""):
            ctk.CTkLabel(card, text=label_text, anchor="w",
                font=ctk.CTkFont(family=FONT_FALLBACK, size=12, weight="bold"),
                text_color=TEXT_MID).pack(fill="x", padx=24)
            e = ctk.CTkEntry(card, placeholder_text=placeholder, show=show,
                height=42, corner_radius=12, fg_color=BG_PAGE,
                border_color=PURPLE_BORDER, border_width=2, text_color=TEXT_DARK,
                placeholder_text_color=TEXT_LIGHT,
                font=ctk.CTkFont(family=FONT_FALLBACK, size=13))
            e.pack(fill="x", padx=24, pady=(4, 10))
            return e

        self.entry_user = labeled_entry("Nom d'utilisateur", "")
        self.entry_pass = labeled_entry("Mot de passe", "", show="•")

        # Show password checkbox
        self.show_pass = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(card, text="Afficher le mot de passe", variable=self.show_pass,
            command=lambda: self.entry_pass.configure(show="" if self.show_pass.get() else "•"),
            font=ctk.CTkFont(family=FONT_FALLBACK, size=11), text_color=TEXT_MID,
            fg_color=PURPLE_MID, hover_color=PURPLE_LIGHT, checkmark_color=WHITE,
            border_color=PURPLE_BORDER, corner_radius=6,
        ).pack(anchor="w", padx=24, pady=(0, 10))

        # Login button
        self.btn_login = ctk.CTkButton(card, text="SE CONNECTER",
            height=46, corner_radius=24,
            fg_color=PURPLE_MID, hover_color=PURPLE_DARK, text_color=WHITE,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=14, weight="bold"),
            command=self._login)
        self.btn_login.pack(fill="x", padx=24, pady=(20, 0))


        # Error label (hidden by default, takes no space when empty)
        self.lbl_error = ctk.CTkLabel(card, text="",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=11, weight="bold"),
            text_color=RED)
        self.lbl_error.pack(pady=(6, 0))


        # Keyboard shortcuts
        self.entry_user.bind("<Return>", lambda e: self.entry_pass.focus())
        self.entry_pass.bind("<Return>", lambda e: self._login())
        self.entry_user.focus()

    def _login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get()
        if not username or not password:
            self.lbl_error.configure(text="⚠  Veuillez remplir tous les champs.")
            return
        self.btn_login.configure(state="disabled", text="Connexion…")
        self.update()
        try:
            user = authenticate(username, password)
        except Exception as e:
            self.lbl_error.configure(text=f"Erreur BDD : {e}")
            self.btn_login.configure(state="normal", text="SE CONNECTER")
            return
        if user:
            self.destroy()
            self.on_success(user)
        else:
            self.lbl_error.configure(text="  Identifiants incorrects.")
            self.btn_login.configure(state="normal", text="SE CONNECTER")
            self.entry_pass.delete(0, "end")