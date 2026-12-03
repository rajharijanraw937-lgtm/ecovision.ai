"""Export a Keras waste classifier to TFLite with two outputs (probabilities, GAP features) for the backend.

Usage: python -m ml.export_tflite --model ml/saved_models/waste_classifier_v4.h5
"""
import argparse
import os
import tensorflow as tf


def export(model_path):
    model = tf.keras.models.load_model(model_path)
    gap = next(l for l in model.layers if 'global_average_pooling' in l.name)
    both = tf.keras.Model(model.inputs, [model.output, gap.output])
    converter = tf.lite.TFLiteConverter.from_keras_model(both)
    out = os.path.splitext(model_path)[0] + '.tflite'
    with open(out, 'wb') as f:
        f.write(converter.convert())
    print(f'Saved {out} ({os.path.getsize(out) / 1e6:.1f} MB)')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True)
    export(ap.parse_args().model)
