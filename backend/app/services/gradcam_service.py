
import os
import time
from functools import lru_cache

import numpy as np
import tensorflow as tf

from PIL import Image
from flask import current_app
from matplotlib import colormaps

from app.services.model_service import load_model_files


@lru_cache(maxsize=2)
def load_gradcam_components(model_path):

    start = time.perf_counter()

    model, _ = load_model_files()

    base_model = model.get_layer(
        "mobilenetv2_1.00_224"
    )

    last_conv_layer = base_model.get_layer(
        "Conv_1"
    )

    grad_model = tf.keras.Model(
        inputs=base_model.input,
        outputs=[
            last_conv_layer.output,
            base_model.output
        ]
    )

    augmentation = model.get_layer(
        "image_augmentation"
    )

    rescaling = model.get_layer(
        "rescaling"
    )

    pooling = model.get_layer(
        "global_average_pooling2d"
    )

    dropout = model.get_layer(
        "dropout"
    )

    classifier = model.get_layer(
        "dense"
    )

    print(
        f"[TIMING] Grad-CAM component loading: "
        f"{time.perf_counter() - start:.2f} seconds",
        flush=True
    )

    return (
        grad_model,
        augmentation,
        rescaling,
        pooling,
        dropout,
        classifier
    )


@tf.function(reduce_retracing=True)
def calculate_gradcam(
    input_array,
    class_index,
    grad_model,
    augmentation,
    rescaling,
    pooling,
    dropout,
    classifier
):

    with tf.GradientTape() as tape:

        x = augmentation(
            input_array,
            training=False
        )

        x = rescaling(x)

        conv_outputs, base_outputs = grad_model(x)

        tape.watch(conv_outputs)

        x = pooling(base_outputs)

        x = dropout(
            x,
            training=False
        )

        predictions = classifier(x)

        class_score = predictions[:, class_index]

    gradients = tape.gradient(
        class_score,
        conv_outputs
    )

    return conv_outputs, gradients


def generate_gradcam(image_path, predicted_class):

    total_start = time.perf_counter()

    model_path = current_app.config["MODEL_PATH"]

    start = time.perf_counter()

    (
        grad_model,
        augmentation,
        rescaling,
        pooling,
        dropout,
        classifier
    ) = load_gradcam_components(model_path)

    print(
        f"[TIMING] Grad-CAM component retrieval: "
        f"{time.perf_counter() - start:.2f} seconds",
        flush=True
    )

    start = time.perf_counter()

    image = Image.open(image_path).convert("RGB")
    image = image.resize((224, 224))

    image_array = np.asarray(
        image,
        dtype=np.float32
    )

    input_array = np.expand_dims(
        image_array,
        axis=0
    )

    print(
        f"[TIMING] Grad-CAM image preparation: "
        f"{time.perf_counter() - start:.2f} seconds",
        flush=True
    )

    class_names_path = current_app.config[
        "CLASS_NAMES_PATH"
    ]

    with open(class_names_path, "r") as file:
        class_names = [
            line.strip()
            for line in file
            if line.strip()
        ]

    if predicted_class not in class_names:
        raise ValueError("Predicted class not found.")

    class_index = class_names.index(predicted_class)

    start = time.perf_counter()

    conv_outputs, gradients = calculate_gradcam(
        tf.convert_to_tensor(input_array),
        tf.constant(class_index, dtype=tf.int32),
        grad_model,
        augmentation,
        rescaling,
        pooling,
        dropout,
        classifier
    )

    if gradients is None:
        raise ValueError(
            "Could not calculate Grad-CAM gradients."
        )

    print(
        f"[TIMING] Grad-CAM gradient calculation: "
        f"{time.perf_counter() - start:.2f} seconds",
        flush=True
    )

    start = time.perf_counter()

    pooled_gradients = tf.reduce_mean(
        gradients,
        axis=(0, 1, 2)
    )

    conv_outputs = conv_outputs[0]

    heatmap = tf.reduce_sum(
        conv_outputs * pooled_gradients,
        axis=-1
    )

    heatmap = tf.maximum(heatmap, 0)

    max_value = tf.reduce_max(heatmap)

    heatmap = heatmap / (
        max_value + tf.keras.backend.epsilon()
    )

    heatmap = heatmap.numpy()

    heatmap_image = Image.fromarray(
        np.uint8(heatmap * 255)
    )

    heatmap_image = heatmap_image.resize(
        (224, 224)
    )

    heatmap_array = np.asarray(
        heatmap_image,
        dtype=np.float32
    ) / 255.0

    colors = colormaps["jet"](
        heatmap_array
    )[:, :, :3]

    colors = np.uint8(colors * 255)

    original = np.asarray(
        image,
        dtype=np.float32
    )

    overlay = (
        0.6 * original +
        0.4 * colors
    )

    overlay = np.clip(
        overlay,
        0,
        255
    ).astype(np.uint8)

    output_filename = (
        "gradcam_" +
        os.path.splitext(os.path.basename(image_path))[0] +
        ".jpg"
    )

    output_path = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        output_filename
    )

    Image.fromarray(overlay).save(
        output_path,
        quality=95
    )

    print(
        f"[TIMING] Grad-CAM heatmap and saving: "
        f"{time.perf_counter() - start:.2f} seconds",
        flush=True
    )

    print(
        f"[TIMING] Total Grad-CAM time: "
        f"{time.perf_counter() - total_start:.2f} seconds",
        flush=True
    )

    return output_filename
