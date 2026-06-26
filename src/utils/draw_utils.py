import cv2
import numpy as np


def draw_qr_box(
    image: np.ndarray,
    bbox: tuple[int, int, int, int],
    color: tuple[int, int, int] = (0, 255, 0),
    thickness: int = 3,
    label: str | None = None,
) -> np.ndarray:
    output = image.copy()
    x1, y1, x2, y2 = bbox
    cv2.rectangle(output, (x1, y1), (x2, y2), color, thickness)
    if label:
        cv2.putText(
            output,
            label,
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2,
            cv2.LINE_AA,
        )
    return output


def draw_tamper_warning(
    image: np.ndarray,
    bbox: tuple[int, int, int, int],
    label: str = "Suspicious region",
    color: tuple[int, int, int] = (0, 0, 255),
) -> np.ndarray:
    output = image.copy()
    x1, y1, x2, y2 = bbox
    pad = max(8, int(min(x2 - x1, y2 - y1) * 0.08))
    cv2.rectangle(
        output,
        (x1 - pad, y1 - pad),
        (x2 + pad, y2 + pad),
        color,
        2,
    )
    cv2.putText(
        output,
        label,
        (x1, max(y1 - pad - 8, 20)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        color,
        2,
        cv2.LINE_AA,
    )
    return output


def bgr_to_rgb(image: np.ndarray) -> np.ndarray:
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
