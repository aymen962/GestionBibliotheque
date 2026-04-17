# database/membres.py

from utils.db import execute_query

BASE_SELECT = """
    SELECT id_membre, nom, prenom, email, telephone, date_inscription, actif
    FROM Membres
"""

def get_all_membres(search=""):
    if search:
        like = f"%{search}%"
        return execute_query(
            BASE_SELECT + "WHERE nom LIKE %s OR prenom LIKE %s OR email LIKE %s ORDER BY nom, prenom",
            (like, like, like), fetch="all")
    return execute_query(BASE_SELECT + "ORDER BY nom, prenom", fetch="all")


def get_membre_by_id(id_membre):
    return execute_query("SELECT * FROM Membres WHERE id_membre = %s", (id_membre,), fetch="one")


def get_membres_dropdown():
    rows = execute_query(
        "SELECT id_membre, nom, prenom FROM Membres WHERE actif=1 ORDER BY nom, prenom",
        fetch="all")
    return [(r["id_membre"], f"{r['prenom']} {r['nom']}") for r in (rows or [])]


def create_membre(nom, prenom, email, telephone, date_inscription):
    return execute_query(
        "INSERT INTO Membres (nom, prenom, email, telephone, date_inscription, actif) VALUES (%s, %s, %s, %s, %s, 1)",
        (nom, prenom, email, telephone, date_inscription))


def update_membre(id_membre, nom, prenom, email, telephone, actif):
    execute_query(
        "UPDATE Membres SET nom=%s, prenom=%s, email=%s, telephone=%s, actif=%s WHERE id_membre=%s",
        (nom, prenom, email, telephone, actif, id_membre))


def delete_membre(id_membre):
    execute_query("DELETE FROM Membres WHERE id_membre = %s", (id_membre,))


def get_stats_membres():
    total  = execute_query("SELECT COUNT(*) AS n FROM Membres", fetch="one")
    actifs = execute_query("SELECT COUNT(*) AS n FROM Membres WHERE actif=1", fetch="one")
    return {
        "Total membres":  total["n"] if total else 0,
        "Membres actifs": actifs["n"] if actifs else 0,
    }
