
from pathlib import Path
from PIL import Image
from collections import Counter

DATASET_DIR = Path("dataset_validation")

splits = ["train", "val", "test"]
categories = ["Solar-Panel", "Not-Solar-Panel"]

for split in splits:
    print(f"\n========== {split.upper()} ==========")

    for category in categories:
        folder = DATASET_DIR / split / category
        image_paths = [
            p for p in folder.iterdir()
            if p.is_file()
        ]

        dimensions = Counter()
        invalid_images = []

        for path in image_paths:
            try:
                with Image.open(path) as image:
                    dimensions[image.size] += 1
            except Exception:
                invalid_images.append(path.name)

        print(f"\nCategory: {category}")
        print(f"Total images: {len(image_paths)}")
        print("Image dimensions:")

        for size, count in dimensions.most_common(10):
            print(f"  {size}: {count} images")

        print(f"Unreadable images: {len(invalid_images)}")

print("\nImage inspection completed.")
