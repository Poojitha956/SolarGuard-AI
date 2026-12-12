
import os
import math
import matplotlib.pyplot as plt
from PIL import Image

DATASET_DIR = "dataset_ready/val"

CLASSES = ["Physical-Damage", "Bird-drop"]

EXTENSIONS = (".jpg", ".jpeg", ".png")

os.makedirs("results", exist_ok=True)

for class_name in CLASSES:

    folder = os.path.join(DATASET_DIR, class_name)

    filenames = sorted([
        f for f in os.listdir(folder)
        if f.lower().endswith(EXTENSIONS)
    ])

    columns = 4
    rows = math.ceil(len(filenames) / columns)

    fig, axes = plt.subplots(
        rows,
        columns,
        figsize=(16, rows * 3.5)
    )

    axes = axes.flatten()

    for index, filename in enumerate(filenames):

        image_path = os.path.join(folder, filename)

        image = Image.open(image_path).convert("RGB")

        axes[index].imshow(image)
        axes[index].set_title(filename, fontsize=8)
        axes[index].axis("off")

    for index in range(len(filenames), len(axes)):
        axes[index].axis("off")

    fig.suptitle(
        f"{class_name} - Complete Validation Images",
        fontsize=16
    )

    plt.tight_layout()

    output_path = os.path.join(
        "results",
        f"{class_name.lower()}_complete_grid.png"
    )

    plt.savefig(output_path, dpi=150)
    plt.close(fig)

    print("Saved:", output_path)

print("\nBoth image grids generated successfully.")
