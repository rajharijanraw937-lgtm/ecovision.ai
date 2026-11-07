"""Classification report from true/predicted label indices: confusion matrix, per-class precision/recall/F1, macro & weighted averages.

Pure NumPy so it can be unit-tested without TensorFlow (tests/backend/test_ml_metrics.py).
"""
import numpy as np


def confusion_matrix(y_true, y_pred, n):
    cm = np.zeros((n, n), dtype=int)
    for t, p in zip(y_true, y_pred):
        cm[t, p] += 1
    return cm  # rows = actual class, columns = predicted class


def report(y_true, y_pred, classes):
    cm = confusion_matrix(y_true, y_pred, len(classes))
    tp = np.diag(cm).astype(float)
    support = cm.sum(axis=1)
    predicted = cm.sum(axis=0)
    precision = np.divide(tp, predicted, out=np.zeros_like(tp), where=predicted > 0)
    recall = np.divide(tp, support, out=np.zeros_like(tp), where=support > 0)
    f1 = np.divide(2 * precision * recall, precision + recall, out=np.zeros_like(tp), where=(precision + recall) > 0)
    w = support / support.sum() if support.sum() else support
    r4 = lambda x: round(float(x), 4)  # noqa: E731
    return {
        'classes': list(classes),
        'confusion_matrix': cm.tolist(),
        'per_class_metrics': {c: {'precision': r4(precision[i]), 'recall': r4(recall[i]), 'f1': r4(f1[i]), 'support': int(support[i])}
                              for i, c in enumerate(classes)},
        'macro_avg': {'precision': r4(precision.mean()), 'recall': r4(recall.mean()), 'f1': r4(f1.mean())},
        'weighted_avg': {'precision': r4((precision * w).sum()), 'recall': r4((recall * w).sum()), 'f1': r4((f1 * w).sum())},
    }
