
from pathlib import Path
from PIL import Image

DATASET_DIR = Path("dataset_validation_caltech")

SPLITS = ["train", "val", "test"]
CATEGORIES = ["Solar-Panel", "Not-Solar-Panel"]

EXTENSIONS = {".jpg", ".jpeg", ".png"}

for split in SPLITS:
    print(f"\n{split.upper()}")

    for category in CATEGORIES:
        folder = DATASET_DIR / split / category

        images = [
            path for path in folder.iterdir()
            if path.is_file()
            and path.suffix.lower() in EXTENSIONS
        ]

        invalid = []

        for image_path in images:
            try:
                with Image.open(image_path) as image:
                    image.verify()
            except Exception:
                invalid.append(image_path.name)

        print(f"{category}: {len(images)} images")
        print(f"Unreadable images: {len(invalid)}")

print("\nDataset verification completed!")
