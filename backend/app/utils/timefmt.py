"""Times shown inside server-generated reports, in Indian Standard Time (UTC+5:30, no daylight saving)."""
from datetime import datetime, timedelta, timezone

IST = timezone(timedelta(hours=5, minutes=30), 'IST')


def to_ist(dt):
    """DB datetimes are naive UTC (datetime.utcnow)."""
    return dt.replace(tzinfo=timezone.utc).astimezone(IST) if dt else dt


def now_ist():
    return datetime.now(IST)

# Calendar days/weeks/months (charts, streaks, challenges, "today") follow Indian time. The DB stores naive UTC,
# so boundaries are built in local time and converted with utc() only when querying.
OFFSET = timedelta(hours=5, minutes=30)


def local(dt):
    """Naive UTC -> naive IST."""
    return dt + OFFSET if dt else dt


def utc(dt):
    """Naive IST -> naive UTC (for DB filters)."""
    return dt - OFFSET if dt else dt


def local_now():
    return datetime.utcnow() + OFFSET


def local_midnight():
    return local_now().replace(hour=0, minute=0, second=0, microsecond=0)
