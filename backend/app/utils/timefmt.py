"""Times shown inside server-generated reports, in Indian Standard Time (UTC+5:30, no daylight saving)."""
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30), 'IST')


def to_ist(dt):
    """DB datetimes are naive UTC (datetime.utcnow)."""
    return dt.replace(tzinfo=timezone.utc).astimezone(IST) if dt else dt


def now_ist():
    return datetime.now(IST)
