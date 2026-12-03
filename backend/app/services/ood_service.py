"""Runtime unfamiliar-object check, using the <model>_ood.npz produced by ml/evaluation/ood.py.

Returns the minimum Mahalanobis distance of an image's features to the training classes; above the calibrated
threshold the image is "unfamiliar" and the app answers "Not sure" instead of forcing a wrong class.
"""
import os
import numpy as np

_state = {'path': None, 'means': None, 'precision': None, 'threshold': None, 'fmodel': None}


def load(model, model_path):
    """Load the OOD artefact for this model (if it exists) and build a probs+features model. Returns True if active."""
    npz = os.path.splitext(model_path)[0] + '_ood.npz'
    if not npz or not os.path.exists(npz):
        _state.update(path=None, fmodel=None)
        return False
    if _state['path'] == npz and _state['fmodel'] is not None:
        return True
    data = np.load(npz)
    if hasattr(model, 'run'):  # TFLiteModel already returns (probs, features)
        fmodel = model.run
    else:
        import tensorflow as tf
        gap = next(l for l in model.layers if 'global_average_pooling' in l.name)
        keras_f = tf.keras.Model(model.inputs, [model.output, gap.output])
        fmodel = lambda x: keras_f.predict(x, verbose=0)
    _state.update(path=npz, means=data['means'], precision=data['precision'], threshold=float(data['threshold']),
                  fmodel=fmodel)
    return True


def active():
    return _state['fmodel'] is not None


def predict(views):
    """views: (3, 224, 224, 3). Returns (mean class probabilities, distance, threshold)."""
    probs, feats = _state['fmodel'](views)
    f = feats.mean(axis=0, keepdims=True)
    d = f[:, None, :] - _state['means'][None, :, :]
    dist = float(np.sqrt(np.einsum('ncd,de,nce->nc', d, _state['precision'], d)).min())
    return probs.mean(axis=0), dist, _state['threshold']


def reset():
    _state.update(path=None, fmodel=None)
