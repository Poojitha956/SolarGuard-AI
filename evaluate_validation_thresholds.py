
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import confusion_matrix


MODEL_PATH = Path("ml_model/solar_validation_best.keras")
CLASS_NAMES_PATH = Path("ml_model/solar_validation_class_names.json")
VAL_DIR = Path("dataset_validation_caltech/val")

IMAGE_SIZE = (224, 224)

THRESHOLDS = [
    0.10, 0.15, 0.20, 0.25, 0.30,
    0.50, 0.55, 0.60, 0.65, 0.70,
    0.75, 0.80, 0.85, 0.90
]

print("Loading validation model...")

model = tf.keras.models.load_model(str(MODEL_PATH))

with open(CLASS_NAMES_PATH, "r") as file:
    class_names = json.load(file)

print("Model loaded successfully!")
print("Classes:", class_names)

true_labels = []
solar_scores = []

for actual_index, actual_class in enumerate(class_names):

    class_folder = VAL_DIR / actual_class

    image_paths = sorted([
        path for path in class_folder.iterdir()
        if path.suffix.lower() in [".jpg", ".jpeg", ".png"]
    ])

    print(f"Processing {actual_class}: {len(image_paths)} images")

    for image_path in image_paths:

        image_bytes = tf.io.read_file(str(image_path))

        image = tf.image.decode_image(
            image_bytes,
            channels=3,
            expand_animations=False
        )

        image = tf.image.resize(
            image,
            IMAGE_SIZE,
            method="bilinear"
        )

        image_array = tf.expand_dims(image, axis=0)

        score = float(
            model.predict(image_array, verbose=0)[0][0]
        )

        true_labels.append(actual_index)
        solar_scores.append(score)

true_labels = np.array(true_labels)
solar_scores = np.array(solar_scores)

print("\nTHRESHOLD COMPARISON")
print("-" * 85)

print(
    f"{'Threshold':<12}"
    f"{'Correct':<12}"
    f"{'Accuracy':<12}"
    f"{'False Accept':<16}"
    f"{'False Reject':<16}"
)

print("-" * 85)

for threshold in THRESHOLDS:

    predicted_labels = (
        solar_scores >= threshold
    ).astype(int)

    matrix = confusion_matrix(
        true_labels,
        predicted_labels,
        labels=[0, 1]
    )

    tn, fp, fn, tp = matrix.ravel()

    total = len(true_labels)
    correct = tn + tp
    accuracy = (correct / total) * 100

    print(
        f"{threshold:<12.2f}"
        f"{correct:<12}"
        f"{accuracy:<12.2f}"
        f"{fp:<16}"
        f"{fn:<16}"
    )

print("\nVALIDATION SCORE RANGES")
print("-" * 40)

for actual_index, actual_class in enumerate(class_names):

    class_scores = solar_scores[
        true_labels == actual_index
    ]

    print(f"\n{actual_class}")
    print(f"Minimum solar score: {class_scores.min():.4f}")
    print(f"Maximum solar score: {class_scores.max():.4f}")
    print(f"Average solar score: {class_scores.mean():.4f}")

print("\nEvaluation completed!")
print("Validation images:", len(true_labels))
