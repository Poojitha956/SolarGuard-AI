
import os
import hashlib
import shutil
import random
from collections import defaultdict

SOURCE_DIR = "dataset"
OUTPUT_DIR = "dataset_ready"
SPLITS = ["train", "val", "test"]
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
RANDOM_SEED = 42
VALIDATION_RATIO = 0.20

if not os.path.isdir(SOURCE_DIR):
    raise FileNotFoundError("Original dataset folder not found.")

if os.path.exists(OUTPUT_DIR):
    raise FileExistsError(
        "dataset_ready already exists. Rename it before running this script."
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

                    record = {
                        "split": split,
                        "class": class_name,
                        "source": source_path,
                        "hash": get_hash(source_path),
                        "filename": filename
                    }

                    records.append(record)
                    hash_classes[record["hash"]].add(class_name)

classes = sorted({
    record["class"]
    for record in records
})

for split in SPLITS:
    split_classes = {
        record["class"]
        for record in records
        if record["split"] == split
    }

    if split_classes != set(classes):
        raise ValueError(
            f"Class folders do not match in {split}. Check the dataset."
        )

conflicting_hashes = {
    image_hash
    for image_hash, labels in hash_classes.items()
    if len(labels) > 1
}

test_hashes = {
    record["hash"]
    for record in records
    if record["split"] == "test"
}

# Preserve every original test image.
os.makedirs(OUTPUT_DIR)

for record in records:
    if record["split"] == "test":
        destination = os.path.join(
            OUTPUT_DIR,
            "test",
            record["class"],
            record["filename"]
        )

        os.makedirs(os.path.dirname(destination), exist_ok=True)
        shutil.copy2(record["source"], destination)

# Prepare unique training and validation candidates.
unique_by_class = defaultdict(dict)
removed_test = defaultdict(int)
removed_conflict = defaultdict(int)
removed_duplicate = defaultdict(int)

for record in records:
    if record["split"] not in ["train", "val"]:
        continue

    image_hash = record["hash"]
    class_name = record["class"]

    if image_hash in test_hashes:
        removed_test[class_name] += 1
        continue

    if image_hash in conflicting_hashes:
        removed_conflict[class_name] += 1
        continue

    if image_hash in unique_by_class[class_name]:
        removed_duplicate[class_name] += 1
        continue

    unique_by_class[class_name][image_hash] = record

# Create a reproducible stratified 80:20 split.
rng = random.Random(RANDOM_SEED)

counts = defaultdict(int)
summary = []

for class_name in classes:
    candidates = list(unique_by_class[class_name].values())

    if len(candidates) < 2:
        raise ValueError(
            f"Not enough unique images in class {class_name} "
            "to create train and validation sets."
        )

    rng.shuffle(candidates)

    val_count = max(1, round(len(candidates) * VALIDATION_RATIO))
    val_count = min(val_count, len(candidates) - 1)

    validation_records = candidates[:val_count]
    training_records = candidates[val_count:]

    for split, selected in [
        ("train", training_records),
        ("val", validation_records)
    ]:
        for index, record in enumerate(selected):
            destination_name = (
                f"{record['split']}_{index}_{record['filename']}"
            )

            destination = os.path.join(
                OUTPUT_DIR,
                split,
                class_name,
                destination_name
            )

            os.makedirs(os.path.dirname(destination), exist_ok=True)
            shutil.copy2(record["source"], destination)
            counts[(split, class_name)] += 1

    summary.append({
        "class": class_name,
        "pool": len(candidates),
        "train": len(training_records),
        "val": len(validation_records)
    })

# Count preserved test images.
for record in records:
    if record["split"] == "test":
        counts[("test", record["class"])] += 1

# Save report.
report_path = os.path.join(
    OUTPUT_DIR,
    "dataset_ready_report.txt"
)

with open(report_path, "w", encoding="utf-8") as report:
    report.write("FINAL DATASET PREPARATION REPORT\n")
    report.write("=" * 45 + "\n\n")

    for item in summary:
        report.write(
            f"{item['class']}: "
            f"Unique pool={item['pool']}, "
            f"Train={item['train']}, "
            f"Validation={item['val']}\n"
        )

    report.write("\nTEST SET\n")
    report.write("-" * 30 + "\n")

    for class_name in classes:
        report.write(
            f"{class_name}: "
            f"{counts[('test', class_name)]}\n"
        )

    report.write("\nREMOVAL SUMMARY\n")
    report.write("-" * 30 + "\n")

    for class_name in classes:
        report.write(
            f"{class_name}: "
            f"Test duplicates={removed_test[class_name]}, "
            f"Label conflicts={removed_conflict[class_name]}, "
            f"Other duplicates={removed_duplicate[class_name]}\n"
        )

    report.write(
        f"\nConflicting image groups: {len(conflicting_hashes)}\n"
    )
    report.write("Original dataset was not modified.\n")

print("\nFINAL DATASET PREPARATION COMPLETED")
print("=" * 50)

for item in summary:
    print(
        f"{item['class']}: "
        f"Pool={item['pool']}, "
        f"Train={item['train']}, "
        f"Val={item['val']}"
    )

print("\nTEST SET")

for class_name in classes:
    print(
        f"{class_name}: "
        f"{counts[('test', class_name)]}"
    )

print("\nConflicting image groups:", len(conflicting_hashes))
print("Final dataset folder:", OUTPUT_DIR)
print("Report:", report_path)
print("Original dataset remains unchanged.")
