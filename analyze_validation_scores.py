
import json
from pathlib import Path

import numpy as np
import tensorflow as tf


MODEL_PATH = Path("ml_model/solar_validation_best.keras")
CLASS_NAMES_PATH = Path("ml_model/solar_validation_class_names.json")
VAL_DIR = Path("dataset_validation_caltech/val")

IMAGE_SIZE = (224, 224)

print("Loading validation model...")

model = tf.keras.models.load_model(str(MODEL_PATH))

with open(CLASS_NAMES_PATH, "r") as file:
    class_names = json.load(file)

print("Model loaded successfully!")

results = {
    "Not-Solar-Panel": [],
    "Solar-Panel": []
}

for actual_class in class_names:

    class_folder = VAL_DIR / actual_class

    image_paths = sorted([
        path for path in class_folder.iterdir()
        if path.suffix.lower() in [".jpg", ".jpeg", ".png"]
    ])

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

        results[actual_class].append(
            (image_path.name, score)
        )


print("\nSOLAR SCORE SUMMARY")
print("-------------------")

for actual_class in class_names:

    scores = np.array([
        score for _, score in results[actual_class]
    ])

    print(f"\n{actual_class}")
    print("Image count:", len(scores))
    print(f"Minimum score: {scores.min():.4f}")
    print(f"Maximum score: {scores.max():.4f}")
    print(f"Average score: {scores.mean():.4f}")
    print(f"Median score: {np.median(scores):.4f}")


print("\nLOW-SCORING SOLAR PANEL IMAGES")
print("------------------------------")

solar_images = sorted(
    results["Solar-Panel"],
    key=lambda item: item[1]
)

for filename, score in solar_images[:10]:
    print(f"{filename}: {score:.4f}")


print("\nHIGH-SCORING NON-SOLAR IMAGES")
print("-----------------------------")

non_solar_images = sorted(
    results["Not-Solar-Panel"],
    key=lambda item: item[1],
    reverse=True
)

for filename, score in non_solar_images[:10]:
    print(f"{filename}: {score:.4f}")


print("\nUNCERTAIN-RANGE CANDIDATES (0.30 TO 0.70)")
print("------------------------------------------")

uncertain_count = 0

for actual_class in class_names:

    for filename, score in results[actual_class]:

        if 0.30 <= score <= 0.70:

            print(
                f"{filename} | "
                f"Actual: {actual_class} | "
                f"Solar score: {score:.4f}"
            )

            uncertain_count += 1

print("\nTotal uncertain-range candidates:", uncertain_count)
print("\nAnalysis completed!")
