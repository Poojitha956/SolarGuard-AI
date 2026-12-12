
from pathlib import Path
from PIL import Image, ImageDraw
import math

DATASET_DIR = Path(
    "external_datasets/caltech-101/101_ObjectCategories"
)

OUTPUT_FILE = Path(
    "external_datasets/caltech_sample_contact_sheet.jpg"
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

columns = 5
cell_width = 220
cell_height = 180
rows = math.ceil(len(CATEGORIES) * 3 / columns)

sheet = Image.new(
    "RGB",
    (columns * cell_width, rows * cell_height),
    "white"
)

draw = ImageDraw.Draw(sheet)

index = 0

for category in CATEGORIES:
    folder = DATASET_DIR / category

    images = sorted(
        path for path in folder.iterdir()
        if path.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )

    for path in images[:3]:
        with Image.open(path) as original:
            image = original.convert("RGB")
            image.thumbnail((200, 140))

        x = (index % columns) * cell_width
        y = (index // columns) * cell_height

        sheet.paste(image, (x + 10, y + 5))

        draw.text(
            (x + 10, y + 150),
            f"{category}: {path.name}",
            fill="black"
        )

        index += 1

sheet.save(OUTPUT_FILE, quality=90)

print("Contact sheet created successfully!")
print("Images displayed:", index)
print("Saved at:", OUTPUT_FILE)
