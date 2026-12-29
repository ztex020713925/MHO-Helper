"""Extract only the navigation icons common to all map languages."""
from pathlib import Path
import cv2 as cv
import numpy as np


def build(screenshots, output):
    templates = {}
    for page, name, centers in [
        ("intel", "20261229_202150_853.png", [(94, 180), (55, 300)]),
        ("priority", "20261230_025024_949.png", [(55, 180), (94, 300)]),
        ("region", "20261229_223738_948.png", [(54, 276), (94, 400)]),
    ]:
        path = screenshots / name
        image = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_GRAYSCALE)
        if image is None:
            raise ValueError(f"Cannot read map reference: {path}")
        image = cv.resize(image, (2454, 1110), interpolation=cv.INTER_AREA)
        templates[page + "_centers"] = centers
        templates[page] = np.stack([image[y-36:y+36, x-36:x+36] for x, y in centers])
        if page == "priority":
            # Keep the right side of the selected paw visible even when
            # the in-game pointer overlaps the left edge of the icon.
            top, bottom = templates[page]
            templates[page] = np.stack([top[:, 12:60], bottom[:, 24:]])
    np.savez_compressed(output, **templates)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    build(root / "screenshots", root / "map_icons.npz")
