
from pathlib import Path
from PIL import Image

DATASET_DIR = Path(
    "external_datasets/caltech-101/101_ObjectCategories"
)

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

for category in CATEGORIES:
    folder = DATASET_DIR / category

    images = sorted(
        path for path in folder.iterdir()
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )

    print(f"\n{category}: {len(images)} images")

    for path in images[:3]:
        try:
            with Image.open(path) as image:
                print(f"  {path.name}: {image.size}")
        except Exception:
            print(f"  UNREADABLE: {path.name}")

print("\nCategory inspection completed.")
