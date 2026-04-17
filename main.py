import sys, os
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

from config import APP_TITLE, APP_MIN_WIDTH, APP_MIN_HEIGHT
from utils.db import get_connection
from ui.login import LoginWindow, ensure_users_table
from ui.menubar import build_menubar
from ui.tab_auteurs import AuteursTab
from ui.tab_livres import LivresTab
from ui.tab_membres import MembresTab
from ui.tab_emprunts import EmpruntsTab
from ui._theme import *

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")

TABS = [
    ("  Auteurs",  AuteursTab),
    ("  Livres",   LivresTab),
    ("  Membres",  MembresTab),
    ("  Emprunts", EmpruntsTab),
]


def check_db():
    try:
        get_connection().close()
        return True
    except ConnectionError as e:
        messagebox.showerror("Connexion impossible", str(e))
        return False


class App(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.minsize(APP_MIN_WIDTH, APP_MIN_HEIGHT)
        self.configure(fg_color=BG_PAGE)

        ico = os.path.join(BASE_DIR, "logo.ico")
        if os.path.exists(ico):
            self.iconbitmap(ico)

        self.user = {}
        self.tabs = []
        self.withdraw()
        self._show_login()

    # ── Login ─────────────────────────────────────────────────

    def _show_login(self):
        self.withdraw()
        LoginWindow(self, on_success=self._on_login)

    def _on_login(self, user):
        self.user = user
        self.deiconify()
        self._build_ui()
        
        w, h = APP_MIN_WIDTH, APP_MIN_HEIGHT
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    # ── UI Builder ────────────────────────────────────────────

    def _build_ui(self):
        for w in self.winfo_children():
            w.destroy()
        self.tabs.clear()
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._make_header()
        self._make_tabs()
        self._make_footer()
        build_menubar(app=self, user=self.user,
                      on_logout=self._logout,
                      on_refresh_all=self._refresh_all)

    # ── Header ────────────────────────────────────────────────

    def _make_header(self):
        h = ctk.CTkFrame(self, height=72, corner_radius=0, fg_color=WHITE)
        h.grid(row=0, column=0, sticky="ew")
        h.grid_propagate(False)

        try:
            img = Image.open(LOGO_PATH)
            s = min(img.size)
            w, ht = img.size
            img = img.crop(((w-s)//2, (ht-s)//2, (w+s)//2, (ht+s)//2))
            lbl = ctk.CTkLabel(h, image=ctk.CTkImage(img, size=(52,52)), text="")
            lbl.pack(side="left", padx=(16,10), pady=10)
        except Exception:
            box = ctk.CTkFrame(h, width=52, height=52, corner_radius=14, fg_color=PURPLE_PALE)
            box.pack(side="left", padx=(16,10), pady=10)
            box.pack_propagate(False)
            ctk.CTkLabel(box, text="📚", font=ctk.CTkFont(size=26)).place(relx=.5, rely=.5, anchor="center")

        # Title
        wrap = ctk.CTkFrame(h, fg_color="transparent")
        wrap.pack(side="left")
        ctk.CTkLabel(wrap, text="Gestion de Bibliothèque",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=17, weight="bold"),
            text_color=PURPLE_DARK).pack(anchor="w")
       

        # Bottom border
        ctk.CTkFrame(h, height=3, corner_radius=0, fg_color=PURPLE_PALE
            ).place(relx=0, rely=1.0, anchor="sw", relwidth=1.0)

        # User badge
        role = self.user.get("role", "user")
        is_admin = role == "admin"
        badge = ctk.CTkFrame(h, corner_radius=20,
            fg_color=PURPLE_PALE if is_admin else "#E8F7E0")
        badge.pack(side="right", padx=20, pady=20)
        ctk.CTkLabel(badge,
            text=f"  👤  {self.user.get('nom_affiche','')}  ·  {role.upper()}  ",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=11, weight="bold"),
            text_color=PURPLE_DARK if is_admin else "#2A6600").pack(pady=5, padx=4)

    # ── Tabs ──────────────────────────────────────────────────

    def _make_tabs(self):
        self.tabview = ctk.CTkTabview(self,
            corner_radius=16, fg_color=WHITE, border_width=2, border_color=BORDER,
            segmented_button_fg_color="#DDD5F5",
            segmented_button_selected_color=PURPLE_DARK,
            segmented_button_selected_hover_color=PURPLE_MID,
            segmented_button_unselected_color="#DDD5F5",
            segmented_button_unselected_hover_color=PURPLE_PALE,
            text_color=PURPLE_DARK,
        )
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=18, pady=(14,8))

        # Bigger tab buttons
        try:
            self.tabview._segmented_button.configure(
                font=ctk.CTkFont(family=FONT_FALLBACK, size=13, weight="bold"),
                height=42, corner_radius=21,
                fg_color="#DDD5F5",
                selected_color=PURPLE_DARK, selected_hover_color=PURPLE_MID,
                unselected_color="#DDD5F5", unselected_hover_color="#C8BAF0",
                text_color=WHITE, dynamic_resizing=True,
            )
        except Exception:
            pass

        # Add tab pages
        for label, TabClass in TABS:
            self.tabview.add(label)
            frame = self.tabview.tab(label)
            frame.grid_rowconfigure(0, weight=1)
            frame.grid_columnconfigure(0, weight=1)
            tab = TabClass(frame)
            tab.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
            self.tabs.append(tab)

        # Selected tab = white text, others = dark text
        def fix_colors(*_):
            try:
                active = self.tabview.get()
                for lbl, btn in self.tabview._segmented_button._buttons_dict.items():
                    btn.configure(text_color=WHITE if lbl == active else PURPLE_DARK)
            except Exception:
                pass

        fix_colors()
        self.tabview.configure(command=fix_colors)

    
    # ── Actions ───────────────────────────────────────────────

    def _refresh_all(self):
        for tab in self.tabs:
            try: tab.load_data()
            except Exception: pass

    def _logout(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vous déconnecter ?"):
            self.configure(menu="")
            for w in self.winfo_children():
                w.destroy()
            self.tabs.clear()
            self._show_login()


if __name__ == "__main__":
    if not check_db():
        sys.exit(1)
    ensure_users_table()
    App().mainloop()
