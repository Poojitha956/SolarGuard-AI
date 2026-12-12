
import os
import numpy as np
import tensorflow as tf

DATASET_DIR = "dataset_ready/val"
CLASS_NAMES_PATH = "models/class_names.txt"

MODEL_PATHS = {
    "STAGE 1": "models/mobilenetv2_stage1_best.keras",
    "STAGE 2": "models/mobilenetv2_stage2_best.keras"
}

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16

VALID_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp")

with open(CLASS_NAMES_PATH, "r") as file:
    class_names = [line.strip() for line in file if line.strip()]

physical_index = class_names.index("Physical-Damage")

image_paths = []

for filename in sorted(
    os.listdir(os.path.join(DATASET_DIR, "Physical-Damage"))
):
    if filename.lower().endswith(VALID_EXTENSIONS):
        image_paths.append(
            os.path.join(
                DATASET_DIR,
                "Physical-Damage",
                filename
            )
        )

def preprocess_image(image_path):

    image_bytes = tf.io.read_file(image_path)

    image = tf.io.decode_image(
        image_bytes,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(
        image,
        IMAGE_SIZE,
        method="bilinear"
    )

    return tf.cast(image, tf.float32)

dataset = tf.data.Dataset.from_tensor_slices(image_paths)

dataset = dataset.map(
    preprocess_image,
    num_parallel_calls=tf.data.AUTOTUNE
)

dataset = dataset.batch(BATCH_SIZE)

for model_name, model_path in MODEL_PATHS.items():

    print("\n" + "=" * 65)
    print(model_name)
    print("=" * 65)

    model = tf.keras.models.load_model(
        model_path,
        compile=False
    )

    predictions = model.predict(dataset, verbose=0)

    correct = 0

    for i, probabilities in enumerate(predictions):

        predicted_index = int(np.argmax(probabilities))

        confidence = probabilities[predicted_index] * 100

        if predicted_index == physical_index:
            correct += 1

        status = (
            "CORRECT"
            if predicted_index == physical_index
            else "MISCLASSIFIED"
        )

        print("\nImage:", os.path.basename(image_paths[i]))
        print("Actual: Physical-Damage")
        print("Predicted:", class_names[predicted_index])
        print(f"Confidence: {confidence:.2f}%")
        print("Status:", status)

    print("\nCorrect:", correct, "/", len(image_paths))

    del model

print("\nInspection completed.")
