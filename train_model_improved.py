
import os
import shutil
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import (
    EarlyStopping,
    ModelCheckpoint,
    ReduceLROnPlateau
)

# Configuration
DATASET_DIR = "dataset_ready"
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16
NUM_CLASSES = 6
SEED = 42

tf.keras.utils.set_random_seed(SEED)

os.makedirs("models", exist_ok=True)
os.makedirs("results", exist_ok=True)

# Load datasets
train_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(DATASET_DIR, "train"),
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    color_mode="rgb",
    shuffle=True,
    seed=SEED
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    os.path.join(DATASET_DIR, "val"),
    image_size=IMAGE_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="int",
    color_mode="rgb",
    shuffle=False
)

class_names = train_ds.class_names

if len(class_names) != NUM_CLASSES:
    raise ValueError("Expected six classes.")

if val_ds.class_names != class_names:
    raise ValueError("Training and validation classes do not match.")

print("\nCLASS NAMES:", class_names)

# Calculate class weights
labels = np.concatenate([
    y.numpy() for x, y in train_ds
])

counts = np.bincount(labels, minlength=NUM_CLASSES)

class_weights = {
    i: len(labels) / (NUM_CLASSES * counts[i])
    for i in range(NUM_CLASSES)
}

print("\nCLASS COUNTS:")
for i, name in enumerate(class_names):
    print(name, ":", counts[i])

print("\nCLASS WEIGHTS:")
print(class_weights)

# Optimize data loading
AUTOTUNE = tf.data.AUTOTUNE

train_ds = train_ds.prefetch(AUTOTUNE)
val_ds = val_ds.prefetch(AUTOTUNE)

# Data augmentation
data_augmentation = models.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.05),
    layers.RandomZoom(0.10)
], name="image_augmentation")

# MobileNetV2 base model
base_model = MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet"
)

base_model.trainable = False

# Build model
inputs = layers.Input(shape=(224, 224, 3))

x = data_augmentation(inputs)
x = layers.Rescaling(1.0 / 127.5, offset=-1)(x)

x = base_model(x, training=False)

x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.30)(x)

outputs = layers.Dense(
    NUM_CLASSES,
    activation="softmax"
)(x)

model = models.Model(inputs, outputs)

# Stage 1: Train classification head
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

stage1_path = "models/mobilenetv2_stage1_best.keras"

callbacks1 = [
    EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True
    ),
    ModelCheckpoint(
        stage1_path,
        monitor="val_loss",
        save_best_only=True,
        verbose=1
    ),
    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=0.00001,
        verbose=1
    )
]

print("\nSTAGE 1: TRAINING CLASSIFICATION HEAD")

history1 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=15,
    class_weight=class_weights,
    callbacks=callbacks1
)

# Load best stage 1 model
model = tf.keras.models.load_model(stage1_path)

# Stage 2: Fine-tune MobileNetV2
base_model = model.get_layer("mobilenetv2_1.00_224")
base_model.trainable = True

# Freeze earlier layers and all Batch Normalization layers
for layer in base_model.layers[:-30]:
    layer.trainable = False

for layer in base_model.layers[-30:]:
    if isinstance(layer, layers.BatchNormalization):
        layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.00001),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

stage2_path = "models/mobilenetv2_stage2_best.keras"

callbacks2 = [
    EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True
    ),
    ModelCheckpoint(
        stage2_path,
        monitor="val_loss",
        save_best_only=True,
        verbose=1
    ),
    ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=0.0000001,
        verbose=1
    )
]

print("\nSTAGE 2: FINE-TUNING LAST 30 LAYERS")

history2 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=12,
    class_weight=class_weights,
    callbacks=callbacks2
)

# Compare both models using validation loss
stage1_model = tf.keras.models.load_model(stage1_path)
stage2_model = tf.keras.models.load_model(stage2_path)

stage1_loss = stage1_model.evaluate(val_ds, verbose=0)[0]
stage2_loss = stage2_model.evaluate(val_ds, verbose=0)[0]

print("\nVALIDATION LOSS COMPARISON")
print("Stage 1:", round(stage1_loss, 4))
print("Stage 2:", round(stage2_loss, 4))

if stage2_loss < stage1_loss:
    best_model = stage2_model
    print("\nFine-tuned model selected.")
else:
    best_model = stage1_model
    print("\nStage 1 model selected.")

# Save improved model separately
best_model.save("models/mobilenetv2_improved_best.keras")
best_model.save("models/solar_fault_model_improved_final.keras")

with open("models/class_names.txt", "w") as file:
    file.write("\n".join(class_names))

# Plot training accuracy
train_accuracy = (
    history1.history["accuracy"] +
    history2.history["accuracy"]
)

val_accuracy = (
    history1.history["val_accuracy"] +
    history2.history["val_accuracy"]
)

plt.figure(figsize=(9, 5))
plt.plot(train_accuracy, label="Training Accuracy")
plt.plot(val_accuracy, label="Validation Accuracy")
plt.title("Improved MobileNetV2 Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.legend()
plt.tight_layout()
plt.savefig("results/improved_accuracy.png")
plt.close()

print("\nIMPROVED TRAINING COMPLETED")
print("Best model: models/mobilenetv2_improved_best.keras")
print("Final model: models/solar_fault_model_improved_final.keras")
print("Accuracy graph: results/improved_accuracy.png")
