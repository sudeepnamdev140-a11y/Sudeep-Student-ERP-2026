from datetime import datetime


def parse_date(date_string):
    if not date_string:
        return None

    try:
        return datetime.strptime(
            date_string,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        return None