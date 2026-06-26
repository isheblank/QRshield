import io
from typing import Any

import cv2
import numpy as np
from PIL import Image


def load_image_from_upload(uploaded_file: Any) -> np.ndarray | None:
    if uploaded_file is None:
        return None
    file_bytes = uploaded_file.read()
    if not file_bytes:
        return None
    pil_image = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    return cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)


def load_image_from_path(path: str) -> np.ndarray | None:
    image = cv2.imread(path)
    return image


def resize_for_processing(image: np.ndarray, max_width: int = 1280) -> np.ndarray:
    height, width = image.shape[:2]
    if width <= max_width:
        return image.copy()
    scale = max_width / width
    new_size = (max_width, int(height * scale))
    return cv2.resize(image, new_size, interpolation=cv2.INTER_AREA)


def crop_region(image: np.ndarray, bbox: tuple[int, int, int, int]) -> np.ndarray:
    x1, y1, x2, y2 = bbox
    return image[y1:y2, x1:x2].copy()
