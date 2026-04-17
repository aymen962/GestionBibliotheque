import csv
import os
from tkinter import filedialog, messagebox
from datetime import datetime


def export_to_csv(columns: list, rows: list, default_name: str = "export"):
    """
    Ouvre une boîte de dialogue pour sauvegarder les données en CSV UTF-8.

    columns : liste des noms de colonnes (str)
    rows    : liste de tuples ou listes de valeurs
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    initial_file = f"{default_name}_{timestamp}.csv"

    filepath = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("Fichiers CSV", "*.csv"), ("Tous les fichiers", "*.*")],
        initialfile=initial_file,
        title="Exporter en CSV",
    )
    if not filepath:
        return  

    try:
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(columns)
            for row in rows:
                writer.writerow([str(v) if v is not None else "" for v in row])
        messagebox.showinfo(
            "Export réussi",
            f"Données exportées avec succès :\n{os.path.basename(filepath)}",
        )
    except Exception as e:
        messagebox.showerror("Erreur export", f"Impossible d'exporter : {e}")
