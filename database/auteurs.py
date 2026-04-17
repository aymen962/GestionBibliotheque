# database/auteurs.py

from utils.db import execute_query

BASE_SELECT = """
    SELECT id_auteur, nom, prenom, nationalite, date_naissance
    FROM Auteurs
"""

def get_all_auteurs(search=""):
    if search:
        like = f"%{search}%"
        return execute_query(
            BASE_SELECT + "WHERE nom LIKE %s OR prenom LIKE %s OR nationalite LIKE %s ORDER BY nom, prenom",
            (like, like, like), fetch="all")
    return execute_query(BASE_SELECT + "ORDER BY nom, prenom", fetch="all")


def get_auteur_by_id(id_auteur):
    return execute_query("SELECT * FROM Auteurs WHERE id_auteur = %s", (id_auteur,), fetch="one")


def get_auteurs_dropdown():
    rows = execute_query("SELECT id_auteur, nom, prenom FROM Auteurs ORDER BY nom, prenom", fetch="all")
    return [(r["id_auteur"], f"{r['prenom']} {r['nom']}") for r in (rows or [])]


def create_auteur(nom, prenom, nationalite, date_naissance):
    return execute_query(
        "INSERT INTO Auteurs (nom, prenom, nationalite, date_naissance) VALUES (%s, %s, %s, %s)",
        (nom, prenom, nationalite, date_naissance or None))


def update_auteur(id_auteur, nom, prenom, nationalite, date_naissance):
    execute_query(
        "UPDATE Auteurs SET nom=%s, prenom=%s, nationalite=%s, date_naissance=%s WHERE id_auteur=%s",
        (nom, prenom, nationalite, date_naissance or None, id_auteur))


def delete_auteur(id_auteur):
    execute_query("DELETE FROM Auteurs WHERE id_auteur = %s", (id_auteur,))


def get_stats_auteurs():
    total = execute_query("SELECT COUNT(*) AS n FROM Auteurs", fetch="one")
    nats  = execute_query("SELECT COUNT(DISTINCT nationalite) AS n FROM Auteurs", fetch="one")
    return {
        "Total auteurs": total["n"] if total else 0,
        "Nationalités distinctes": nats["n"] if nats else 0,
    }
