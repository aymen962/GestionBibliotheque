# ui/base_tab.py — Shared base class for all 4 tabs

import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
from utils.export import export_to_csv
from ui._theme import *


class BaseTab(ctk.CTkFrame):
    COLUMNS     = {}   # {"col_id": "Label", ...}
    COL_WIDTHS  = {}   # {"col_id": width_px, ...}
    EXPORT_NAME = "export"

    def __init__(self, parent):
        super().__init__(parent, fg_color=BG_PAGE)
        self._sort_col = None
        self._sort_asc = True
        self._all_rows = []
        self._build_layout()
        self.load_data()

    # ── Layout ────────────────────────────────────────────────

    def _build_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self._make_toolbar()
        self._make_table()
        self._make_footer()

    def _make_toolbar(self):
        toolbar = ctk.CTkFrame(self, fg_color=WHITE, corner_radius=RADIUS_MD,
                               border_width=2, border_color=BORDER)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0,10))
        toolbar.grid_columnconfigure(2, weight=1)

        # Action buttons on the left
        btn_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        btn_frame.grid(row=0, column=0, padx=14, pady=10, sticky="w")

        def btn(text, fg, hover, txt_color, cmd, **kw):
            return ctk.CTkButton(btn_frame, text=text,
                width=kw.get("width", 120), height=BTN_HEIGHT, corner_radius=BTN_HEIGHT//2,
                fg_color=fg, hover_color=hover, text_color=txt_color,
                font=ctk.CTkFont(family=FONT_FALLBACK, size=12, weight="bold"),
                border_width=kw.get("border_width", 0), border_color=kw.get("border_color", BORDER),
                command=cmd)

        self.btn_add    = btn(" Ajouter",   PURPLE_MID,  PURPLE_DARK,  WHITE,       self._open_add_dialog)
        self.btn_edit   = btn("Modifier",   PURPLE_PALE, PURPLE_BORDER, PURPLE_DARK, self._edit_selected, border_width=2, border_color=PURPLE_BORDER)
        self.btn_delete = btn("Supprimer",  RED_PALE,    "#FFCCCC",    RED,         self._delete_selected, border_width=2, border_color="#FFAAAA")
        self.btn_refresh = btn("⟳",            BG_PAGE,     PURPLE_PALE,  TEXT_LIGHT,  self.load_data, width=BTN_HEIGHT, border_width=2)

        for b in [self.btn_add, self.btn_edit, self.btn_delete, self.btn_refresh]:
            b.pack(side="left", padx=(0,8))

        # Divider
        ctk.CTkFrame(toolbar, width=2, height=BTN_HEIGHT, fg_color=BORDER).grid(row=0, column=1, padx=12, pady=10)

       
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search)
        ctk.CTkEntry(toolbar, textvariable=self.search_var,
        height=BTN_HEIGHT, corner_radius=BTN_HEIGHT//2,
        border_width=2, border_color=BORDER,
        fg_color=BG_PAGE, text_color=TEXT_DARK,
        placeholder_text_color=TEXT_LIGHT,
        font=ctk.CTkFont(family=FONT_FALLBACK, size=12),
    ).grid(row=0, column=2, padx=(0,8), pady=10, sticky="ew")

        # CSV export button
        ctk.CTkButton(toolbar, text="↓ CSV", width=72, height=BTN_HEIGHT, corner_radius=BTN_HEIGHT//2,
            fg_color=BG_PAGE, hover_color=PURPLE_PALE, text_color=TEXT_MID,
            border_width=2, border_color=BORDER,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=11, weight="bold"),
            command=self._export_csv,
        ).grid(row=0, column=3, padx=(0,14), pady=10)

    def _make_table(self):
        card = ctk.CTkFrame(self, fg_color=WHITE, corner_radius=RADIUS_MD,
                            border_width=2, border_color=BORDER)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=1)

        # Style the treeview
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Duo.Treeview",
            background=WHITE, foreground=TEXT_DARK, fieldbackground=WHITE,
            rowheight=ROW_HEIGHT, borderwidth=0, font=(FONT_FALLBACK, 11))
        style.configure("Duo.Treeview.Heading",
            background=PURPLE_DARK, foreground=WHITE, relief="flat",
            font=(FONT_FALLBACK, 10, "bold"), padding=(12,10))
        style.map("Duo.Treeview",
            background=[("selected", PURPLE_PALE)], foreground=[("selected", PURPLE_DARK)])
        style.map("Duo.Treeview.Heading", background=[("active", PURPLE_MID)])
        style.layout("Duo.Treeview", [("Duo.Treeview.treearea", {"sticky": "nsew"})])

        cols = list(self.COLUMNS.keys())


        self.tree = ttk.Treeview(card, columns=cols, show="headings",
                                 style="Duo.Treeview", selectmode="browse")
        

        
        for col_id, label in self.COLUMNS.items():
            self.tree.heading(col_id, text=f"  {label}", command=lambda c=col_id: self._sort_by(c))
            self.tree.column(col_id, width=self.COL_WIDTHS.get(col_id, 120), minwidth=60, anchor="w")

        vsb = ttk.Scrollbar(card, orient="vertical",   command=self.tree.yview)
        hsb = ttk.Scrollbar(card, orient="horizontal",  command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.tree.bind("<Double-1>", lambda e: self._edit_selected())

    def _make_footer(self):
        footer = ctk.CTkFrame(self, fg_color="transparent", height=28)
        footer.grid(row=2, column=0, sticky="ew", pady=(8,0))
        self.lbl_stats = ctk.CTkLabel(footer, text="",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=10), text_color=TEXT_LIGHT)
        self.lbl_stats.pack(side="left", padx=4)
        self.lbl_count = ctk.CTkLabel(footer, text="",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=10, weight="bold"), text_color=PURPLE_MID)
        self.lbl_count.pack(side="right", padx=4)

    # ── Data ──────────────────────────────────────────────────

    def load_data(self):
        raise NotImplementedError   # each tab implements this

    def _populate_tree(self, rows):
        self._all_rows = rows
        self._render_rows(rows)

    def _render_rows(self, rows):
        self.tree.delete(*self.tree.get_children())
        for i, row in enumerate(rows):
            self.tree.insert("", "end", values=row, tags=("even" if i % 2 == 0 else "odd",))
        self.tree.tag_configure("even", background=WHITE)
        self.tree.tag_configure("odd",  background=BG_PAGE)
        self.lbl_count.configure(text=f"{len(rows)} enregistrement(s)")

    def _on_search(self, *_):
        term = self.search_var.get().lower()
        filtered = [r for r in self._all_rows if any(term in str(v).lower() for v in r)] if term else self._all_rows
        self._render_rows(filtered)

    def _sort_by(self, col_id):
        idx = list(self.COLUMNS.keys()).index(col_id)
        self._sort_asc = not self._sort_asc if self._sort_col == col_id else True
        self._sort_col = col_id

        def key(row):
            v = row[idx]
            try: return int(v)
            except: return str(v or "").lower()

        self._all_rows = sorted(self._all_rows, key=key, reverse=not self._sort_asc)
        self._render_rows(self._all_rows)
        arrow = " ▲" if self._sort_asc else " ▼"
        for c, label in self.COLUMNS.items():
            self.tree.heading(c, text=f"  {label}" + (arrow if c == col_id else ""),
                              command=lambda x=c: self._sort_by(x))

    # ── Helpers ───────────────────────────────────────────────

    def _get_selected_values(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Aucune sélection", "Veuillez sélectionner une ligne.")
            return None
        return self.tree.item(sel[0], "values")

    def _edit_selected(self):
        values = self._get_selected_values()
        if values: self._open_edit_dialog(values)

    def _export_csv(self):
        cols = list(self.COLUMNS.values())
        rows = [self.tree.item(iid, "values") for iid in self.tree.get_children()]
        export_to_csv(cols, rows, default_name=self.EXPORT_NAME)

    def _open_add_dialog(self):          raise NotImplementedError
    def _open_edit_dialog(self, values): raise NotImplementedError
    def _delete_selected(self):          raise NotImplementedError

    # ── Dialog window ─────────────────────────────────────────
    # Returns (dialog, content_frame)
    # Always put your widgets inside content_frame, not the dialog itself

    def _make_dialog(self, title, width=460, height=500):
        dlg = ctk.CTkToplevel(self)
        dlg.title(title)
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.configure(fg_color=BG_PAGE)
        dlg.update_idletasks()
        sw, sh = dlg.winfo_screenwidth(), dlg.winfo_screenheight()
        dlg.geometry(f"{width}x{height}+{(sw-width)//2}+{(sh-height)//2}")

        # Title bar (uses pack)
        title_bar = ctk.CTkFrame(dlg, fg_color=PURPLE_DARK, corner_radius=0, height=52)
        title_bar.pack(fill="x", side="top")
        title_bar.pack_propagate(False)
        ctk.CTkLabel(title_bar, text=title,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=14, weight="bold"),
            text_color=WHITE).pack(side="left", padx=20, pady=14)

        # Content frame (use grid inside here)
        content = ctk.CTkFrame(dlg, fg_color=BG_PAGE, corner_radius=0)
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(0, weight=1)

        return dlg, content

    @staticmethod
    def _field(parent, label, row, value="", placeholder=""):
        """Creates a label + entry pair and returns the entry widget."""
        ctk.CTkLabel(parent, text=label, anchor="w",
            font=ctk.CTkFont(family=FONT_FALLBACK, size=12, weight="bold"),
            text_color=TEXT_MID,
        ).grid(row=row, column=0, sticky="w", padx=20, pady=(10,0))

        entry = ctk.CTkEntry(parent, width=300, height=40, corner_radius=RADIUS_SM,
            placeholder_text=placeholder, fg_color=WHITE,
            border_color=PURPLE_BORDER, border_width=2,
            text_color=TEXT_DARK, placeholder_text_color=TEXT_LIGHT,
            font=ctk.CTkFont(family=FONT_FALLBACK, size=12))
        entry.grid(row=row+1, column=0, sticky="ew", padx=20, pady=(4,0))
        if value: entry.insert(0, str(value))
        return entry
