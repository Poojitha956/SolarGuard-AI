
import json
from pathlib import Path

import tensorflow as tf
from sklearn.metrics import confusion_matrix, classification_report


MODEL_PATH = Path("ml_model/solar_validation_best.keras")
CLASS_NAMES_PATH = Path("ml_model/solar_validation_class_names.json")
TEST_DIR = Path("dataset_validation_caltech/test")

IMAGE_SIZE = (224, 224)

print("Loading validation model...")

model = tf.keras.models.load_model(str(MODEL_PATH))

with open(CLASS_NAMES_PATH, "r") as file:
    class_names = json.load(file)

print("Model loaded successfully!")
print("Classes:", class_names)


true_labels = []
predicted_labels = []
false_predictions = []


for actual_index, actual_class in enumerate(class_names):

    class_folder = TEST_DIR / actual_class

    image_paths = sorted([
        path for path in class_folder.iterdir()
        if path.suffix.lower() in [".jpg", ".jpeg", ".png"]
    ])

    print(f"\nTesting class: {actual_class}")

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

        
        THRESHOLD = 0.30

        predicted_index = 1 if score >= THRESHOLD else 0

        predicted_class = class_names[predicted_index]

        true_labels.append(actual_index)
        predicted_labels.append(predicted_index)

        if actual_index != predicted_index:

            false_predictions.append(
                (
                    image_path.name,
                    actual_class,
                    predicted_class,
                    score
                )
            )


print("\nCONFUSION MATRIX")

print(confusion_matrix(
    true_labels,
    predicted_labels,
    labels=[0, 1]
))


print("\nCLASSIFICATION REPORT")

print(classification_report(
    true_labels,
    predicted_labels,
    labels=[0, 1],
    target_names=class_names,
    zero_division=0
))


print("\nINCORRECT PREDICTIONS")

if false_predictions:

    for filename, actual, predicted, score in false_predictions:

        print(
            f"{filename} | "
            f"Actual: {actual} | "
            f"Predicted: {predicted} | "
            f"Solar score: {score:.4f}"
        )

else:

    print("No incorrect predictions.")


correct = sum(
    actual == predicted
    for actual, predicted in zip(true_labels, predicted_labels)
)

total = len(true_labels)

print("\nFINAL TEST RESULTS")
print("-------------------")
print("Total images:", total)
print("Correct predictions:", correct)
print("Incorrect predictions:", total - correct)

if total > 0:
    print("Accuracy:", f"{(correct / total) * 100:.2f}%")
