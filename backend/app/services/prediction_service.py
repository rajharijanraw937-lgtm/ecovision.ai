import numpy as np
import os
import cv2
from flask import current_app

import json
from app.services.quick_tips import get_quick_tip  # noqa: F401  (re-exported)

CATEGORIES = []  # filled from the model's _metadata.json so indices match training order
CONFIDENCE_THRESHOLD = 0.6
MARGIN_THRESHOLD = 0.25  # calibrated on held-out images, see ml/saved_models/*_calibration.json
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))

_model = None

def active_model_path():
    """The model version an admin marked active (Admin → Model), if its file exists; else fall back to config."""
    try:
        from app.models.environmental import ModelVersion
        mv = ModelVersion.query.filter_by(is_active=True).order_by(ModelVersion.created_at.desc()).first()
        path = mv.model_path if mv and mv.model_path else None
        full = path if path and os.path.isabs(path) else os.path.join(PROJECT_ROOT, path) if path else None
        return path if full and os.path.exists(full) else None
    except Exception:
        return None


def _load_thresholds(model_path):
    """Use the thresholds calibrated for this model (ml/evaluation/calibrate.py) when available."""
    global CONFIDENCE_THRESHOLD, MARGIN_THRESHOLD
    try:
        with open(os.path.splitext(model_path)[0] + '_calibration.json') as f:
            cal = json.load(f)
        if cal.get('confidence_threshold') is not None and cal.get('margin_threshold') is not None:
            CONFIDENCE_THRESHOLD, MARGIN_THRESHOLD = float(cal['confidence_threshold']), float(cal['margin_threshold'])
    except (OSError, ValueError):
        pass


def calibrated_thresholds():
    """Calibrated (confidence, margin) of the active model, read from its calibration file without loading TensorFlow."""
    if _model is None:
        path = active_model_path() or current_app.config.get('MODEL_PATH', 'ml/saved_models/waste_classifier.h5')
        _load_thresholds(path if os.path.isabs(path) else os.path.join(PROJECT_ROOT, path))
    return CONFIDENCE_THRESHOLD, MARGIN_THRESHOLD


def reset_model():
    """Drop the cached model so the next prediction loads the newly activated version."""
    global _model
    _model = None
    from app.services import ood_service
    ood_service.reset()


def get_model():
    global _model, CATEGORIES
    if _model is not None:
        return _model
    model_path = active_model_path() or current_app.config.get('MODEL_PATH', 'ml/saved_models/waste_classifier.h5')
    if not os.path.isabs(model_path):
        model_path = os.path.join(PROJECT_ROOT, model_path)
    meta_path = os.path.splitext(model_path)[0] + '_metadata.json'
    if os.path.exists(model_path) and os.path.exists(meta_path):
        try:
            with open(meta_path) as f:
                CATEGORIES = json.load(f)['categories']
            _load_thresholds(model_path)
            if model_path.endswith('.tflite'):
                from app.services.tflite_model import TFLiteModel
                _model = TFLiteModel(model_path)
            else:
                import tensorflow as tf
                _model = tf.keras.models.load_model(model_path)
            from app.services import ood_service
            ood_service.load(_model, model_path)
            return _model
        except Exception as e:
            current_app.logger.error(f"Failed to load model: {e}")
    return None

def _views(img, target_size):
    """Test-time augmentation: full frame, mirror, and centre crop (camera frames often include background)."""
    h, w = img.shape[:2]
    m = int(min(h, w) * 0.8)
    y, x = (h - m) // 2, (w - m) // 2
    views = [img, img[:, ::-1], img[y:y + m, x:x + m]]
    return np.stack([cv2.resize(v, target_size).astype(np.float32) / 255.0 for v in views])


def preprocess_image(image_path, target_size=(224, 224)):
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError("Could not read image")
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, target_size)
    img = img.astype(np.float32) / 255.0
    return np.expand_dims(img, axis=0)

def classify_image(image_path):
    model = get_model()
    if model is None:
        return {
            'category': 'unknown',
            'confidence': 0.0,
            'is_confident': False,
            'top_predictions': [],
            'recycling_tip': 'Model not available. Please contact administrator.',
            'error': 'Model not loaded'
        }
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError('Could not read image')
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        from app.services import ood_service
        views = _views(img, (224, 224))
        distance = threshold = None
        if ood_service.active():
            predictions, distance, threshold = ood_service.predict(views)
        else:
            predictions = model.predict(views, verbose=0).mean(axis=0)
        top_indices = np.argsort(predictions)[::-1][:3]
        top_predictions = [
            {'category': CATEGORIES[i], 'confidence': float(predictions[i])}
            for i in top_indices
        ]
        best_idx = top_indices[0]
        confidence = float(predictions[best_idx])
        category = CATEGORIES[best_idx]
        margin = confidence - float(predictions[top_indices[1]])
        # The model can only answer with classes it was trained on; an unfamiliar object (e.g. ceramic, wood)
        # usually gives a low or split score, so require both a clear winner and a clear gap to the runner-up.
        unfamiliar = distance is not None and distance > threshold
        from app.services.settings_service import thresholds
        conf_t, margin_t, _ = thresholds(CONFIDENCE_THRESHOLD, MARGIN_THRESHOLD)
        is_confident = confidence >= conf_t and margin >= margin_t and not unfamiliar
        return {
            'category': category if is_confident else 'uncertain',
            'confidence': confidence,
            'is_confident': is_confident,
            'top_predictions': top_predictions,
            'unfamiliar': bool(unfamiliar),
            'recycling_tip': get_quick_tip(category) if is_confident else 'This does not look like any material the AI was trained on (for example ceramic, wood or a mixed object), so it will not guess. Choose the correct material below.' if unfamiliar else 'Unable to classify confidently. It may be a material the AI was not trained on, or the photo is unclear. Try a clearer photo on a plain background, or choose the correct type below.'
        }
    except Exception as e:
        return {
            'category': 'unknown',
            'confidence': 0.0,
            'is_confident': False,
            'top_predictions': [],
            'error': str(e)
        }
