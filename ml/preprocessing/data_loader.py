import os
import numpy as np
from pathlib import Path
import cv2
from sklearn.model_selection import train_test_split

CATEGORIES = ['cardboard', 'glass', 'metal', 'organic', 'paper', 'plastic', 'textile', 'trash']
IMG_SIZE = 224

def load_dataset(dataset_path, categories=None, max_per_class=None):
    """Load images from directory structure: dataset_path/category/image.jpg"""
    if categories is None:
        categories = [d for d in sorted(os.listdir(dataset_path))
                      if os.path.isdir(os.path.join(dataset_path, d))]
    images, labels = [], []
    class_map = {cat: idx for idx, cat in enumerate(categories)}

    for cat in categories:
        cat_path = os.path.join(dataset_path, cat)
        if not os.path.isdir(cat_path):
            continue
        files = [f for f in os.listdir(cat_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        if max_per_class:
            files = files[:max_per_class]
        for fname in files:
            img_path = os.path.join(cat_path, fname)
            img = cv2.imread(img_path)
            if img is None:
                continue
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
            images.append(img)
            labels.append(class_map[cat])

    return np.array(images, dtype=np.float32) / 255.0, np.array(labels), categories

def split_dataset(images, labels, test_size=0.15, val_size=0.15, seed=42):
    X_train, X_test, y_train, y_test = train_test_split(
        images, labels, test_size=test_size, random_state=seed, stratify=labels)
    val_ratio = val_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train, y_train, test_size=val_ratio, random_state=seed, stratify=y_train)
    return (X_train, y_train), (X_val, y_val), (X_test, y_test)

def get_class_weights(labels):
    from sklearn.utils.class_weight import compute_class_weight
    classes = np.unique(labels)
    weights = compute_class_weight('balanced', classes=classes, y=labels)
    return dict(zip(classes, weights))
