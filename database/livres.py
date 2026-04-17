# database/livres.py

from utils.db import execute_query

BASE_SELECT = """
    SELECT l.id_livre, l.titre, l.isbn, l.annee_publication,
           l.genre, l.exemplaires_total, l.exemplaires_disponibles,
           CONCAT(a.prenom, ' ', a.nom) AS auteur
    FROM Livres l
    LEFT JOIN Auteurs a ON l.id_auteur = a.id_auteur
"""

def get_all_livres(search=""):
    if search:
        like = f"%{search}%"
        return execute_query(
            BASE_SELECT + "WHERE l.titre LIKE %s OR l.isbn LIKE %s OR l.genre LIKE %s OR a.nom LIKE %s OR a.prenom LIKE %s ORDER BY l.titre",
            (like, like, like, like, like), fetch="all")
    return execute_query(BASE_SELECT + "ORDER BY l.titre", fetch="all")


def get_livre_by_id(id_livre):
    return execute_query("SELECT * FROM Livres WHERE id_livre = %s", (id_livre,), fetch="one")


def get_livres_disponibles_dropdown():
    rows = execute_query(
        "SELECT id_livre, titre, isbn FROM Livres WHERE exemplaires_disponibles > 0 ORDER BY titre",
        fetch="all")
    return [(r["id_livre"], f"{r['titre']} ({r['isbn']})") for r in (rows or [])]


def create_livre(titre, isbn, annee, genre, id_auteur, exemplaires):
    return execute_query(
        "INSERT INTO Livres (titre, isbn, annee_publication, genre, id_auteur, exemplaires_total, exemplaires_disponibles) VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (titre, isbn, annee, genre, id_auteur, exemplaires, exemplaires))


def update_livre(id_livre, titre, isbn, annee, genre, id_auteur, exemplaires_total):
    execute_query(
        "UPDATE Livres SET titre=%s, isbn=%s, annee_publication=%s, genre=%s, id_auteur=%s, exemplaires_total=%s WHERE id_livre=%s",
        (titre, isbn, annee, genre, id_auteur, exemplaires_total, id_livre))


def delete_livre(id_livre):
    execute_query("DELETE FROM Livres WHERE id_livre = %s", (id_livre,))


def get_stats_livres():
    total  = execute_query("SELECT COUNT(*) AS n FROM Livres", fetch="one")
    dispo  = execute_query("SELECT SUM(exemplaires_disponibles) AS n FROM Livres", fetch="one")
    genres = execute_query("SELECT COUNT(DISTINCT genre) AS n FROM Livres", fetch="one")
    return {
        "Total livres":            total["n"] if total else 0,
        "Exemplaires disponibles": int(dispo["n"] or 0) if dispo else 0,
        "Genres distincts":        genres["n"] if genres else 0,
    }
