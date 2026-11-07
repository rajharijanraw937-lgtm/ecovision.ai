import tensorflow as tf

def create_augmentation_layer():
    """Data augmentation pipeline applied only during training."""
    return tf.keras.Sequential([
        tf.keras.layers.RandomFlip('horizontal'),
        tf.keras.layers.RandomRotation(0.15),
        tf.keras.layers.RandomZoom(0.1),
        tf.keras.layers.RandomBrightness(0.1, value_range=(0.0, 1.0)),
        tf.keras.layers.RandomContrast(0.1),
    ], name='augmentation')

def create_tf_dataset(images, labels, batch_size=32, augment=False, shuffle=True):
    """Create a tf.data.Dataset from numpy arrays."""
    dataset = tf.data.Dataset.from_tensor_slices((images, labels))
    if shuffle:
        dataset = dataset.shuffle(buffer_size=1000, seed=42)
    if augment:
        aug_layer = create_augmentation_layer()
        dataset = dataset.map(lambda x, y: (aug_layer(x, training=True), y),
                              num_parallel_calls=tf.data.AUTOTUNE)
    dataset = dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
    return dataset
