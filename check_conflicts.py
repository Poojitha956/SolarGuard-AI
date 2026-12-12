
import os
import hashlib
from collections import defaultdict

SOURCE_DIR = "dataset"
hash_records = defaultdict(list)

for split in ["train", "val", "test"]:
    split_path = os.path.join(SOURCE_DIR, split)

    for class_name in sorted(os.listdir(split_path)):
        class_path = os.path.join(split_path, class_name)

        if not os.path.isdir(class_path):
            continue

        for root, _, files in os.walk(class_path):
            for filename in files:
                if filename.lower().endswith(
                    (".jpg", ".jpeg", ".png", ".bmp", ".webp")
                ):
                    path = os.path.join(root, filename)

                    sha = hashlib.sha256()
                    with open(path, "rb") as file:
                        for chunk in iter(
                            lambda: file.read(1024 * 1024), b""
                        ):
                            sha.update(chunk)

                    hash_records[sha.hexdigest()].append(
                        (split, class_name, path)
                    )

print("\nIMAGES WITH DIFFERENT CLASS LABELS")
print("=" * 50)

count = 0

for image_hash, records in hash_records.items():
    classes = set(record[1] for record in records)

    if len(classes) > 1:
        count += 1
        print(f"\nConflict {count}")
        for split, class_name, path in records:
            print(f"Split: {split} | Class: {class_name}")
            print(f"File: {path}")

print("\nTotal conflicting hashes:", count)
