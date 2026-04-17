from utils.db import execute_query

BASE_SELECT = """
    SELECT e.id_emprunt,
           CONCAT(m.prenom, ' ', m.nom) AS membre,
           l.titre AS livre,
           e.date_emprunt, e.date_retour_prevue, e.date_retour_effective, e.statut
    FROM Emprunts e
    JOIN Membres m ON e.id_membre = m.id_membre
    JOIN Livres  l ON e.id_livre  = l.id_livre
"""

def get_all_emprunts(search=""):
    if search:
        like = f"%{search}%"
        return execute_query(
            BASE_SELECT + "WHERE m.nom LIKE %s OR m.prenom LIKE %s OR l.titre LIKE %s OR e.statut LIKE %s ORDER BY e.date_emprunt DESC",
            (like, like, like, like), fetch="all")
    return execute_query(BASE_SELECT + "ORDER BY e.date_emprunt DESC", fetch="all")


def get_emprunt_by_id(id_emprunt):
    return execute_query("SELECT * FROM Emprunts WHERE id_emprunt = %s", (id_emprunt,), fetch="one")


def create_emprunt(id_membre, id_livre, date_emprunt, date_retour_prevue):
    result = execute_query(
        "INSERT INTO Emprunts (id_membre, id_livre, date_emprunt, date_retour_prevue, statut) VALUES (%s, %s, %s, %s, 'En cours')",
        (id_membre, id_livre, date_emprunt, date_retour_prevue))
    execute_query(
        "UPDATE Livres SET exemplaires_disponibles = exemplaires_disponibles - 1 WHERE id_livre = %s",
        (id_livre,))
    return result


def retourner_livre(id_emprunt, date_retour_effective):
    row = get_emprunt_by_id(id_emprunt)
    if not row:
        raise ValueError("Emprunt introuvable.")
    execute_query(
        "UPDATE Emprunts SET date_retour_effective=%s, statut='Retourné' WHERE id_emprunt=%s",
        (date_retour_effective, id_emprunt))
    execute_query(
        "UPDATE Livres SET exemplaires_disponibles = exemplaires_disponibles + 1 WHERE id_livre = %s",
        (row["id_livre"],))


def update_emprunt(id_emprunt, id_membre, id_livre, date_emprunt, date_retour_prevue, statut):
    execute_query(
        "UPDATE Emprunts SET id_membre=%s, id_livre=%s, date_emprunt=%s, date_retour_prevue=%s, statut=%s WHERE id_emprunt=%s",
        (id_membre, id_livre, date_emprunt, date_retour_prevue, statut, id_emprunt))


def delete_emprunt(id_emprunt):
    execute_query("DELETE FROM Emprunts WHERE id_emprunt = %s", (id_emprunt,))


def get_stats_emprunts():
    total    = execute_query("SELECT COUNT(*) AS n FROM Emprunts", fetch="one")
    en_cours = execute_query("SELECT COUNT(*) AS n FROM Emprunts WHERE statut='En cours'", fetch="one")
    retard   = execute_query("SELECT COUNT(*) AS n FROM Emprunts WHERE statut='En retard'", fetch="one")
    return {
        "Total emprunts": total["n"] if total else 0,
        "En cours":       en_cours["n"] if en_cours else 0,
        "En retard":      retard["n"] if retard else 0,
    }
