
import os
import numpy as np
import tensorflow as tf

from sklearn.metrics import classification_report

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

# Collect validation images
image_paths = []
labels = []

for class_index, class_name in enumerate(class_names):

    class_folder = os.path.join(DATASET_DIR, class_name)

    if not os.path.isdir(class_folder):
        raise FileNotFoundError(class_folder)

    for filename in sorted(os.listdir(class_folder)):

        if filename.lower().endswith(VALID_EXTENSIONS):

            image_paths.append(
                os.path.join(class_folder, filename)
            )

            labels.append(class_index)

y_true = np.array(labels)

# Preprocess validation images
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
        IMAGE_SIZE,
        method="bilinear"
    )

    image = tf.cast(image, tf.float32)

    return image, label


dataset = tf.data.Dataset.from_tensor_slices(
    (image_paths, labels)
)

dataset = dataset.map(
    preprocess_image,
    num_parallel_calls=tf.data.AUTOTUNE
)

dataset = dataset.batch(BATCH_SIZE)

# Compare both models
for model_name, model_path in MODEL_PATHS.items():

    print("\n" + "=" * 60)
    print(model_name)
    print("=" * 60)

    if not os.path.exists(model_path):
        print("Model file not found:", model_path)
        continue

    model = tf.keras.models.load_model(
        model_path,
        compile=False
    )

    predictions = model.predict(dataset, verbose=0)

    y_pred = np.argmax(predictions, axis=1)

    accuracy = np.mean(y_true == y_pred)

    print("\nValidation Accuracy:", round(accuracy * 100, 2), "%")

    print("\nCLASSIFICATION REPORT")

    print(
        classification_report(
            y_true,
            y_pred,
            labels=list(range(len(class_names))),
            target_names=class_names,
            zero_division=0
        )
    )

    del model

print("\nStage comparison completed.")
