"""My Recycling Report: one month of real activity — AI analyses, logged recycling, goals and estimated impact."""
from app.utils.timefmt import utc
from collections import Counter, defaultdict
from app.models.prediction import Prediction
from app.models.environmental import EnvironmentalRecord
from app.models.recycling_goal import RecyclingGoal
from app.services import insights_impact
from app.routes.goals import with_progress


def build(uid, start, end):
    preds = Prediction.query.filter(Prediction.user_id == uid, Prediction.created_at >= utc(start), Prediction.created_at < utc(end)).all()
    recs = EnvironmentalRecord.query.filter(EnvironmentalRecord.user_id == uid, EnvironmentalRecord.recorded_at >= utc(start),
                                            EnvironmentalRecord.recorded_at < utc(end)).order_by(EnvironmentalRecord.recorded_at).all()
    by_cat = Counter(p.predicted_category or 'uncertain' for p in preds)
    kg, items, methods = defaultdict(float), defaultdict(int), Counter()
    for r in recs:
        kg[r.category] += r.weight_kg or 0
        items[r.category] += r.quantity or 0
        methods[r.method or 'not specified'] += 1
    goals = RecyclingGoal.query.filter_by(user_id=uid, month=start.strftime('%Y-%m')).all()
    imp = insights_impact.impact(uid, start, end)
    return {
        'month': start.strftime('%Y-%m'),
        'analyzed': {'total': len(preds), 'confident': sum(1 for p in preds if p.is_confident), 'by_category': dict(by_cat.most_common())},
        'recycled': {'entries': len(recs), 'total_kg': round(sum(kg.values()), 3),
                     'by_material': [{'material': m, 'kg': round(v, 3), 'items': items[m] or None} for m, v in sorted(kg.items(), key=lambda x: -x[1])],
                     'by_method': dict(methods.most_common())},
        'goals': with_progress(uid, goals, start, end),
        'impact': {'co2e_kg': imp['co2e_kg'], 'basis_kg': imp['co2e_basis_kg'], 'excluded_materials': imp['excluded_materials'],
                   'source': 'US EPA WARM v16 factors; estimate only (includes weights set on detections).'},
        'log': [r.to_dict() for r in recs],
    }
