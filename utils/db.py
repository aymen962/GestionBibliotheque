import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


def get_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
        raise ConnectionError("Impossible de se connecter à la base de données.")
    except Error as e:
        raise ConnectionError(f"Erreur MySQL : {e}") from e


def execute_query(query, params=None, fetch=None):
    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())

        if fetch == "one":  return cursor.fetchone()
        if fetch == "all":  return cursor.fetchall()
        conn.commit()
        return cursor.lastrowid

    except Error as e:
        if conn: conn.rollback()
        raise RuntimeError(f"Erreur SQL : {e}") from e
    finally:
        if cursor: cursor.close()
        if conn and conn.is_connected(): conn.close()
