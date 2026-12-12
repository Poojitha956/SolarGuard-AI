
import os
import numpy as np
import tensorflow as tf

TEST_DIR = "dataset_ready/test/Snow-Covered"
MODEL_PATH = "models/mobilenetv2_improved_best.keras"
CLASS_NAMES_PATH = "models/class_names.txt"

# Load trained model
model = tf.keras.models.load_model(
    MODEL_PATH,
    compile=False
)

# Load class names
with open(CLASS_NAMES_PATH, "r") as file:
    class_names = [
        line.strip()
        for line in file
        if line.strip()
    ]

# Get test images
files = sorted([
    f for f in os.listdir(TEST_DIR)
    if f.lower().endswith((".jpg", ".jpeg", ".png"))
])

correct = 0

print("\nSNOW-COVERED TEST RESULTS")
print("=" * 90)
print(
    f"{'IMAGE':25} "
    f"{'PREDICTED CLASS':22} "
    f"{'CONFIDENCE':14} "
    f"{'RESULT'}"
)
print("-" * 90)

for filename in files:

    image_path = os.path.join(TEST_DIR, filename)

    # Read and decode image
    image_bytes = tf.io.read_file(image_path)

    image = tf.io.decode_image(
        image_bytes,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    # Resize using TensorFlow bilinear interpolation
    image = tf.image.resize(
        image,
        [224, 224],
        method="bilinear"
    )

    image_array = tf.cast(
        image,
        tf.float32
    )

    image_array = tf.expand_dims(
        image_array,
        axis=0
    )

    # Predict
    predictions = model.predict(
        image_array,
        verbose=0
    )[0]

    predicted_index = int(
        np.argmax(predictions)
    )

    predicted_class = class_names[predicted_index]

    confidence = float(
        predictions[predicted_index]
    ) * 100

    # Check result
    if predicted_class == "Snow-Covered":
        result = "CORRECT"
        correct += 1
    else:
        result = "WRONG"

    print(
        f"{filename:25} "
        f"{predicted_class:22} "
        f"{confidence:10.2f}% "
        f"{result}"
    )

# Final summary
total = len(files)
wrong = total - correct

print("-" * 90)
print(f"TOTAL IMAGES: {total}")
print(f"CORRECT: {correct}")
print(f"WRONG: {wrong}")

if total > 0:
    print(f"ACCURACY: {correct / total * 100:.2f}%")
