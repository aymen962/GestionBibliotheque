# ui/menubar.py — Top menu bar (Fichier / Affichage / Aide)

import tkinter as tk
from tkinter import messagebox
import webbrowser
import customtkinter as ctk
from ui._theme import *


def build_menubar(app, user, on_logout, on_refresh_all):
    # Shared style for all dropdown menus
    menu_style = dict(tearoff=0, bg=WHITE, fg=TEXT_DARK,
                      activebackground=PURPLE_PALE, activeforeground=PURPLE_DARK, relief="flat")

    menubar = tk.Menu(app, bg=PURPLE_DARK, fg=WHITE,
                      activebackground=PURPLE_MID, activeforeground=WHITE,
                      relief="flat", borderwidth=0)

    # ── Fichier ───────────────────────────────────────────────
    m = tk.Menu(menubar, **menu_style)
    m.add_command(label="🔃  Rafraîchir tout  (Ctrl+R)", command=on_refresh_all)
    m.add_separator()
    m.add_command(label="🚪  Déconnexion", command=on_logout)
    m.add_separator()
    m.add_command(label="❌  Quitter", command=app.quit)
    menubar.add_cascade(label="Fichier", menu=m)


    app.configure(menu=menubar)
    app.bind_all("<Control-r>", lambda e: on_refresh_all())
