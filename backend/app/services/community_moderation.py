"""Lightweight content filtering, rate limiting, and report-threshold helpers."""
import re
from datetime import datetime, timedelta

PROFANITY_BLOCKLIST = ['damn', 'crap', 'stupid-idiot']  # small, tasteful placeholder list
URL_PATTERN = re.compile(r'https?://|www\.', re.IGNORECASE)

NEW_ACCOUNT_AGE = timedelta(days=1)
REPORT_AUTO_HIDE_THRESHOLD = 3
MAX_POSTS_PER_DAY = 10
MAX_COMMENTS_PER_DAY = 30


_PROFANITY_RE = re.compile(r'\b(' + '|'.join(map(re.escape, PROFANITY_BLOCKLIST)) + r')\b', re.IGNORECASE)


def contains_profanity(text):
    # whole words only: a substring check rejected every "scrap dealer" (s-crap)
    return bool(_PROFANITY_RE.search(text or ''))


def contains_url(text):
    return bool(URL_PATTERN.search(text or ''))


def is_account_new(user):
    if not user or not user.created_at:
        return False
    return (datetime.utcnow() - user.created_at) < NEW_ACCOUNT_AGE


def validate_content(text, user):
    """Returns error message or None."""
    if contains_profanity(text):
        return 'Content contains disallowed language'
    if contains_url(text) and is_account_new(user):
        return 'New accounts cannot post links yet. Please wait 24 hours.'
    return None


def check_report_threshold(count):
    return count >= REPORT_AUTO_HIDE_THRESHOLD
