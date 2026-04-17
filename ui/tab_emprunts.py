# ui/tab_emprunts.py

from datetime import date, timedelta
from tkinter import messagebox
import customtkinter as ctk
from ui.base_tab import BaseTab
from ui._theme import *
from database.emprunts import get_all_emprunts, create_emprunt, update_emprunt, delete_emprunt, retourner_livre, get_stats_emprunts
from database.membres import get_membres_dropdown
from database.livres import get_livres_disponibles_dropdown, get_all_livres
from utils.validators import validate_date, is_empty


class EmpruntsTab(BaseTab):
    COLUMNS     = {"id": "ID", "membre": "Membre", "livre": "Livre", "emprunt": "Date emprunt", "retour_prevu": "Retour prévu", "retour_eff": "Retour effectif", "statut": "Statut"}
    COL_WIDTHS  = {"id": 50, "membre": 160, "livre": 220, "emprunt": 110, "retour_prevu": 110, "retour_eff": 110, "statut": 100}
    EXPORT_NAME = "emprunts"

    def __init__(self, parent):
        super().__init__(parent)
        # Add the "Retour livre" button next to the other toolbar buttons
        self.btn_retour = ctk.CTkButton(self.btn_refresh.master, text="↩️  Retour livre",
            width=130, height=BTN_HEIGHT, corner_radius=BTN_HEIGHT//2,
            fg_color=PURPLE_PALE, hover_color=PURPLE_BORDER, text_color=PURPLE_DARK,
            border_width=2, border_color=PURPLE_BORDER,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=12, weight="bold"),
            command=self._return_book)
        self.btn_retour.pack(side="left", padx=(8,0))

    def load_data(self):
        try:
            rows = [(r["id_emprunt"], r.get("membre") or "", r.get("livre") or "",
                     r.get("date_emprunt") or "", r.get("date_retour_prevue") or "",
                     r.get("date_retour_effective") or "", r.get("statut") or "")
                    for r in (get_all_emprunts() or [])]
            self._populate_tree(rows)
            self._color_statuts()
            stats = get_stats_emprunts()
            self.lbl_stats.configure(
    text="  |  ".join(f"{k}: {v}" for k, v in stats.items()),
    font=ctk.CTkFont(family=FONT_FALLBACK, size=14, weight="bold")
)
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def _color_statuts(self):
        """Color each row based on loan status."""
        for iid in self.tree.get_children():
            statut = self.tree.item(iid, "values")[6]
            tag = {"En retard": "retard", "Retourné": "retourne"}.get(statut, "encours")
            self.tree.item(iid, tags=(tag,))
        self.tree.tag_configure("retard",   background=RED_PALE,    foreground="#CC0000")
        self.tree.tag_configure("retourne", background=GREEN_PALE,  foreground="#2A6600")
        self.tree.tag_configure("encours",  background=ORANGE_PALE, foreground="#7A4400")

    def _open_add_dialog(self):          self._emprunt_dialog("➕  Nouvel emprunt")
    def _open_edit_dialog(self, values): self._emprunt_dialog("✏️  Modifier l'emprunt", values)

    def _make_combo(self, parent, row, label, items):
        """Helper: creates a labeled readonly combobox. Returns (combo, labels_list, ids_list)."""
        ctk.CTkLabel(parent, text=label, anchor="w",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=12, weight="bold"),
            text_color=TEXT_MID).grid(row=row, column=0, sticky="w", padx=20, pady=(14,0))
        labels = [f"{i[0]} — {i[1]}" for i in items]
        ids    = [i[0] for i in items]
        combo  = ctk.CTkComboBox(parent, values=labels, width=300, state="readonly",
            height=40, corner_radius=RADIUS_SM, fg_color=WHITE,
            border_color=PURPLE_BORDER, border_width=2, text_color=TEXT_DARK,
            button_color=PURPLE_MID, button_hover_color=PURPLE_DARK,
            dropdown_fg_color=WHITE, dropdown_text_color=TEXT_DARK,
            dropdown_hover_color=PURPLE_PALE,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=12))
        combo.grid(row=row+1, column=0, sticky="ew", padx=20, pady=(4,0))
        return combo, labels, ids

    def _emprunt_dialog(self, title, values=None):
        dlg, c = self._make_dialog(title, width=480, height=580)

        # Membre dropdown
        combo_m, m_labels, m_ids = self._make_combo(c, 0, "Membre *", get_membres_dropdown())
        if values:
            for i, lbl in enumerate(m_labels):
                if str(values[1]) in lbl: combo_m.set(m_labels[i]); break

        # Livre dropdown (all livres when editing, only available when adding)
        livres = [(r["id_livre"], f"{r['titre']} ({r['isbn']})") for r in (get_all_livres() or [])] if values else get_livres_disponibles_dropdown()
        combo_l, l_labels, l_ids = self._make_combo(c, 2, "Livre *", livres)
        if values:
            for i, lbl in enumerate(l_labels):
                if str(values[2]) in lbl: combo_l.set(l_labels[i]); break

        # Date fields
        today  = date.today().isoformat()
        defaut = (date.today() + timedelta(days=14)).isoformat()
        e_emprunt = self._field(c, "Date emprunt *",       4, values[3] if values else today)
        e_retour  = self._field(c, "Date retour prévue *", 6, values[4] if values else defaut)

        # Statut (only shown when editing)
        statut_var = ctk.StringVar(value="En cours")
        if values:
            statut_var.set(values[6])
            ctk.CTkLabel(c, text="Statut", anchor="w",
                font=ctk.CTkFont(family=FONT_FALLBACK, size=12, weight="bold"),
                text_color=TEXT_MID).grid(row=8, column=0, sticky="w", padx=20, pady=(12,0))
            ctk.CTkComboBox(c, variable=statut_var, values=["En cours", "Retourné", "En retard"],
                width=300, state="readonly", height=40, corner_radius=RADIUS_SM, fg_color=WHITE,
                border_color=PURPLE_BORDER, border_width=2, text_color=TEXT_DARK,
                button_color=PURPLE_MID, button_hover_color=PURPLE_DARK,
                dropdown_fg_color=WHITE, dropdown_text_color=TEXT_DARK,
                dropdown_hover_color=PURPLE_PALE,
                font=ctk.CTkFont(family=FONT_FALLBACK, size=12),
            ).grid(row=9, column=0, sticky="ew", padx=20, pady=(4,0))

        def save():
            d_emp, d_ret = e_emprunt.get().strip(), e_retour.get().strip()
            sel_m, sel_l = combo_m.get(), combo_l.get()
            if not validate_date(d_emp) or is_empty(d_emp):
                messagebox.showwarning("Date invalide", "Date emprunt requise (AAAA-MM-JJ).", parent=dlg); return
            if not validate_date(d_ret) or is_empty(d_ret):
                messagebox.showwarning("Date invalide", "Date retour prévue requise (AAAA-MM-JJ).", parent=dlg); return
            if not sel_m or " — " not in sel_m:
                messagebox.showwarning("Membre requis", "Sélectionnez un membre.", parent=dlg); return
            if not sel_l or " — " not in sel_l:
                messagebox.showwarning("Livre requis", "Sélectionnez un livre.", parent=dlg); return
            id_m = m_ids[m_labels.index(sel_m)]
            id_l = l_ids[l_labels.index(sel_l)]
            try:
                if values: update_emprunt(int(values[0]), id_m, id_l, d_emp, d_ret, statut_var.get())
                else:      create_emprunt(id_m, id_l, d_emp, d_ret)
                dlg.destroy(); self.load_data()
            except Exception as e:
                messagebox.showerror("Erreur", str(e), parent=dlg)

        ctk.CTkButton(c, text="💾  Enregistrer", height=44, corner_radius=22,
            fg_color=PURPLE_MID, hover_color=PURPLE_DARK, text_color=WHITE,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=13, weight="bold"),
            command=save).grid(row=10, column=0, pady=20, padx=20, sticky="ew")

    def _return_book(self):
        values = self._get_selected_values()
        if not values: return
        if values[6] == "Retourné":
            messagebox.showinfo("Info", "Ce livre a déjà été retourné."); return
        today = date.today().isoformat()
        if not messagebox.askyesno("Confirmer le retour",
                f"Enregistrer le retour du livre\n« {values[2]} »\nle {today} ?"): return
        try:
            retourner_livre(int(values[0]), today); self.load_data()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))

    def _delete_selected(self):
        values = self._get_selected_values()
        if not values: return
        if not messagebox.askyesno("Confirmer", f"Supprimer l'emprunt #{values[0]} ?"): return
        try:
            delete_emprunt(int(values[0])); self.load_data()
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
