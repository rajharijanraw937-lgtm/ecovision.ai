from app.utils.timefmt import now_ist
"""Monthly "My Recycling Report": JSON preview + downloadable PDF."""
import io
from datetime import datetime
from flask import Blueprint, request, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.services import month_range, monthly_report
from app.utils.helpers import success_response, error_response

blueprint = Blueprint('my_report', __name__)
URL_PREFIX = '/api/my-report'


def _report():
    rng = month_range.parse(request.args.get('month'))
    return monthly_report.build(int(get_jwt_identity()), *rng) if rng else None


@blueprint.route('', methods=['GET'])
@jwt_required()
def preview():
    r = _report()
    return success_response('Monthly report', r) if r else error_response('month must be YYYY-MM', 422)


def _table(rows, header):
    from reportlab.platypus import Table, TableStyle
    from reportlab.lib import colors
    t = Table([header] + rows, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#166534')), ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                           ('FONTSIZE', (0, 0), (-1, -1), 9), ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)]))
    return t


@blueprint.route('/pdf', methods=['GET'])
@jwt_required()
def pdf():
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    r = _report()
    if not r:
        return error_response('month must be YYYY-MM', 422)
    st, buf = getSampleStyleSheet(), io.BytesIO()
    a, rc, imp = r['analyzed'], r['recycled'], r['impact']
    el = [Paragraph(f"EcoVision AI — My Recycling Report ({r['month']})", st['Title']),
          Paragraph(f"Generated {now_ist().strftime('%Y-%m-%d %H:%M')} IST", st['Normal']), Spacer(1, 10),
          Paragraph(f"Waste analysed by AI: {a['total']} images ({a['confident']} confident)", st['Heading3'])]
    if a['by_category']:
        el.append(_table([[c, str(n)] for c, n in a['by_category'].items()], ['Category', 'Analyses']))
    el += [Spacer(1, 8), Paragraph(f"Logged as recycled: {rc['total_kg']} kg in {rc['entries']} entries", st['Heading3'])]
    if rc['by_material']:
        el.append(_table([[m['material'], str(m['kg']), str(m['items'] or '-')] for m in rc['by_material']], ['Material', 'kg', 'Items']))
    el += [Spacer(1, 8), Paragraph('Goals', st['Heading3'])]
    el.append(_table([[g['material'] or 'All materials', str(g['target_kg']), str(g['done_kg']), f"{g['percent']}%"] for g in r['goals']],
                     ['Goal', 'Target kg', 'Done kg', 'Progress']) if r['goals'] else Paragraph('No goals set for this month.', st['Normal']))
    co2 = f"{imp['co2e_kg']} kg CO2e avoided (based on {imp['basis_kg']} kg)" if imp['basis_kg'] else 'Not available: no weights logged this month.'
    el += [Spacer(1, 8), Paragraph('Estimated environmental impact', st['Heading3']), Paragraph(co2, st['Normal']),
           Paragraph(imp['source'], st['Italic'])]
    SimpleDocTemplate(buf, pagesize=A4, title=f"My Recycling Report {r['month']}").build(el)
    resp = make_response(buf.getvalue())
    resp.headers['Content-Type'] = 'application/pdf'
    resp.headers['Content-Disposition'] = f"attachment; filename=ecovision_my_report_{r['month']}.pdf"
    return resp
