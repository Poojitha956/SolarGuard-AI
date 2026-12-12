
from pathlib import Path
from PIL import Image
from collections import Counter

DATASET_DIR = Path("dataset_validation_caltech")

for split in ["train", "val", "test"]:
    print(f"\n{split.upper()}")

    for category in ["Solar-Panel", "Not-Solar-Panel"]:
        folder = DATASET_DIR / split / category

        dimensions = Counter()

        for image_path in folder.iterdir():
            if image_path.suffix.lower() not in {
                ".jpg", ".jpeg", ".png"
            }:
                continue

            try:
                with Image.open(image_path) as image:
                    dimensions[image.size] += 1
            except Exception:
                continue

        print(f"\n{category}")

        for size, count in dimensions.most_common(10):
            print(f"{size}: {count} images")

        print(f"Unique dimensions: {len(dimensions)}")
