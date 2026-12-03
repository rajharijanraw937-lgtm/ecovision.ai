"""Store/serve prediction photos from the database so they survive serverless restarts."""
import io
import os
import cv2
from flask import send_file
from app import db
from app.models.prediction_image import PredictionImage

MAX_SIDE = 640


def save(prediction_id, filepath):
    img = cv2.imread(filepath)
    if img is None:
        return
    scale = MAX_SIDE / max(img.shape[:2])
    if scale < 1:
        img = cv2.resize(img, (int(img.shape[1] * scale), int(img.shape[0] * scale)), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if ok:
        db.session.merge(PredictionImage(prediction_id=prediction_id, mime='image/jpeg', data=buf.tobytes()))
        db.session.commit()


def has_image(p):
    if p.image_path and os.path.isfile(p.image_path):
        return True
    return db.session.query(PredictionImage.prediction_id).filter_by(prediction_id=p.id).first() is not None


def response(p):
    """send_file for the prediction's photo (disk first, then DB), or None if there is none."""
    if p.image_path and os.path.isfile(p.image_path):
        return send_file(os.path.abspath(p.image_path))
    row = db.session.get(PredictionImage, p.id)
    return send_file(io.BytesIO(row.data), mimetype=row.mime) if row else None
