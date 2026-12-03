"""Date range and time-bucket helpers for the admin Analytics & Reports feature."""
from app.utils.timefmt import local_now
from datetime import datetime, timedelta

DEFAULT_DAYS = 30
MAX_SPAN_DAYS = 366
GRANULARITIES = ('day', 'week', 'month')


def parse_range(from_str, to_str):
    """Parse/validate from & to (YYYY-MM-DD, inclusive). Returns (start, end_exclusive) datetimes or raises ValueError."""
    now = local_now()
    if to_str:
        try:
            end_date = datetime.strptime(to_str, '%Y-%m-%d')
        except ValueError:
            raise ValueError('to must be YYYY-MM-DD')
    else:
        end_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = end_date + timedelta(days=1)  # exclusive upper bound, inclusive of the "to" day

    if from_str:
        try:
            start = datetime.strptime(from_str, '%Y-%m-%d')
        except ValueError:
            raise ValueError('from must be YYYY-MM-DD')
    else:
        start = end - timedelta(days=DEFAULT_DAYS)

    if start >= end:
        raise ValueError('from must be before to')
    if (end - start).days > MAX_SPAN_DAYS:
        raise ValueError(f'range must not exceed {MAX_SPAN_DAYS} days')
    return start, end


def parse_granularity(value):
    value = (value or 'day').lower()
    if value not in GRANULARITIES:
        raise ValueError(f'granularity must be one of {GRANULARITIES}')
    return value


def bucket_start(dt, granularity):
    if granularity == 'day':
        return dt.replace(hour=0, minute=0, second=0, microsecond=0)
    if granularity == 'week':
        day = dt.replace(hour=0, minute=0, second=0, microsecond=0)
        return day - timedelta(days=day.weekday())
    return dt.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def next_bucket(bucket_dt, granularity):
    if granularity == 'day':
        return bucket_dt + timedelta(days=1)
    if granularity == 'week':
        return bucket_dt + timedelta(days=7)
    y, m = bucket_dt.year, bucket_dt.month + 1
    if m > 12:
        y, m = y + 1, 1
    return bucket_dt.replace(year=y, month=m)


def bucket_keys(start, end, granularity):
    """Ordered list of bucket start datetimes covering [start, end)."""
    keys, cur = [], bucket_start(start, granularity)
    while cur < end:
        keys.append(cur)
        cur = next_bucket(cur, granularity)
    return keys


def bucket_label(dt, granularity):
    if granularity == 'month':
        return dt.strftime('%Y-%m')
    return dt.strftime('%Y-%m-%d')
