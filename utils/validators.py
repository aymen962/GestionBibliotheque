import re
from datetime import datetime


def is_empty(value: str) -> bool:
    return not value or not value.strip()


def validate_email(email: str) -> bool:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    return bool(re.match(pattern, email.strip()))


def validate_date(date_str: str) -> bool:
    """Accepte YYYY-MM-DD ou vide."""
    if not date_str or not date_str.strip():
        return True
    try:
        datetime.strptime(date_str.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_isbn(isbn: str) -> bool:
    """Vérifie que l'ISBN n'est pas vide et a une longueur raisonnable."""
    return bool(isbn and 8 <= len(isbn.strip()) <= 20)


def validate_year(year_str: str) -> bool:
    if not year_str or not year_str.strip():
        return True
    try:
        y = int(year_str.strip())
        return 1000 <= y <= datetime.now().year + 1
    except ValueError:
        return False


def validate_positive_int(value: str) -> bool:
    try:
        return int(value) > 0
    except (ValueError, TypeError):
        return False
