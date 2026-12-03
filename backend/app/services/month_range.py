"""Parse a YYYY-MM month into [start, end) datetimes."""
from app.utils.timefmt import local_now
from datetime import datetime


def parse(month):
    """Return (start, end) for 'YYYY-MM' (default: current month) or None if invalid."""
    month = month or local_now().strftime('%Y-%m')
    try:
        start = datetime.strptime(month, '%Y-%m')
    except ValueError:
        return None
    end = datetime(start.year + (start.month == 12), start.month % 12 + 1, 1)
    return start, end
