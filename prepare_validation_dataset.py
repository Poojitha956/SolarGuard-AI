
import os
import shutil
import numpy as np
from pathlib import Path
from PIL import Image
from tensorflow.keras.datasets import cifar100

# Project folders
SOURCE_DIR = Path("dataset_ready")
OUTPUT_DIR = Path("dataset_validation")

SPLITS = ["train", "val", "test"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

rng = np.random.default_rng(42)


def get_images(folder):
    return [
        path for path in folder.rglob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]


def copy_solar_images(split):
    source_folder = SOURCE_DIR / split
    destination_folder = OUTPUT_DIR / split / "Solar-Panel"

    images = get_images(source_folder)

    if not images:
        raise ValueError(f"No solar images found in {source_folder}")

    for image_path in images:
        new_name = f"{image_path.parent.name}__{image_path.name}"
        shutil.copy2(image_path, destination_folder / new_name)

    print(f"{split}: {len(images)} solar-panel images copied")

    return len(images)


def save_non_solar_images(images, labels, indices, split):
    destination_folder = OUTPUT_DIR / split / "Not-Solar-Panel"

    for count, index in enumerate(indices, start=1):
        image = Image.fromarray(images[index])
        image.save(destination_folder / f"non_solar_{count:04d}.png")

    print(f"{split}: {len(indices)} non-solar images saved")


def main():
    print("Checking dataset folders...")

    for split in SPLITS:
        for category in ["Solar-Panel", "Not-Solar-Panel"]:
            folder = OUTPUT_DIR / split / category
            folder.mkdir(parents=True, exist_ok=True)

            if any(folder.iterdir()):
                raise RuntimeError(
                    f"{folder} is not empty. Stop and check the folder."
                )

    print("\nCopying solar-panel images...")

    solar_counts = {}

    for split in SPLITS:
        solar_counts[split] = copy_solar_images(split)

    print("\nLoading CIFAR-100...")

    (x_train, y_train), (x_test, y_test) = cifar100.load_data()

    train_labels = y_train.flatten()
    test_labels = y_test.flatten()

    # All CIFAR-100 categories are used as preliminary
    # non-solar examples.
    train_pool = np.arange(len(x_train))
    test_pool = np.arange(len(x_test))

    rng.shuffle(train_pool)
    rng.shuffle(test_pool)

    train_count = solar_counts["train"]
    val_count = solar_counts["val"]
    test_count = solar_counts["test"]

    if len(train_pool) < train_count + val_count:
        raise ValueError("Not enough CIFAR-100 training images.")

    if len(test_pool) < test_count:
        raise ValueError("Not enough CIFAR-100 testing images.")

    train_indices = train_pool[:train_count]
    val_indices = train_pool[train_count:train_count + val_count]
    test_indices = test_pool[:test_count]

    print("\nSaving non-solar images...")

    save_non_solar_images(
        x_train, train_labels, train_indices, "train"
    )

    save_non_solar_images(
        x_train, train_labels, val_indices, "val"
    )

    save_non_solar_images(
        x_test, test_labels, test_indices, "test"
    )

    print("\nDataset preparation completed!")

    for split in SPLITS:
        print(
            f"{split}: "
            f"{solar_counts[split]} solar, "
            f"{solar_counts[split]} non-solar"
        )


if __name__ == "__main__":
    main()
