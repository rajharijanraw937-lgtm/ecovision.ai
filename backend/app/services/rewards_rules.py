"""Single source of truth for all rewards earning rules (anti-abuse config included).

Documented here so the /api/rewards/rules endpoint and the service logic
never drift apart.
"""

POINTS_CONFIDENT_DETECTION = 10
POINTS_LOW_CONFIDENCE_DETECTION = 0
POINTS_PER_QUIZ_PERCENT = 2  # final award = score (0-100%) * this / 100 -> score*2 when score is out of 10 etc. see service
DAILY_DETECTION_POINT_CAP = 100
MIN_SECONDS_BETWEEN_AWARDS = 10
DUPLICATE_HAMMING_THRESHOLD = 5  # <= this distance to an existing image => treated as duplicate, 0 points
DAILY_CHALLENGE_BONUS = 20
WEEKLY_CHALLENGE_BONUS = 50

RULES = {
    'confident_detection': f'+{POINTS_CONFIDENT_DETECTION} points for a confident AI detection of a NEW (non-duplicate) image.',
    'low_confidence_detection': 'Low-confidence detections earn 0 points.',
    'duplicate_images': (
        f'No points if the uploaded image is a near-duplicate (perceptual hash Hamming '
        f'distance <= {DUPLICATE_HAMMING_THRESHOLD}) of an image you already submitted.'
    ),
    'daily_cap': f'Detection points are capped at {DAILY_DETECTION_POINT_CAP} per day.',
    'rate_limit': f'At most one point-award per {MIN_SECONDS_BETWEEN_AWARDS} seconds per user.',
    'quiz': 'Completing the recycling quiz awards points = score * 2, once per day (server-side scored).',
    'environmental_logs': 'Logging environmental records does NOT earn points -- self-reported data is unverifiable.',
    'streaks': 'Consecutive calendar days (UTC) with at least one confident detection build your streak.',
    'daily_challenge': f'Completing the daily challenge awards a one-time bonus of +{DAILY_CHALLENGE_BONUS} points.',
    'weekly_challenge': f'Completing the weekly challenge awards a one-time bonus of +{WEEKLY_CHALLENGE_BONUS} points.',
}
