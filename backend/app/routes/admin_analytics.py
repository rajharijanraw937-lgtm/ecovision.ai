"""Admin Analytics & Reports: bucketed platform series, top categories, impact estimate, model evaluation summary."""
from datetime import timedelta
from flask import Blueprint, request
from app.services import analytics_service as svc
from app.services import analytics_impact
from app.utils.admin_auth import admin_required
from app.utils.helpers import success_response, error_response

blueprint = Blueprint('admin_analytics', __name__)
URL_PREFIX = '/api/admin/analytics'


def _parse_params(args):
    start, end = svc.parse_range(args.get('from'), args.get('to'))
    granularity = svc.parse_granularity(args.get('granularity'))
    return start, end, granularity


@blueprint.route('', methods=['GET'])
@admin_required
def analytics(admin):
    try:
        start, end, granularity = _parse_params(request.args)
    except ValueError as e:
        return error_response(str(e), 422)

    series = svc.build_series(start, end, granularity)
    totals = svc.totals_from_series(series)

    return success_response('Analytics', {
        'range': {'from': start.date().isoformat(), 'to': (end - timedelta(days=1)).date().isoformat()},
        'granularity': granularity,
        'series': series,
        'totals': totals,
        'top_categories': svc.top_categories(start, end),
        'sources': svc.sources(start, end),
        'active_users': svc.active_users(start, end),
        'impact': analytics_impact.impact_estimate(start, end),
        'model_evaluation': analytics_impact.model_evaluation_summary(),
    })
