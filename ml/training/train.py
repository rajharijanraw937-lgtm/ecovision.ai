"""
EcoVision AI – Model Training Script

Usage:
    python3 -m ml.training.train --dataset ml/datasets/trashnet --epochs 15

Streams images from disk so it fits in ~2 GB RAM. See ml/README_DATASET.md for the dataset.
"""
import argparse
import os
import json
import tensorflow as tf
from sklearn.utils.class_weight import compute_class_weight
import numpy as np
from ml.preprocessing.stream_loader import list_files, split_files, make_dataset
from ml.training.model_builder import build_mobilenet_model, unfreeze_top_layers


def train(dataset_path, output_path, epochs=15, fine_tune_epochs=8, batch_size=16):
    tf.config.threading.set_intra_op_parallelism_threads(4)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    paths, labels, categories = list_files(dataset_path)
    print(f"Loaded {len(paths)} images across {len(categories)} categories: {categories}", flush=True)
    (p_tr, y_tr), (p_va, y_va), (p_te, y_te) = split_files(paths, labels)
    print(f"Train: {len(p_tr)}, Val: {len(p_va)}, Test: {len(p_te)}", flush=True)

    weights = compute_class_weight('balanced', classes=np.unique(y_tr), y=y_tr)
    class_weights = dict(enumerate(weights))
    train_ds = make_dataset(p_tr, y_tr, batch_size, augment=True, shuffle=True)
    val_ds = make_dataset(p_va, y_va, batch_size)
    test_ds = make_dataset(p_te, y_te, batch_size)

    model, base_model = build_mobilenet_model(len(categories), freeze_base=True)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-3),
                  loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor='val_accuracy', patience=4, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(patience=2, factor=0.5, min_lr=1e-6),
    ]
    print("Phase 1: training classification head", flush=True)
    model.fit(train_ds, validation_data=val_ds, epochs=epochs, class_weight=class_weights,
              callbacks=callbacks, verbose=2)

    print("Phase 2: fine-tuning top layers", flush=True)
    unfreeze_top_layers(base_model)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),
                  loss='sparse_categorical_crossentropy', metrics=['accuracy'])
    model.fit(train_ds, validation_data=val_ds, epochs=fine_tune_epochs, class_weight=class_weights,
              callbacks=callbacks, verbose=2)

    _, accuracy = model.evaluate(test_ds, verbose=0)
    print(f"Test accuracy: {accuracy:.4f} ({accuracy*100:.1f}%)", flush=True)
    model.save(output_path)
    metadata = {
        'categories': categories, 'num_classes': len(categories),
        'dataset_name': os.path.basename(os.path.normpath(dataset_path)),  # was hardcoded 'TrashNet' even for merged datasets
        'dataset_size': int(len(paths)), 'test_size': int(len(p_te)),
        'test_accuracy': float(accuracy), 'architecture': 'MobileNetV2 Transfer Learning',
        'img_size': 224, 'input_scale': '[0,1] float32 RGB',
    }
    with open(output_path.replace('.h5', '_metadata.json'), 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"Model saved: {output_path}", flush=True)
    return accuracy


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', default='ml/datasets/trashnet')
    parser.add_argument('--output', default='ml/saved_models/waste_classifier.h5')
    parser.add_argument('--epochs', type=int, default=15)
    parser.add_argument('--fine-tune-epochs', type=int, default=8)
    parser.add_argument('--batch-size', type=int, default=16)
    args = parser.parse_args()
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    train(args.dataset, args.output, args.epochs, args.fine_tune_epochs, args.batch_size)
