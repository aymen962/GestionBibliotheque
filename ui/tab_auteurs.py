# ui/tab_auteurs.py

from tkinter import messagebox
import customtkinter as ctk
from ui.base_tab import BaseTab
from ui._theme import *
from database.auteurs import get_all_auteurs, create_auteur, update_auteur, delete_auteur, get_stats_auteurs
from utils.validators import is_empty, validate_date


class AuteursTab(BaseTab):
    COLUMNS     = {"id": "ID", "nom": "Nom", "prenom": "Prénom", "nationalite": "Nationalité", "naissance": "Date naissance"}
    COL_WIDTHS  = {"id": 50, "nom": 150, "prenom": 150, "nationalite": 150, "naissance": 130}
    EXPORT_NAME = "auteurs"

    def load_data(self):
        try:
            rows = [(r["id_auteur"], r["nom"], r["prenom"],
                     r.get("nationalite") or "", r.get("date_naissance") or "")
                    for r in (get_all_auteurs() or [])]
            self._populate_tree(rows)
            stats = get_stats_auteurs()
            self.lbl_stats.configure(
    text="  |  ".join(f"{k}: {v}" for k, v in stats.items()),
    font=ctk.CTkFont(size=14, weight="bold")
) 
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def _open_add_dialog(self):          self._auteur_dialog("➕  Ajouter un auteur")
    def _open_edit_dialog(self, values): self._auteur_dialog("✏️  Modifier l'auteur", values)

    def _auteur_dialog(self, title, values=None):
        dlg, c = self._make_dialog(title, width=460, height=440)

        e_nom   = self._field(c, "Nom *",     0, values[1] if values else "")
        e_prenom= self._field(c, "Prénom *",  2, values[2] if values else "")
        e_nat   = self._field(c, "Nationalité", 4, values[3] if values else "")
        e_naiss = self._field(c, "Date naissance (AAAA-MM-JJ)", 6,
                              values[4] if values else "", placeholder="1902-02-26")

        def save():
            nom, prenom = e_nom.get().strip(), e_prenom.get().strip()
            nat, naiss  = e_nat.get().strip(), e_naiss.get().strip()
            if is_empty(nom) or is_empty(prenom):
                messagebox.showwarning("Champs requis", "Nom et Prénom sont obligatoires.", parent=dlg); return
            if naiss and not validate_date(naiss):
                messagebox.showwarning("Format invalide", "Date au format AAAA-MM-JJ.", parent=dlg); return
            try:
                if values: update_auteur(int(values[0]), nom, prenom, nat, naiss or None)
                else:      create_auteur(nom, prenom, nat, naiss or None)
                dlg.destroy(); self.load_data()
            except Exception as e:
                messagebox.showerror("Erreur", str(e), parent=dlg)

        ctk.CTkButton(c, text=" Enregistrer", height=44, corner_radius=22,
            fg_color=PURPLE_MID, hover_color=PURPLE_DARK, text_color=WHITE,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=13, weight="bold"),
            command=save).grid(row=8, column=0, pady=20, padx=24, sticky="ew")

    def _delete_selected(self):
        values = self._get_selected_values()
        if not values: return
        if not messagebox.askyesno("Confirmer", f"Supprimer l'auteur « {values[2]} {values[1]} » ?"): return
        try:
            delete_auteur(int(values[0])); self.load_data()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
