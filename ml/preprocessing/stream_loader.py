"""Low-memory dataset pipeline: images are decoded from disk per batch, never held in RAM all at once."""
import os
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from ml.preprocessing.augmentation import create_augmentation_layer

IMG_SIZE = 224
EXTS = ('.jpg', '.jpeg', '.png')


def list_files(dataset_path):
    categories = sorted(d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d)))
    paths, labels = [], []
    for idx, cat in enumerate(categories):
        folder = os.path.join(dataset_path, cat)
        for f in sorted(os.listdir(folder)):
            if f.lower().endswith(EXTS):
                paths.append(os.path.join(folder, f))
                labels.append(idx)
    return np.array(paths), np.array(labels), categories


def split_files(paths, labels, seed=42):
    p_tr, p_te, y_tr, y_te = train_test_split(paths, labels, test_size=0.15, random_state=seed, stratify=labels)
    p_tr, p_va, y_tr, y_va = train_test_split(p_tr, y_tr, test_size=0.15 / 0.85, random_state=seed, stratify=y_tr)
    return (p_tr, y_tr), (p_va, y_va), (p_te, y_te)


def _load(path, label):
    img = tf.io.decode_image(tf.io.read_file(path), channels=3, expand_animations=False)
    img = tf.image.resize(img, (IMG_SIZE, IMG_SIZE))
    return tf.cast(img, tf.float32) / 255.0, label


def make_dataset(paths, labels, batch_size=16, augment=False, shuffle=False):
    ds = tf.data.Dataset.from_tensor_slices((paths, labels))
    if shuffle:
        ds = ds.shuffle(len(paths), seed=42, reshuffle_each_iteration=True)
    ds = ds.map(_load, num_parallel_calls=4)
    ds = ds.batch(batch_size)
    if augment:
        aug = create_augmentation_layer()
        ds = ds.map(lambda x, y: (aug(x, training=True), y), num_parallel_calls=2)
    opts = tf.data.Options()
    opts.threading.private_threadpool_size = 4  # container caps thread creation
    return ds.prefetch(2).with_options(opts)
