"""Impact maths from real user data: logged weights (EnvironmentalRecord) + weights set on predictions."""
from app.utils.timefmt import local, utc, local_now
from collections import defaultdict
from datetime import datetime
from app.models.environmental import EnvironmentalRecord
from app.models.prediction import Prediction
from app.services.impact_factors import estimate_impact_for_weight, IMPACT_FACTORS


def _weight_rows(user_id, start=None, end=None):
    """Yield (material, kg, timestamp) from both weight sources."""
    rq = EnvironmentalRecord.query.filter_by(user_id=user_id)
    pq = Prediction.query.filter(Prediction.user_id == user_id, Prediction.weight_kg > 0, Prediction.is_confident.is_(True))
    if start:
        rq, pq = rq.filter(EnvironmentalRecord.recorded_at >= utc(start)), pq.filter(Prediction.created_at >= utc(start))
    if end:
        rq, pq = rq.filter(EnvironmentalRecord.recorded_at < utc(end)), pq.filter(Prediction.created_at < utc(end))
    for r in rq.all():
        yield r.category, r.weight_kg or 0, r.recorded_at
    for p in pq.all():
        yield p.predicted_category, p.weight_kg or 0, p.created_at


def impact(user_id, start=None, end=None):
    by_mat, entries = defaultdict(float), 0
    for mat, kg, _ in _weight_rows(user_id, start, end):
        by_mat[mat] += kg
        entries += 1
    materials = [estimate_impact_for_weight(m, kg) for m, kg in sorted(by_mat.items())]
    included = [m for m in materials if not m['excluded']]
    return {
        'materials': materials,
        'total_kg': round(sum(by_mat.values()), 3), 'entries': entries,
        'co2e_kg': round(sum(m['co2e_kg'] for m in included), 3),
        'co2e_basis_kg': round(sum(m['weight_kg'] for m in included), 3),
        'excluded_materials': [m['material'] for m in materials if m['excluded']],
        'energy_kwh': None, 'water_l': None,
    }


def month_start(dt, back=0):
    y, m = dt.year, dt.month - back
    while m <= 0:
        m += 12
        y -= 1
    return datetime(y, m, 1)


def monthly_series(user_id, months=12):
    now = local_now()
    start = month_start(now, months - 1)
    buckets = {month_start(now, i).strftime('%Y-%m'): {'kg': 0.0, 'co2e_kg': 0.0} for i in range(months)}
    for mat, kg, ts in _weight_rows(user_id, start):
        key = local(ts).strftime('%Y-%m')
        if key in buckets:
            buckets[key]['kg'] += kg
            co2 = estimate_impact_for_weight(mat, kg)['co2e_kg']
            buckets[key]['co2e_kg'] += co2 or 0
    return [{'month': k, 'kg': round(v['kg'], 3), 'co2e_kg': round(v['co2e_kg'], 3)} for k, v in sorted(buckets.items())]


def methodology():
    return {
        'formula': 'CO2e avoided (kg) = weight (kg) x factor; factor = (landfilling - recycling/composting emissions) '
                   'in MTCO2E per short ton x 1000 / 907.18474',
        'factors': list(IMPACT_FACTORS.values()),
        'disclaimer': 'Estimates only. Factors come from US EPA WARM v16 (US conditions); actual savings in your city will differ. '
                      'Energy and water savings are not shown because no verified factor was used.',
    }
