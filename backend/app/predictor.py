"""Adapter YOLO cho object detection trên X-ray ngực.

Không đóng gói checkpoint vào repository. Khi có `models/local/best.pt`, adapter
nạp trực tiếp nhãn từ checkpoint; không hard-code nhãn từ taxonomy dữ liệu.
"""
from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any

import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "models" / "local" / "best.pt"

SAMPLE_FINDINGS = [
    {"label": "Pleural thickening", "confidence": 0.557, "bbox": [113.26, 57.54, 232.90, 100.42]},
    {"label": "Pleural thickening", "confidence": 0.472, "bbox": [292.10, 54.86, 441.76, 136.65]},
    {"label": "ILD", "confidence": 0.391, "bbox": [304.32, 115.35, 465.92, 423.70]},
]


class ModelUnavailableError(RuntimeError):
    pass


def _format_result(label: str, confidence: float, coordinates: list[float]) -> dict[str, object]:
    return {"label": label, "confidence": round(confidence, 3), "bbox": [round(item, 2) for item in coordinates]}


def demo_result() -> dict[str, object]:
    """Kết quả đã lưu của một lần suy luận checkpoint trên ảnh mẫu công khai."""
    return {
        "mode": "sample_fixture",
        "image_width": 512,
        "image_height": 512,
        "findings": SAMPLE_FINDINGS,
        "message": "Kết quả mẫu để kiểm tra luồng hiển thị object detection; không phải kết luận lâm sàng.",
    }


def _decode_image(data_url: str) -> np.ndarray:
    try:
        encoded = data_url.split(",", 1)[1]
        binary = base64.b64decode(encoded)
    except (IndexError, ValueError) as exc:
        raise ValueError("Dữ liệu ảnh tải lên không hợp lệ.") from exc
    image = cv2.imdecode(np.frombuffer(binary, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Không đọc được ảnh X-ray tải lên.")
    return image


def analyze_image(data_url: str, confidence: float = 0.35) -> dict[str, object]:
    if not MODEL_PATH.exists():
        raise ModelUnavailableError("Chưa có checkpoint tại models/local/best.pt. Dùng ảnh mẫu hoặc cấu hình model trước khi phân tích ảnh tải lên.")
    try:
        os.environ.setdefault("YOLO_CONFIG_DIR", str(PROJECT_ROOT / ".runtime" / "ultralytics"))
        from ultralytics import YOLO
    except ImportError as exc:
        raise ModelUnavailableError("Chưa cài Ultralytics. Hãy cài requirements.txt trước.") from exc
    image = _decode_image(data_url)
    model = YOLO(str(MODEL_PATH))
    prediction = model(image, conf=confidence, verbose=False)[0]
    findings: list[dict[str, object]] = []
    for box in prediction.boxes:
        class_id = int(box.cls[0].item())
        label = str(prediction.names[class_id])
        findings.append(_format_result(label, float(box.conf[0].item()), [float(item) for item in box.xyxy[0].tolist()]))
    height, width = image.shape[:2]
    return {"mode": "yolo_checkpoint", "image_width": width, "image_height": height, "findings": findings, "message": "Kết quả object detection cần được bác sĩ chẩn đoán hình ảnh xác nhận."}
