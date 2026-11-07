"""ml/evaluation/metrics.py against a hand-computed example."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from ml.evaluation.metrics import report  # noqa: E402


def test_report_matches_hand_computation():
    # actual:    a a a b b c
    # predicted: a a b b c c
    r = report([0, 0, 0, 1, 1, 2], [0, 0, 1, 1, 2, 2], ['a', 'b', 'c'])
    assert r['confusion_matrix'] == [[2, 1, 0], [0, 1, 1], [0, 0, 1]]
    a, b, c = (r['per_class_metrics'][k] for k in 'abc')
    assert (a['precision'], a['recall'], a['support']) == (1.0, 0.6667, 3)
    assert (b['precision'], b['recall']) == (0.5, 0.5)
    assert (c['precision'], c['recall'], c['f1']) == (0.5, 1.0, 0.6667)
    assert r['macro_avg']['recall'] == round((2 / 3 + 0.5 + 1) / 3, 4)
