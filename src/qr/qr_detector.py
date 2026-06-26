from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np
from pyzbar.pyzbar import decode as pyzbar_decode


@dataclass
class QRDetectionResult:
    qr_found: bool
    decoded_payload: str | None
    bbox: tuple[int, int, int, int] | None
    qr_crop: np.ndarray | None
    margin_crop: np.ndarray | None
    detection_method: str | None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "qr_found": self.qr_found,
            "decoded_payload": self.decoded_payload,
            "bbox": self.bbox,
            "detection_method": self.detection_method,
            "error": self.error,
        }


def _bbox_from_pyzbar(obj) -> tuple[int, int, int, int]:
    x, y, w, h = obj.rect
    return (x, y, x + w, y + h)


def _expand_bbox(
    bbox: tuple[int, int, int, int],
    image_shape: tuple[int, ...],
    margin_ratio: float,
) -> tuple[int, int, int, int]:
    height, width = image_shape[:2]
    x1, y1, x2, y2 = bbox
    box_w = x2 - x1
    box_h = y2 - y1
    margin_x = int(box_w * margin_ratio)
    margin_y = int(box_h * margin_ratio)
    return (
        max(0, x1 - margin_x),
        max(0, y1 - margin_y),
        min(width, x2 + margin_x),
        min(height, y2 + margin_y),
    )


def _crop_region(image: np.ndarray, bbox: tuple[int, int, int, int]) -> np.ndarray:
    x1, y1, x2, y2 = bbox
    return image[y1:y2, x1:x2].copy()


def detect_and_decode_qr(
    image: np.ndarray,
    margin_ratio: float = 0.15,
) -> QRDetectionResult:
    if image is None or image.size == 0:
        return QRDetectionResult(
            qr_found=False,
            decoded_payload=None,
            bbox=None,
            qr_crop=None,
            margin_crop=None,
            detection_method=None,
            error="Empty image provided.",
        )

    decoded_objects = pyzbar_decode(image)
    if decoded_objects:
        obj = decoded_objects[0]
        payload = obj.data.decode("utf-8", errors="replace")
        bbox = _bbox_from_pyzbar(obj)
        margin_bbox = _expand_bbox(bbox, image.shape, margin_ratio)
        return QRDetectionResult(
            qr_found=True,
            decoded_payload=payload,
            bbox=bbox,
            qr_crop=_crop_region(image, bbox),
            margin_crop=_crop_region(image, margin_bbox),
            detection_method="pyzbar",
        )

    detector = cv2.QRCodeDetector()
    payload, points, _ = detector.detectAndDecode(image)
    if points is not None and payload:
        pts = points[0].astype(int)
        x1, y1 = pts.min(axis=0)
        x2, y2 = pts.max(axis=0)
        bbox = (int(x1), int(y1), int(x2), int(y2))
        margin_bbox = _expand_bbox(bbox, image.shape, margin_ratio)
        return QRDetectionResult(
            qr_found=True,
            decoded_payload=payload,
            bbox=bbox,
            qr_crop=_crop_region(image, bbox),
            margin_crop=_crop_region(image, margin_bbox),
            detection_method="opencv",
        )

    return QRDetectionResult(
        qr_found=False,
        decoded_payload=None,
        bbox=None,
        qr_crop=None,
        margin_crop=None,
        detection_method=None,
        error="No QR code detected in the image.",
    )
