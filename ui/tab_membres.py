# ui/tab_membres.py

from tkinter import messagebox
import customtkinter as ctk
from ui.base_tab import BaseTab
from ui._theme import *
from database.membres import get_all_membres, create_membre, update_membre, delete_membre, get_stats_membres
from utils.validators import is_empty, validate_email, validate_date


class MembresTab(BaseTab):
    COLUMNS     = {"id": "ID", "nom": "Nom", "prenom": "Prénom", "email": "Email", "telephone": "Téléphone", "inscription": "Date inscription", "actif": "Actif"}
    COL_WIDTHS  = {"id": 50, "nom": 130, "prenom": 130, "email": 200, "telephone": 120, "inscription": 120, "actif": 60}
    EXPORT_NAME = "membres"

    def load_data(self):
        try:
            rows = [(r["id_membre"], r["nom"], r["prenom"], r["email"],
                     r.get("telephone") or "", r.get("date_inscription") or "",
                     "Oui" if r["actif"] else "Non")
                    for r in (get_all_membres() or [])]
            self._populate_tree(rows)
            stats = get_stats_membres()
            self.lbl_stats.configure(
    text="  |  ".join(f"{k}: {v}" for k, v in stats.items()),
    font=ctk.CTkFont(family=FONT_FALLBACK, size=14, weight="bold")
)
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def _open_add_dialog(self):          self._membre_dialog("➕  Ajouter un membre")
    def _open_edit_dialog(self, values): self._membre_dialog("✏️  Modifier le membre", values)

    def _membre_dialog(self, title, values=None):
        dlg, c = self._make_dialog(title, width=460, height=520)

        e_nom    = self._field(c, "Nom *",     0, values[1] if values else "")
        e_prenom = self._field(c, "Prénom *",  2, values[2] if values else "")
        e_email  = self._field(c, "Email *",   4, values[3] if values else "")
        e_tel    = self._field(c, "Téléphone", 6, values[4] if values else "")
        e_date   = self._field(c, "Date inscription (AAAA-MM-JJ) *", 8,
                               values[5] if values else "", "2024-01-01")

        actif_var = ctk.BooleanVar(value=True)
        if values:
            actif_var.set(values[6] == "Oui")
            ctk.CTkCheckBox(c, text="Membre actif", variable=actif_var,
                font=ctk.CTkFont(family=FONT_FALLBACK, size=12), text_color=TEXT_MID,
                fg_color=PURPLE_MID, hover_color=PURPLE_LIGHT, checkmark_color=WHITE,
                border_color=PURPLE_BORDER, corner_radius=6,
            ).grid(row=10, column=0, sticky="w", padx=20, pady=(12,0))

        def save():
            nom, prenom = e_nom.get().strip(), e_prenom.get().strip()
            email, tel  = e_email.get().strip(), e_tel.get().strip()
            date        = e_date.get().strip()
            if is_empty(nom) or is_empty(prenom):
                messagebox.showwarning("Champs requis", "Nom et Prénom obligatoires.", parent=dlg); return
            if not validate_email(email):
                messagebox.showwarning("Email invalide", "Format email incorrect.", parent=dlg); return
            if not validate_date(date) or is_empty(date):
                messagebox.showwarning("Date invalide", "Date au format AAAA-MM-JJ requise.", parent=dlg); return
            try:
                if values: update_membre(int(values[0]), nom, prenom, email, tel or None, int(actif_var.get()))
                else:      create_membre(nom, prenom, email, tel or None, date)
                dlg.destroy(); self.load_data()
            except Exception as e:
                messagebox.showerror("Erreur", str(e), parent=dlg)

        ctk.CTkButton(c, text="💾  Enregistrer", height=44, corner_radius=22,
            fg_color=PURPLE_MID, hover_color=PURPLE_DARK, text_color=WHITE,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=13, weight="bold"),
            command=save).grid(row=11, column=0, pady=20, padx=20, sticky="ew")

    def _delete_selected(self):
        values = self._get_selected_values()
        if not values: return
        if not messagebox.askyesno("Confirmer", f"Supprimer le membre « {values[2]} {values[1]} » ?"): return
        try:
            delete_membre(int(values[0])); self.load_data()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
