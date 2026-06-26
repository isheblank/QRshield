import cv2
import numpy as np


def to_grayscale(image: np.ndarray) -> np.ndarray:
    if len(image.shape) == 2:
        return image.copy()
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def preprocess_qr_region(qr_crop: np.ndarray) -> dict[str, np.ndarray]:
    gray = to_grayscale(qr_crop)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 50, 150)
    adaptive = cv2.adaptiveThreshold(
        blurred,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2,
    )
    return {
        "gray": gray,
        "blurred": blurred,
        "edges": edges,
        "adaptive": adaptive,
    }


def get_edge_map(qr_crop: np.ndarray) -> np.ndarray:
    gray = to_grayscale(qr_crop)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    return cv2.Canny(blurred, 50, 150)


def normalize_qr_crop(qr_crop: np.ndarray, size: int = 256) -> np.ndarray:
    gray = to_grayscale(qr_crop)
    return cv2.resize(gray, (size, size), interpolation=cv2.INTER_AREA)
