import tensorflow as tf

def build_mobilenet_model(num_classes, img_size=224, freeze_base=True):
    """
    MobileNetV2 transfer learning model for waste classification.
    Uses ImageNet pretrained weights for feature extraction.
    """
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=(img_size, img_size, 3),
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = not freeze_base

    inputs = tf.keras.Input(shape=(img_size, img_size, 3))
    # inputs arrive in [0,1]; MobileNetV2 was pretrained on [-1,1]
    x = tf.keras.layers.Rescaling(2.0, offset=-1.0)(inputs)
    x = base_model(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    x = tf.keras.layers.Dense(256, activation='relu')(x)
    x = tf.keras.layers.Dropout(0.4)(x)
    x = tf.keras.layers.Dense(128, activation='relu')(x)
    x = tf.keras.layers.Dropout(0.3)(x)
    outputs = tf.keras.layers.Dense(num_classes, activation='softmax')(x)

    model = tf.keras.Model(inputs, outputs, name='waste_classifier_mobilenetv2')
    return model, base_model

def unfreeze_top_layers(base_model, num_layers=20):
    """Fine-tune the top N layers of the base model."""
    base_model.trainable = True
    for layer in base_model.layers[:-num_layers]:
        layer.trainable = False
    return base_model
