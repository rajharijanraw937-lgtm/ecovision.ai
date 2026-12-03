from app.utils.timefmt import to_ist, now_ist
from flask import Blueprint, request, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.prediction import Prediction
from app.services.history_status import recycling_status
import csv
import io
from datetime import datetime, timedelta

reports_bp = Blueprint('reports', __name__)
STATUS_LABEL = {'recyclable': 'Recyclable', 'non_recyclable': 'Not recyclable', 'special': 'Special handling (e-waste)'}


def _filtered(limit=None):
    """Same filters as the History page: category, from, to (YYYY-MM-DD, inclusive)."""
    q = Prediction.query.filter_by(user_id=int(get_jwt_identity()))
    if request.args.get('category'):
        q = q.filter_by(predicted_category=request.args['category'])
    try:
        if request.args.get('from'):
            q = q.filter(Prediction.created_at >= datetime.fromisoformat(request.args['from']))
        if request.args.get('to'):
            q = q.filter(Prediction.created_at < datetime.fromisoformat(request.args['to']) + timedelta(days=1))
    except ValueError:
        pass
    q = q.order_by(Prediction.created_at.desc())
    return q.limit(limit).all() if limit else q.all()


def _row(p):
    return {
        'id': p.id,
        'predicted_category': p.predicted_category,
        'confidence': f"{round(p.confidence * 100, 1)}%" if p.confidence else 'N/A',
        'recycling_status': STATUS_LABEL[recycling_status(p.predicted_category)],
        'source': p.source,
        'weight_kg': p.weight_kg or '',
        'created_at': to_ist(p.created_at).strftime('%Y-%m-%d %H:%M:%S IST'),
    }


@reports_bp.route('/csv', methods=['GET'])
@jwt_required()
def export_csv():
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=['id', 'predicted_category', 'confidence', 'recycling_status', 'source', 'weight_kg', 'created_at'])
    writer.writeheader()
    for p in _filtered():
        writer.writerow(_row(p))
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=ecovision_predictions_{now_ist().strftime("%Y%m%d")}.csv'
    return response


@reports_bp.route('/pdf', methods=['GET'])
@jwt_required()
def export_pdf():
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
    from reportlab.lib import colors
    rows = [_row(p) for p in _filtered(limit=500)]
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    filters = ', '.join(f'{k}={request.args[k]}' for k in ('category', 'from', 'to') if request.args.get(k)) or 'none'
    elements = [Paragraph("EcoVision AI - Prediction Report", styles['Title']), Spacer(1, 12),
                Paragraph(f"Generated: {now_ist().strftime('%Y-%m-%d %H:%M')} IST | Filters: {filters} | Records: {len(rows)}", styles['Normal']),
                Spacer(1, 16)]
    data = [['ID', 'Category', 'Confidence', 'Recycling status', 'Source', 'Date']]
    data += [[str(r['id']), r['predicted_category'] or 'N/A', r['confidence'], r['recycling_status'], r['source'], r['created_at'][:10]] for r in rows]
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#166534')),
                               ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                               ('FONTSIZE', (0, 0), (-1, -1), 8),
                               ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)]))
    elements.append(table)
    doc.build(elements)
    response = make_response(buffer.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=ecovision_report_{now_ist().strftime("%Y%m%d")}.pdf'
    return response
