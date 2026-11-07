"""Evaluate a model exactly as the backend runs it (test-time augmentation) and calibrate the "confident" thresholds.

Usage: python -m ml.evaluation.calibrate --model ml/saved_models/waste_classifier_v3.h5 --dataset ml/datasets/merged_v3
Writes <model>_eval.json (accuracy, precision/recall/F1, confusion matrix, per-class metrics) and <model>_calibration.json (chosen thresholds).
Rule: pick the (confidence, margin) pair with the highest coverage whose accuracy-when-confident is >= TARGET.
"""
import argparse
import json
import os
import sys
from collections import Counter
import cv2
import numpy as np

TARGET = 0.97
CONF_GRID = [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8]
MARGIN_GRID = [0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4]


def predict_all(model, paths, views_fn, batch=8):
    probs = []
    for i in range(0, len(paths), batch):
        stack = []
        for p in paths[i:i + batch]:
            img = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
            stack.append(views_fn(img, (224, 224)))
        out = model.predict(np.concatenate(stack), verbose=0).reshape(len(stack), 3, -1).mean(axis=1)
        probs.append(out)
    return np.concatenate(probs)


def calibrate(probs, labels):
    order = np.sort(probs, axis=1)
    top, second, pred = order[:, -1], order[:, -2], probs.argmax(1)
    best, table = None, []
    for c in CONF_GRID:
        for m in MARGIN_GRID:
            keep = (top >= c) & (top - second >= m)
            cov = float(keep.mean())
            acc = float((pred[keep] == labels[keep]).mean()) if keep.any() else 0.0
            table.append({'confidence': c, 'margin': m, 'coverage': round(cov, 4), 'accuracy_when_confident': round(acc, 4)})
            if acc >= TARGET and (best is None or cov > best['coverage']):
                best = table[-1]
    return best, table


def main(model_path, dataset):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))
    import tensorflow as tf
    from app.services.prediction_service import _views
    from ml.preprocessing.stream_loader import list_files, split_files
    model = tf.keras.models.load_model(model_path)
    paths, labels, cats = list_files(dataset)
    _, _, (pt, yt) = split_files(paths, labels)
    import time
    from datetime import datetime, timezone
    from ml.evaluation.metrics import report
    t0 = time.perf_counter()
    probs = predict_all(model, list(pt), _views)
    ms_per_image = (time.perf_counter() - t0) * 1000 / len(pt)
    pred = probs.argmax(1)
    per_class = {c: round(float((pred[yt == i] == i).mean()), 4) for i, c in enumerate(cats)}
    confusions = Counter((cats[a], cats[b]) for a, b in zip(yt, pred) if a != b)
    evaluation = {'test_size': int(len(yt)), 'test_accuracy': round(float((pred == yt).mean()), 4), 'per_class': per_class,
                  'top_confusions': [{'actual': a, 'predicted': b, 'count': n} for (a, b), n in confusions.most_common(8)],
                  'method': 'held-out split (seed 42), 3-view test-time augmentation as in the backend',
                  'evaluated_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
                  'batch_ms_per_image_cpu': round(ms_per_image, 1), **report(yt, pred, cats)}
    best, table = calibrate(probs, yt)
    calibration = {'target_accuracy_when_confident': TARGET, 'confidence_threshold': best['confidence'] if best else None,
                   'margin_threshold': best['margin'] if best else None, 'coverage': best['coverage'] if best else None,
                   'accuracy_when_confident': best['accuracy_when_confident'] if best else None, 'grid': table}
    base = model_path[:-3]
    json.dump(evaluation, open(base + '_eval.json', 'w'), indent=2)
    json.dump(calibration, open(base + '_calibration.json', 'w'), indent=2)
    print(json.dumps({k: v for k, v in evaluation.items() if k != 'top_confusions'}, indent=1))
    print('top confusions:', evaluation['top_confusions'][:5])
    print('chosen:', {k: v for k, v in calibration.items() if k != 'grid'})


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    ap.add_argument('--dataset', required=True)
    a = ap.parse_args()
    main(a.model, a.dataset)
