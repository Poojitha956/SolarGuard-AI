
import os

DATASET_DIR = "dataset_ready"

SPLITS = ["train", "val", "test"]

IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp")

print("\nDATASET CLASS DISTRIBUTION")
print("=" * 65)

for split in SPLITS:

    split_path = os.path.join(DATASET_DIR, split)

    print(f"\n{split.upper()} DATASET")
    print("-" * 65)

    if not os.path.isdir(split_path):
        print(f"Folder not found: {split_path}")
        continue

    total = 0

    for class_name in sorted(os.listdir(split_path)):

        class_path = os.path.join(split_path, class_name)

        if not os.path.isdir(class_path):
            continue

        count = sum(
            1 for filename in os.listdir(class_path)
            if filename.lower().endswith(IMAGE_EXTENSIONS)
        )

        total += count

        print(f"{class_name:<25} {count:>5} images")

    print("-" * 65)
    print(f"{'TOTAL':<25} {total:>5} images")

print("\nDistribution check completed.")
