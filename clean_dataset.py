
import os
import hashlib
import shutil
from collections import defaultdict

SOURCE_DIR = "dataset"
OUTPUT_DIR = "dataset_clean"

SPLITS = ["test", "train", "val"]
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")

if not os.path.isdir(SOURCE_DIR):
    raise FileNotFoundError("Original dataset folder not found.")

if os.path.exists(OUTPUT_DIR):
    raise FileExistsError(
        "dataset_clean already exists. Rename it before running this script."
    )

def get_hash(path):
    sha = hashlib.sha256()
    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()

records = []
hash_classes = defaultdict(set)

for split in SPLITS:
    split_path = os.path.join(SOURCE_DIR, split)

    if not os.path.isdir(split_path):
        raise FileNotFoundError(f"Missing folder: {split_path}")

    for class_name in sorted(os.listdir(split_path)):
        class_path = os.path.join(split_path, class_name)

        if not os.path.isdir(class_path):
            continue

        for root, _, files in os.walk(class_path):
            for filename in sorted(files):
                if filename.lower().endswith(IMAGE_EXTENSIONS):
                    source_path = os.path.join(root, filename)
                    image_hash = get_hash(source_path)

                    record = {
                        "split": split,
                        "class": class_name,
                        "source": source_path,
                        "relative": os.path.relpath(source_path, SOURCE_DIR),
                        "hash": image_hash
                    }

                    records.append(record)
                    hash_classes[image_hash].add(class_name)

# Find images with conflicting class labels.
conflicting_hashes = {
    image_hash
    for image_hash, classes in hash_classes.items()
    if len(classes) > 1
}

kept = defaultdict(int)
removed = defaultdict(int)
original = defaultdict(int)

os.makedirs(OUTPUT_DIR)

# Keep test images unchanged.
for record in records:
    if record["split"] == "test":
        destination = os.path.join(OUTPUT_DIR, record["relative"])
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        shutil.copy2(record["source"], destination)
        kept[("test", record["class"])] += 1
        original[("test", record["class"])] += 1

# Build the set of hashes already present in test.
test_hashes = {
    record["hash"]
    for record in records
    if record["split"] == "test"
}

# Keep training images only if they do not duplicate test images.
train_hashes = set()

for record in records:
    if record["split"] != "train":
        continue

    key = ("train", record["class"])
    original[key] += 1

    if record["hash"] in test_hashes:
        removed[key] += 1
        continue

    if record["hash"] in conflicting_hashes:
        removed[key] += 1
        continue

    destination = os.path.join(OUTPUT_DIR, record["relative"])
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    shutil.copy2(record["source"], destination)

    kept[key] += 1
    train_hashes.add(record["hash"])

# Keep validation images only if they do not duplicate test or training.
for record in records:
    if record["split"] != "val":
        continue

    key = ("val", record["class"])
    original[key] += 1

    if record["hash"] in test_hashes or record["hash"] in train_hashes:
        removed[key] += 1
        continue

    if record["hash"] in conflicting_hashes:
        removed[key] += 1
        continue

    destination = os.path.join(OUTPUT_DIR, record["relative"])
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    shutil.copy2(record["source"], destination)

    kept[key] += 1

# Create a report.
report_path = os.path.join(OUTPUT_DIR, "dataset_clean_report.txt")

with open(report_path, "w", encoding="utf-8") as report:
    report.write("SOLAR DATASET CLEANUP REPORT\n")
    report.write("=" * 45 + "\n\n")

    for split in SPLITS:
        report.write(f"\n{split.upper()}\n")
        report.write("-" * 30 + "\n")

        classes = sorted({
            record["class"]
            for record in records
            if record["split"] == split
        })

        for class_name in classes:
            key = (split, class_name)
            report.write(
                f"{class_name}: Original={original[key]}, "
                f"Kept={kept[key]}, Removed={removed[key]}\n"
            )

    report.write(
        f"\nConflicting image hashes: {len(conflicting_hashes)}\n"
    )
    report.write(
        "\nOriginal dataset was not modified.\n"
    )

print("\nDATASET CLEANUP COMPLETED")
print("=" * 40)

for split in SPLITS:
    print(f"\n{split.upper()}")

    classes = sorted({
        record["class"]
        for record in records
        if record["split"] == split
    })

    for class_name in classes:
        key = (split, class_name)
        print(
            f"{class_name}: "
            f"Original={original[key]}, "
            f"Kept={kept[key]}, "
            f"Removed={removed[key]}"
        )

print("\nConflicting image hashes:", len(conflicting_hashes))
print("Clean dataset created at:", OUTPUT_DIR)
print("Original dataset remains unchanged.")
print("Report saved at:", report_path)
