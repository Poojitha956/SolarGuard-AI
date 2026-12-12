
import os
import time
import threading

import numpy as np
import tensorflow as tf
import cv2

from flask import current_app


_model = None
_class_names = None
_validation_model = None

_model_lock = threading.Lock()
_validation_lock = threading.Lock()


def load_model_files():
    global _model, _class_names

    if _model is not None:
        return _model, _class_names

    with _model_lock:
        if _model is not None:
            return _model, _class_names

        start_time = time.perf_counter()

        model_path = current_app.config["MODEL_PATH"]
        class_names_path = current_app.config["CLASS_NAMES_PATH"]

        if not os.path.exists(model_path):
            raise FileNotFoundError("Trained model file not found.")

        if not os.path.exists(class_names_path):
            raise FileNotFoundError("Class names file not found.")

        print("[TIMING] Loading MobileNetV2 fault detection model...")

        loaded_model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        with open(class_names_path, "r") as file:
            class_names = [
                line.strip()
                for line in file
                if line.strip()
            ]

        if loaded_model.output_shape[-1] != len(class_names):
            raise ValueError(
                "Model output count does not match class names."
            )

        _model = loaded_model
        _class_names = class_names

        loading_time = time.perf_counter() - start_time

        print(
            f"[TIMING] Fault detection model loading: "
            f"{loading_time:.2f} seconds"
        )

    return _model, _class_names


def load_validation_model():
    global _validation_model

    if _validation_model is not None:
        return _validation_model

    with _validation_lock:
        if _validation_model is not None:
            return _validation_model

        model_path = current_app.config[
            "SOLAR_VALIDATION_MODEL_PATH"
        ]

        if not os.path.exists(model_path):
            raise FileNotFoundError(
                "Solar validation model file not found."
            )

        print("[TIMING] Loading solar validation model...")

        start_time = time.perf_counter()

        loaded_model = tf.keras.models.load_model(
            model_path,
            compile=False
        )

        _validation_model = loaded_model

        loading_time = time.perf_counter() - start_time

        print(
            f"[TIMING] Solar validation model loading: "
            f"{loading_time:.2f} seconds"
        )

    return _validation_model


def check_image_blur(image_path):
    image = cv2.imread(image_path)

    if image is None:
        return False, 0.0

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    blur_score = cv2.Laplacian(
        gray,
        cv2.CV_64F
    ).var()

    print(
        f"[IMAGE QUALITY] Blur score: {blur_score:.2f}"
    )

    return True, float(blur_score)


def prepare_image(image_path):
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

    image_array = tf.cast(
        image,
        tf.float32
    )

    image_array = tf.expand_dims(
        image_array,
        axis=0
    )

    return image_array


def validate_solar_image(image_path):
    model = load_validation_model()

    preprocessing_start = time.perf_counter()

    image_array = prepare_image(image_path)

    preprocessing_time = (
        time.perf_counter() - preprocessing_start
    )

    print(
        f"[TIMING] Validation preprocessing: "
        f"{preprocessing_time:.2f} seconds"
    )

    inference_start = time.perf_counter()

    output = model(
        image_array,
        training=False
    )

    score = float(
        np.asarray(output)[0][0]
    )

    inference_time = time.perf_counter() - inference_start

    print(
        f"[TIMING] Solar validation inference: "
        f"{inference_time:.2f} seconds"
    )

    if score < 0.25:
        status = "rejected"
    elif score < 0.75:
        status = "uncertain"
    else:
        status = "accepted"

    print(
        f"[VALIDATION] Solar-panel score: {score:.4f}"
    )

    print(
        f"[VALIDATION] Status: {status}"
    )

    return status, score


def predict_image(image_path):

    retrieval_start = time.perf_counter()

    model, class_names = load_model_files()

    retrieval_time = time.perf_counter() - retrieval_start

    print(
        f"[TIMING] Model retrieval: "
        f"{retrieval_time:.2f} seconds"
    )

    preprocessing_start = time.perf_counter()

    image_array = prepare_image(image_path)

    preprocessing_time = (
        time.perf_counter() - preprocessing_start
    )

    print(
        f"[TIMING] Prediction image preprocessing: "
        f"{preprocessing_time:.2f} seconds"
    )

    inference_start = time.perf_counter()

    predictions = np.asarray(
        model(
            image_array,
            training=False
        )
    )

    inference_time = time.perf_counter() - inference_start

    print(
        f"[TIMING] MobileNetV2 inference: "
        f"{inference_time:.2f} seconds"
    )

    print("\n[PREDICTION DETAILS]")

    for index in np.argsort(predictions[0])[::-1]:
        print(
            f"{class_names[int(index)]}: "
            f"{float(predictions[0][index]) * 100:.2f}%"
        )

    print("[END PREDICTION DETAILS]\n")

    predicted_index = int(
        np.argmax(predictions[0])
    )

    confidence = float(
        predictions[0][predicted_index]
    )

    predicted_class = class_names[predicted_index]

    return predicted_class, confidence
