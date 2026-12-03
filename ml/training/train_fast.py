"""Fast CPU training: extract frozen MobileNetV2 features once, train the classification head on them,
then copy the head into the standard model (ml/training/model_builder.py), so the saved .h5 is identical in
architecture to train.py's output (without the fine-tuning phase). Useful on small CPU machines.

Usage: python -m ml.training.train_fast --dataset ml/datasets/merged --output ml/saved_models/waste_classifier_v4.h5
"""
import argparse
import json
import os
import cv2
import numpy as np
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight
from ml.preprocessing.stream_loader import list_files, split_files
from ml.training.model_builder import build_mobilenet_model


def views(img, size=(224, 224)):
    """Same 3 views the backend averages at inference (prediction_service._views)."""
    h, w = img.shape[:2]
    m = int(min(h, w) * 0.8)
    y, x = (h - m) // 2, (w - m) // 2
    return [cv2.resize(v, size).astype(np.float32) / 255.0 for v in (img, img[:, ::-1], img[y:y + m, x:x + m])]


def extract(feature_model, paths, batch=32):
    """Returns (n, 3, d) features: one per view."""
    out = []
    for i in range(0, len(paths), batch):
        x = np.stack([v for p in paths[i:i + batch] for v in views(cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB))])
        out.append(feature_model.predict(x, verbose=0).reshape(-1, 3, feature_model.output_shape[-1]))
        print(f'  features {min(i + batch, len(paths))}/{len(paths)}', flush=True)
    return np.concatenate(out)


def head_model(dim, num_classes):
    inp = tf.keras.Input(shape=(dim,))
    x = tf.keras.layers.Dense(256, activation='relu')(inp)
    x = tf.keras.layers.Dropout(0.4)(x)
    x = tf.keras.layers.Dense(128, activation='relu')(x)
    x = tf.keras.layers.Dropout(0.3)(x)
    return tf.keras.Model(inp, tf.keras.layers.Dense(num_classes, activation='softmax')(x))


def train(dataset_path, output_path, epochs=60):
    paths, labels, categories = list_files(dataset_path)
    (p_tr, y_tr), (p_va, y_va), (p_te, y_te) = split_files(paths, labels)
    print(f'{len(paths)} images, {len(categories)} classes {categories}; train {len(p_tr)} val {len(p_va)} test {len(p_te)}', flush=True)
    model, _ = build_mobilenet_model(len(categories), freeze_base=True)
    gap = next(l for l in model.layers if 'global_average_pooling' in l.name)
    fmodel = tf.keras.Model(model.inputs, gap.output)
    f_tr, f_va, f_te = (extract(fmodel, list(p)) for p in (p_tr, p_va, p_te))

    head = head_model(f_tr.shape[-1], len(categories))
    head.compile(optimizer=tf.keras.optimizers.Adam(1e-3), loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    w = compute_class_weight('balanced', classes=np.unique(y_tr), y=y_tr)
    head.fit(f_tr.reshape(-1, f_tr.shape[-1]), np.repeat(y_tr, 3), batch_size=64, epochs=epochs, verbose=2,
             validation_data=(f_va.reshape(-1, f_va.shape[-1]), np.repeat(y_va, 3)), class_weight=dict(enumerate(w)),
             callbacks=[tf.keras.callbacks.EarlyStopping(monitor='val_accuracy', patience=8, restore_best_weights=True),
                        tf.keras.callbacks.ReduceLROnPlateau(patience=3, factor=0.5, min_lr=1e-6)])

    probs = head.predict(f_te.reshape(-1, f_te.shape[-1]), verbose=0).reshape(len(p_te), 3, -1).mean(axis=1)
    accuracy = float((probs.argmax(axis=1) == y_te).mean())
    print(f'Test accuracy (3-view, as served): {accuracy:.4f}', flush=True)

    dense = [l for l in model.layers if isinstance(l, tf.keras.layers.Dense)]
    for dst, src in zip(dense, [l for l in head.layers if isinstance(l, tf.keras.layers.Dense)]):
        dst.set_weights(src.get_weights())
    model.save(output_path)
    meta = {'categories': categories, 'num_classes': len(categories), 'dataset_name': os.path.basename(os.path.normpath(dataset_path)),
            'dataset_size': int(len(paths)), 'test_size': int(len(p_te)), 'test_accuracy': accuracy,
            'architecture': 'MobileNetV2 Transfer Learning (frozen base, head trained on cached features)',
            'img_size': 224, 'input_scale': '[0,1] float32 RGB'}
    json.dump(meta, open(os.path.splitext(output_path)[0] + '_metadata.json', 'w'), indent=2)
    print(f'Model saved: {output_path}', flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--dataset', required=True)
    ap.add_argument('--output', default='ml/saved_models/waste_classifier_v4.h5')
    ap.add_argument('--epochs', type=int, default=60)
    a = ap.parse_args()
    train(a.dataset, a.output, a.epochs)
