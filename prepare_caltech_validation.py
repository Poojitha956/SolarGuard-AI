
import shutil
import numpy as np

from pathlib import Path
from PIL import Image
from sklearn.model_selection import train_test_split


SOURCE_DIR = Path("dataset_ready")
CALTECH_DIR = Path(
    "external_datasets/caltech-101/101_ObjectCategories"
)
OUTPUT_DIR = Path("dataset_validation_caltech")

CATEGORIES = [
    "airplanes",
    "bonsai",
    "butterfly",
    "camera",
    "car_side",
    "cellphone",
    "chair",
    "elephant",
    "sunflower",
    "laptop",
    "pizza",
    "stop_sign",
    "umbrella",
    "watch",
    "wheelchair",
]

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

TARGET_COUNTS = {
    "train": 619,
    "val": 156,
    "test": 95,
}

rng = np.random.default_rng(42)


def get_images(folder):
    return sorted(
        path for path in folder.rglob("*")
        if path.is_file()
        and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def check_destination_folders():
    for split in TARGET_COUNTS:
        for category in ["Solar-Panel", "Not-Solar-Panel"]:
            folder = OUTPUT_DIR / split / category

            folder.mkdir(parents=True, exist_ok=True)

            if any(folder.iterdir()):
                raise RuntimeError(
                    f"{folder} is not empty. "
                    "Please check it before continuing."
                )


def copy_solar_images(split):
    source_folder = SOURCE_DIR / split
    destination_folder = (
        OUTPUT_DIR / split / "Solar-Panel"
    )

    images = get_images(source_folder)

    if not images:
        raise ValueError(
            f"No solar images found in {source_folder}"
        )

    for image_path in images:
        new_name = (
            f"{image_path.parent.name}__{image_path.name}"
        )

        shutil.copy2(
            image_path,
            destination_folder / new_name
        )

    print(f"{split}: {len(images)} solar images copied")

    return len(images)


def collect_caltech_images():
    paths = []
    labels = []

    for category in CATEGORIES:
        folder = CALTECH_DIR / category

        if not folder.exists():
            raise FileNotFoundError(
                f"Missing Caltech category: {folder}"
            )

        images = get_images(folder)

        for image_path in images:
            try:
                with Image.open(image_path) as image:
                    image.verify()

                paths.append(image_path)
                labels.append(category)

            except Exception:
                print(f"Skipping unreadable image: {image_path}")

        print(f"{category}: {len(images)} images found")

    if not paths:
        raise ValueError("No valid Caltech images found.")

    return np.array(paths, dtype=object), np.array(labels)


def save_non_solar_images(paths, labels, split):
    destination_folder = (
        OUTPUT_DIR / split / "Not-Solar-Panel"
    )

    for image_path, category in zip(paths, labels):
        new_name = (
            f"{category}__{image_path.name}"
        )

        shutil.copy2(
            image_path,
            destination_folder / new_name
        )

    print(
        f"{split}: {len(paths)} non-solar images copied"
    )


def main():
    print("Checking destination folders...")

    check_destination_folders()

    print("\nCopying solar-panel images...")

    solar_counts = {}

    for split in TARGET_COUNTS:
        solar_counts[split] = copy_solar_images(split)

    if solar_counts != TARGET_COUNTS:
        raise ValueError(
            "Solar image counts do not match expected counts. "
            f"Found: {solar_counts}"
        )

    print("\nCollecting Caltech-101 images...")

    all_paths, all_labels = collect_caltech_images()

    print(f"\nTotal valid Caltech images: {len(all_paths)}")

    print("\nCreating separate stratified splits...")

    train_paths, remaining_paths, train_labels, remaining_labels = (
        train_test_split(
            all_paths,
            all_labels,
            train_size=TARGET_COUNTS["train"],
            random_state=42,
            stratify=all_labels
        )
    )

    test_paths, val_paths, test_labels, val_labels = (
        train_test_split(
            remaining_paths,
            remaining_labels,
            train_size=TARGET_COUNTS["test"],
            test_size=TARGET_COUNTS["val"],
            random_state=43,
            stratify=remaining_labels
        )
    )

    print("\nCopying non-solar images...")

    save_non_solar_images(
        train_paths, train_labels, "train"
    )

    save_non_solar_images(
        val_paths, val_labels, "val"
    )

    save_non_solar_images(
        test_paths, test_labels, "test"
    )

    print("\nFinal dataset counts:")

    for split, count in TARGET_COUNTS.items():
        print(
            f"{split}: "
            f"{count} solar + {count} non-solar"
        )

    print("\nCaltech validation dataset preparation completed!")


if __name__ == "__main__":
    main()
