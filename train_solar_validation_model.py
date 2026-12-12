
import json
from pathlib import Path

import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint


DATASET_DIR = Path("dataset_validation_caltech")
MODEL_DIR = Path("ml_model")
MODEL_DIR.mkdir(exist_ok=True)

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
EPOCHS = 15
SEED = 42

print("TensorFlow version:", tf.__version__)

train_dataset = tf.keras.utils.image_dataset_from_directory(
    DATASET_DIR / "train",
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    class_names=["Not-Solar-Panel", "Solar-Panel"],
    shuffle=True,
    seed=SEED
)

val_dataset = tf.keras.utils.image_dataset_from_directory(
    DATASET_DIR / "val",
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    class_names=["Not-Solar-Panel", "Solar-Panel"],
    shuffle=False
)

test_dataset = tf.keras.utils.image_dataset_from_directory(
    DATASET_DIR / "test",
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="binary",
    class_names=["Not-Solar-Panel", "Solar-Panel"],
    shuffle=False
)

print("\nClass names:", train_dataset.class_names)

AUTOTUNE = tf.data.AUTOTUNE

train_dataset = train_dataset.prefetch(AUTOTUNE)
val_dataset = val_dataset.prefetch(AUTOTUNE)
test_dataset = test_dataset.prefetch(AUTOTUNE)

base_model = MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet"
)

base_model.trainable = False

inputs = layers.Input(shape=(224, 224, 3))

x = layers.Rescaling(1.0 / 127.5, offset=-1)(inputs)

x = base_model(x, training=False)

x = layers.GlobalAveragePooling2D()(x)

x = layers.Dropout(0.3)(x)

outputs = layers.Dense(
    1,
    activation="sigmoid"
)(x)

model = models.Model(inputs, outputs)

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
    loss="binary_crossentropy",
    metrics=[
        "accuracy",
        tf.keras.metrics.Precision(name="precision"),
        tf.keras.metrics.Recall(name="recall")
    ]
)

model.summary()

checkpoint = ModelCheckpoint(
    str(MODEL_DIR / "solar_validation_best.keras"),
    monitor="val_loss",
    save_best_only=True,
    verbose=1
)

early_stopping = EarlyStopping(
    monitor="val_loss",
    patience=4,
    restore_best_weights=True
)

print("\nStarting training...")

history = model.fit(
    train_dataset,
    validation_data=val_dataset,
    epochs=EPOCHS,
    callbacks=[checkpoint, early_stopping]
)

print("\nEvaluating on the independent test dataset...")

best_model = tf.keras.models.load_model(
    MODEL_DIR / "solar_validation_best.keras"
)

results = best_model.evaluate(
    test_dataset,
    return_dict=True
)

print("\nTest results:")

for metric, value in results.items():
    print(f"{metric}: {value:.4f}")

with open(
    MODEL_DIR / "solar_validation_class_names.json",
    "w"
) as file:
    json.dump(
        ["Not-Solar-Panel", "Solar-Panel"],
        file,
        indent=4
    )

print("\nTraining and evaluation completed!")
