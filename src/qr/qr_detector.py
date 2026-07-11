from dataclasses import dataclass
from typing import Any, Callable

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


def _clip_bbox(
    bbox: tuple[int, int, int, int],
    image_shape: tuple[int, ...],
) -> tuple[int, int, int, int]:
    height, width = image_shape[:2]
    x1, y1, x2, y2 = bbox
    return (
        max(0, min(width, x1)),
        max(0, min(height, y1)),
        max(0, min(width, x2)),
        max(0, min(height, y2)),
    )


def _scale_bbox_to_original(
    bbox: tuple[int, int, int, int],
    scale: float,
    image_shape: tuple[int, ...],
) -> tuple[int, int, int, int]:
    if scale == 1:
        return _clip_bbox(bbox, image_shape)

    x1, y1, x2, y2 = bbox
    scaled_bbox = (
        int(round(x1 / scale)),
        int(round(y1 / scale)),
        int(round(x2 / scale)),
        int(round(y2 / scale)),
    )
    return _clip_bbox(scaled_bbox, image_shape)


def _to_grayscale(image: np.ndarray) -> np.ndarray:
    if len(image.shape) == 2:
        return image.copy()
    return cv2.cvtColor(image.copy(), cv2.COLOR_BGR2GRAY)


def _adaptive_threshold(image: np.ndarray) -> np.ndarray:
    gray = _to_grayscale(image)
    return cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31,
        2,
    )


def _apply_clahe(image: np.ndarray) -> np.ndarray:
    gray = _to_grayscale(image)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)


def _sharpen(image: np.ndarray) -> np.ndarray:
    source = image.copy()
    kernel = np.array(
        [
            [0, -0.5, 0],
            [-0.5, 3, -0.5],
            [0, -0.5, 0],
        ],
        dtype=np.float32,
    )
    return cv2.filter2D(source, -1, kernel)


def _resize(image: np.ndarray, scale: float) -> np.ndarray:
    height, width = image.shape[:2]
    return cv2.resize(
        image.copy(),
        (int(width * scale), int(height * scale)),
        interpolation=cv2.INTER_CUBIC,
    )


def _log_attempt(stage: str, decoder: str, image: np.ndarray, success: bool) -> None:
    height, width = image.shape[:2]
    status = "Success" if success else "Failed"
    print(f"Trying {stage} + {decoder} ({width}x{height}) ... {status}")


def _log_payload(payload: str) -> None:
    print("Decoded payload:")
    print(payload)


def _decode_with_pyzbar(image: np.ndarray) -> tuple[str, tuple[int, int, int, int]] | None:
    decoded_objects = pyzbar_decode(image)
    if not decoded_objects:
        return None

    obj = decoded_objects[0]
    payload = obj.data.decode("utf-8", errors="replace")
    return payload, _bbox_from_pyzbar(obj)


def _decode_with_opencv(image: np.ndarray) -> tuple[str, tuple[int, int, int, int]] | None:
    detector = cv2.QRCodeDetector()
    payload, points, _ = detector.detectAndDecode(image)
    if points is None or not payload:
        return None

    pts = points[0].astype(int)
    x1, y1 = pts.min(axis=0)
    x2, y2 = pts.max(axis=0)
    return payload, (int(x1), int(y1), int(x2), int(y2))


def _result_from_decode(
    payload: str,
    bbox: tuple[int, int, int, int],
    method: str,
    original_image: np.ndarray,
    margin_ratio: float,
) -> QRDetectionResult:
    margin_bbox = _expand_bbox(bbox, original_image.shape, margin_ratio)
    return QRDetectionResult(
        qr_found=True,
        decoded_payload=payload,
        bbox=bbox,
        qr_crop=_crop_region(original_image, bbox),
        margin_crop=_crop_region(original_image, margin_bbox),
        detection_method=method,
    )


def _try_decoder(
    stage: str,
    decoder: str,
    candidate: np.ndarray,
    original_image: np.ndarray,
    margin_ratio: float,
    scale: float = 1,
) -> QRDetectionResult | None:
    if decoder == "pyzbar":
        decoded = _decode_with_pyzbar(candidate)
    else:
        decoded = _decode_with_opencv(candidate)
    success = decoded is not None
    _log_attempt(stage, decoder, candidate, success)
    if not decoded:
        return None

    payload, candidate_bbox = decoded
    bbox = _scale_bbox_to_original(candidate_bbox, scale, original_image.shape)
    _log_payload(payload)
    method = "pyzbar" if decoder == "pyzbar" else "opencv"
    return _result_from_decode(payload, bbox, method, original_image, margin_ratio)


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

    stages: list[tuple[str, Callable[[], np.ndarray], float, tuple[str, ...]]] = [
        ("Original", lambda: image.copy(), 1, ("pyzbar",)),
        ("Original", lambda: image.copy(), 1, ("OpenCV",)),
        ("Grayscale", lambda: _to_grayscale(image), 1, ("pyzbar", "OpenCV")),
        ("Adaptive Threshold", lambda: _adaptive_threshold(image), 1, ("pyzbar", "OpenCV")),
        ("CLAHE", lambda: _apply_clahe(image), 1, ("pyzbar", "OpenCV")),
        ("Mild Sharpening", lambda: _sharpen(image), 1, ("pyzbar", "OpenCV")),
        ("Resize 2x", lambda: _resize(image, 2), 2, ("pyzbar", "OpenCV")),
    ]

    height, width = image.shape[:2]
    if max(height, width) <= 1600:
        stages.append(("Resize 3x", lambda: _resize(image, 3), 3, ("pyzbar", "OpenCV")))

    for stage, prepare_candidate, scale, decoders in stages:
        candidate = prepare_candidate()
        for decoder in decoders:
            result = _try_decoder(stage, decoder, candidate, image, margin_ratio, scale)
            if result is not None:
                return result

    return QRDetectionResult(
        qr_found=False,
        decoded_payload=None,
        bbox=None,
        qr_crop=None,
        margin_crop=None,
        detection_method=None,
        error="No QR code detected in the image.",
    )
