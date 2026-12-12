
import os
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
    accuracy_score
)

# -------------------------------
# 1. Paths and settings
# -------------------------------

TEST_DIR = "dataset_ready/test"

MODEL_PATH = "ml_model/mobilenetv2_improved_best.keras"

CLASS_NAMES_PATH = "ml_model/class_names.txt"

REPORT_PATH = "results/improved_classification_report.txt"

CONFUSION_MATRIX_PATH = "results/improved_confusion_matrix.png"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16

VALID_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif")

os.makedirs("results", exist_ok=True)


# -------------------------------
# 2. Load class names
# -------------------------------

with open(CLASS_NAMES_PATH, "r") as file:
    class_names = [line.strip() for line in file if line.strip()]

print("\nCLASS NAMES:")
print(class_names)


# -------------------------------
# 3. Load model
# -------------------------------

print("\nLoading improved model...")

model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

print("Improved model loaded successfully.")


# -------------------------------
# 4. Collect test image paths
# -------------------------------

print("\nCollecting test images...")

image_paths = []
labels = []

for class_index, class_name in enumerate(class_names):

    class_folder = os.path.join(TEST_DIR, class_name)

    if not os.path.isdir(class_folder):
        raise FileNotFoundError(
            f"Class folder not found: {class_folder}"
        )

    for filename in sorted(os.listdir(class_folder)):

        if filename.lower().endswith(VALID_EXTENSIONS):

            image_path = os.path.join(class_folder, filename)

            image_paths.append(image_path)
            labels.append(class_index)

y_true = np.array(labels, dtype=np.int32)

print("Total test images:", len(image_paths))


# -------------------------------
# 5. Preprocess images
#    Same method as Flask API
# -------------------------------

def preprocess_image(image_path, label):

    image_bytes = tf.io.read_file(image_path)

    image = tf.io.decode_image(
        image_bytes,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(
        image,
        [224, 224],
        method="bilinear"
    )

    image = tf.cast(image, tf.float32)

    return image, label


test_dataset = tf.data.Dataset.from_tensor_slices(
    (image_paths, labels)
)

test_dataset = test_dataset.map(
    preprocess_image,
    num_parallel_calls=tf.data.AUTOTUNE
)

test_dataset = test_dataset.batch(BATCH_SIZE)

print("Test dataset prepared successfully.")


# -------------------------------
# 6. Predict test images
# -------------------------------

print("\nPredicting test images...")

predictions = model.predict(
    test_dataset,
    verbose=1
)

y_pred = np.argmax(predictions, axis=1)


# -------------------------------
# 7. Calculate accuracy
# -------------------------------

accuracy = accuracy_score(y_true, y_pred)

correct_predictions = np.sum(y_true == y_pred)

print("\n" + "=" * 50)
print("IMPROVED MODEL TEST RESULTS")
print("=" * 50)

print(f"\nTest Accuracy: {accuracy * 100:.2f}%")

print(f"Correct Predictions: {correct_predictions}")

print(f"Total Test Images: {len(y_true)}")


# -------------------------------
# 8. Classification report
# -------------------------------

report = classification_report(
    y_true,
    y_pred,
    labels=list(range(len(class_names))),
    target_names=class_names,
    zero_division=0
)

print("\nCLASSIFICATION REPORT")
print("=" * 50)

print(report)

with open(REPORT_PATH, "w") as file:

    file.write("IMPROVED MODEL TEST RESULTS\n")
    file.write("=" * 50 + "\n\n")

    file.write(f"Test Accuracy: {accuracy * 100:.2f}%\n")
    file.write(f"Correct Predictions: {correct_predictions}\n")
    file.write(f"Total Test Images: {len(y_true)}\n\n")

    file.write("CLASSIFICATION REPORT\n")
    file.write(report)

print(f"\nClassification report saved to: {REPORT_PATH}")


# -------------------------------
# 9. Confusion matrix
# -------------------------------

cm = confusion_matrix(
    y_true,
    y_pred,
    labels=list(range(len(class_names)))
)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=class_names
)

fig, ax = plt.subplots(figsize=(10, 8))

display.plot(
    ax=ax,
    cmap="Blues",
    xticks_rotation=45,
    values_format="d"
)

plt.title("Improved MobileNetV2 - Confusion Matrix")
plt.tight_layout()

plt.savefig(
    CONFUSION_MATRIX_PATH,
    dpi=300
)

plt.show()

print(f"\nConfusion matrix saved to: {CONFUSION_MATRIX_PATH}")


# -------------------------------
# 10. Check Snow (109).jpg
# -------------------------------

snow_image = os.path.join(
    TEST_DIR,
    "Snow-Covered",
    "Snow (109).jpg"
)

if snow_image in image_paths:

    image_index = image_paths.index(snow_image)

    predicted_index = y_pred[image_index]

    print("\nSNOW IMAGE CHECK")
    print("=" * 50)

    print("Image: Snow (109).jpg")
    print("Actual Class: Snow-Covered")
    print("Predicted Class:", class_names[predicted_index])

    print(
        "Confidence:",
        f"{predictions[image_index][predicted_index] * 100:.2f}%"
    )


print("\nEvaluation completed successfully!")
