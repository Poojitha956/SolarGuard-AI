
import random

from pathlib import Path
from PIL import Image, ImageDraw

DATASET_DIR = Path("dataset_validation_caltech")
OUTPUT_DIR = DATASET_DIR / "contact_sheets"

SPLITS = ["train", "val", "test"]

CATEGORIES = [
    "Solar-Panel",
    "Not-Solar-Panel"
]

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

SAMPLE_COUNT = 8
random.seed(42)


def create_contact_sheet(split, category):
    folder = DATASET_DIR / split / category

    images = [
        path for path in folder.iterdir()
        if path.is_file()
        and path.suffix.lower() in IMAGE_EXTENSIONS
    ]

    if len(images) < SAMPLE_COUNT:
        raise ValueError(f"Not enough images in {folder}")

    selected = random.sample(images, SAMPLE_COUNT)

    cell_width = 250
    cell_height = 220
    columns = 4
    rows = 2

    sheet = Image.new(
        "RGB",
        (columns * cell_width, rows * cell_height),
        "white"
    )

    draw = ImageDraw.Draw(sheet)

    for index, image_path in enumerate(selected):
        try:
            with Image.open(image_path) as image:
                image = image.convert("RGB")
                image.thumbnail((230, 175))

            x = (index % columns) * cell_width
            y = (index // columns) * cell_height

            image_x = x + (cell_width - image.width) // 2
            image_y = y + 5

            sheet.paste(image, (image_x, image_y))

            draw.text(
                (x + 8, y + 185),
                image_path.name[:32],
                fill="black"
            )

        except Exception as error:
            print(f"Could not open {image_path}: {error}")

    output_name = f"{split}_{category}.jpg"

    sheet.save(OUTPUT_DIR / output_name)

    print(f"Created: {output_name}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for split in SPLITS:
        for category in CATEGORIES:
            create_contact_sheet(split, category)

    print("\nAll six contact sheets created successfully!")


if __name__ == "__main__":
    main()
