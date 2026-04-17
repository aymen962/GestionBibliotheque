# ui/tab_livres.py

from tkinter import messagebox
import customtkinter as ctk
from ui.base_tab import BaseTab
from ui._theme import *
from database.livres import get_all_livres, create_livre, update_livre, delete_livre, get_stats_livres
from database.auteurs import get_auteurs_dropdown
from utils.validators import is_empty, validate_isbn, validate_year, validate_positive_int


class LivresTab(BaseTab):
    COLUMNS     = {"id": "ID", "titre": "Titre", "isbn": "ISBN", "annee": "Année", "genre": "Genre", "auteur": "Auteur", "total": "Total", "dispo": "Disponibles"}
    COL_WIDTHS  = {"id": 50, "titre": 200, "isbn": 140, "annee": 70, "genre": 130, "auteur": 160, "total": 70, "dispo": 90}
    EXPORT_NAME = "livres"

    def load_data(self):
        try:
            rows = [(r["id_livre"], r["titre"], r["isbn"],
                     r.get("annee_publication") or "", r.get("genre") or "",
                     r.get("auteur") or "", r["exemplaires_total"], r["exemplaires_disponibles"])
                    for r in (get_all_livres() or [])]
            self._populate_tree(rows)
            stats = get_stats_livres()
            self.lbl_stats.configure(
    text="  |  ".join(f"{k}: {v}" for k, v in stats.items()),
    font=ctk.CTkFont(family=FONT_FALLBACK, size=14, weight="bold")
)
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def _open_add_dialog(self):          self._livre_dialog("➕  Ajouter un livre")
    def _open_edit_dialog(self, values): self._livre_dialog("✏️  Modifier le livre", values)

    def _livre_dialog(self, title, values=None):
        dlg, c = self._make_dialog(title, width=480, height=600)

        e_titre = self._field(c, "Titre *",            0, values[1] if values else "")
        e_isbn  = self._field(c, "ISBN *",             2, values[2] if values else "")
        e_annee = self._field(c, "Année publication",  4, values[3] if values else "", "2024")
        e_genre = self._field(c, "Genre",              6, values[4] if values else "")
        e_exem  = self._field(c, "Nbre exemplaires *", 8, values[6] if values else "1")

        # Auteur dropdown
        ctk.CTkLabel(c, text="Auteur", anchor="w",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=12, weight="bold"),
            text_color=TEXT_MID).grid(row=10, column=0, sticky="w", padx=20, pady=(10,0))

        auteurs       = get_auteurs_dropdown()
        auteur_labels = [f"{a[0]} — {a[1]}" for a in auteurs]
        auteur_ids    = [a[0] for a in auteurs]

        combo = ctk.CTkComboBox(c, values=auteur_labels, width=300, state="readonly",
            height=40, corner_radius=RADIUS_SM, fg_color=WHITE,
            border_color=PURPLE_BORDER, border_width=2, text_color=TEXT_DARK,
            button_color=PURPLE_MID, button_hover_color=PURPLE_DARK,
            dropdown_fg_color=WHITE, dropdown_text_color=TEXT_DARK,
            dropdown_hover_color=PURPLE_PALE,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=12))
        combo.grid(row=11, column=0, sticky="ew", padx=20, pady=(4,0))
        if values and auteur_labels:
            for i, lbl in enumerate(auteur_labels):
                if str(values[5]) in lbl: combo.set(auteur_labels[i]); break

        def save():
            titre, isbn  = e_titre.get().strip(), e_isbn.get().strip()
            annee, genre = e_annee.get().strip(), e_genre.get().strip()
            exem         = e_exem.get().strip()
            if is_empty(titre):
                messagebox.showwarning("Champ requis", "Le titre est obligatoire.", parent=dlg); return
            if not validate_isbn(isbn):
                messagebox.showwarning("ISBN invalide", "ISBN entre 8 et 20 caractères.", parent=dlg); return
            if annee and not validate_year(annee):
                messagebox.showwarning("Année invalide", "Entrez une année valide.", parent=dlg); return
            if not validate_positive_int(exem):
                messagebox.showwarning("Exemplaires invalides", "Nombre entier positif requis.", parent=dlg); return
            sel = combo.get()
            id_auteur = auteur_ids[auteur_labels.index(sel)] if sel and " — " in sel else None
            try:
                if values: update_livre(int(values[0]), titre, isbn, int(annee) if annee else None, genre, id_auteur, int(exem))
                else:      create_livre(titre, isbn, int(annee) if annee else None, genre, id_auteur, int(exem))
                dlg.destroy(); self.load_data()
            except Exception as e:
                messagebox.showerror("Erreur", str(e), parent=dlg)

        ctk.CTkButton(c, text="💾  Enregistrer", height=44, corner_radius=22,
            fg_color=PURPLE_MID, hover_color=PURPLE_DARK, text_color=WHITE,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=13, weight="bold"),
            command=save).grid(row=12, column=0, pady=20, padx=20, sticky="ew")

    def _delete_selected(self):
        values = self._get_selected_values()
        if not values: return
        if not messagebox.askyesno("Confirmer", f"Supprimer le livre « {values[1]} » ?"): return
        try:
            delete_livre(int(values[0])); self.load_data()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
