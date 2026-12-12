
from pathlib import Path
from PIL import Image
from collections import Counter, defaultdict
import hashlib

DATASET_DIR = Path("dataset")

formats = Counter()
modes = Counter()
dimensions = Counter()
corrupted = []
hash_locations = defaultdict(list)

total_images = 0

extensions = {".jpg", ".jpeg", ".png", ".bmp"}

for split in ["train", "val", "test"]:
    split_path = DATASET_DIR / split

    print(f"\n========== {split.upper()} ==========")

    for class_dir in sorted(split_path.iterdir()):
        if not class_dir.is_dir():
            continue

        class_count = 0

        for image_path in class_dir.rglob("*"):
            if not image_path.is_file():
                continue

            if image_path.suffix.lower() not in extensions:
                continue

            total_images += 1
            class_count += 1

            try:
                with Image.open(image_path) as img:
                    img.verify()

                with Image.open(image_path) as img:
                    formats[img.format] += 1
                    modes[img.mode] += 1
                    dimensions[img.size] += 1

                file_hash = hashlib.sha256(
                    image_path.read_bytes()
                ).hexdigest()

                hash_locations[file_hash].append(
                    str(image_path)
                )

            except Exception as error:
                corrupted.append(
                    (str(image_path), str(error))
                )

        print(f"{class_dir.name}: {class_count} images")

duplicates = {
    file_hash: paths
    for file_hash, paths in hash_locations.items()
    if len(paths) > 1
}

print("\n========== AUDIT SUMMARY ==========")
print("Total images:", total_images)
print("Image formats:", dict(formats))
print("Color modes:", dict(modes))
print("Image dimensions:", dict(dimensions))
print("Corrupted images:", len(corrupted))
print("Exact duplicate groups:", len(duplicates))

if corrupted:
    print("\n========== CORRUPTED IMAGES ==========")
    for path, error in corrupted:
        print(path, error)

if duplicates:
    print("\n========== EXACT DUPLICATES ==========")
    for paths in duplicates.values():
        print("\nDuplicate group:")
        for path in paths:
            print(path)

print("\nDataset audit completed.")
