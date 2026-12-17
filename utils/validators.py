import re


def is_valid_email(email):
    if not email:
        return False

    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

    return re.match(pattern, email) is not None


def is_valid_phone(phone):
    if not phone:
        return False

    phone = phone.strip()

    pattern = r"^\+?[0-9]{10,15}$"

    return re.match(pattern, phone) is not None