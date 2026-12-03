"""TFLite runtime for the waste classifier, so inference fits serverless hosts without full TensorFlow.

The .tflite is exported (ml/export_tflite.py) with two outputs: class probabilities and the
global-average-pool features used by the unfamiliar-object check (ood_service).
"""
import numpy as np


class TFLiteModel:
    def __init__(self, path):
        from ai_edge_litert.interpreter import Interpreter
        self._it = Interpreter(model_path=path, num_threads=2)
        self._inp = self._it.get_input_details()[0]['index']
        outs = sorted(self._it.get_output_details(), key=lambda o: o['shape'][-1])
        self._probs, self._feats = outs[0]['index'], outs[-1]['index']
        self._batch = None

    def run(self, x):
        """x: (n, 224, 224, 3) float32 in [0,1]. Returns (probs, features)."""
        if self._batch != len(x):
            self._it.resize_tensor_input(self._inp, list(x.shape))
            self._it.allocate_tensors()
            self._batch = len(x)
        self._it.set_tensor(self._inp, np.ascontiguousarray(x, dtype=np.float32))
        self._it.invoke()
        return self._it.get_tensor(self._probs).copy(), self._it.get_tensor(self._feats).copy()

    def predict(self, x, verbose=0):
        return self.run(x)[0]
