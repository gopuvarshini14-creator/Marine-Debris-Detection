"""
Modular AI detector layer.

`BaseDetector` defines the contract every model backend must satisfy.
`YoloDetector` is the current implementation, wrapping Ultralytics YOLO
(loads the provided marine-debris checkpoint).

To add a new architecture (YOLOv11, RT-DETR, a ViT-based detector, etc.)
later WITHOUT touching the frontend or API layer:
  1. Create a new class in this file that subclasses BaseDetector and
     implements `detect_and_track()` with the same return contract.
  2. Register it in `DETECTOR_REGISTRY` below.
  3. Set MODEL_NAME (or pass `model_name=`) to select it - the API/schema
     already expose a `model_name` field end-to-end for this purpose.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
import numpy as np
from functools import lru_cache

from app.config import settings


class Detection:
    """Normalized detection result, backend-agnostic.

    `mask_pixel_count` / `mask_polygon` are populated automatically when the
    loaded checkpoint is a segmentation model (Ultralytics `-seg` export) -
    the marine-debris checkpoint shipped with this project is one. When the
    backend is a plain detector, these stay None and downstream code falls
    back to bounding-box area, so both checkpoint types work transparently.
    """
    __slots__ = ("track_id", "class_name", "confidence", "x1", "y1", "x2", "y2",
                 "mask_pixel_count", "mask_total_pixels", "mask_polygon")

    def __init__(self, track_id: int, class_name: str, confidence: float,
                 x1: float, y1: float, x2: float, y2: float,
                 mask_pixel_count: "int | None" = None,
                 mask_total_pixels: "int | None" = None,
                 mask_polygon: "list | None" = None):
        self.track_id = track_id
        self.class_name = class_name
        self.confidence = confidence
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2
        self.mask_pixel_count = mask_pixel_count
        self.mask_total_pixels = mask_total_pixels  # H*W of the mask tensor, for accurate normalization
        self.mask_polygon = mask_polygon  # list of [x, y] points in pixel coords, for overlay drawing

    def to_dict(self) -> Dict[str, Any]:
        return {
            "track_id": self.track_id,
            "class_name": self.class_name,
            "confidence": self.confidence,
            "bbox": [self.x1, self.y1, self.x2, self.y2],
            "mask_pixel_count": self.mask_pixel_count,
        }


class BaseDetector(ABC):
    """Contract every detector backend (YOLOv8, YOLOv11, RT-DETR, ViT...) must implement."""

    @abstractmethod
    def detect_and_track(
        self, frame: np.ndarray, conf: float, iou: float, tracking_enabled: bool
    ) -> List[Detection]:
        """Run detection (+ tracking if enabled) on a single BGR frame."""
        raise NotImplementedError

    @abstractmethod
    def draw_annotations(self, frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        """Return a copy of `frame` with bounding boxes / labels drawn on it."""
        raise NotImplementedError


class YoloDetector(BaseDetector):
    """Ultralytics YOLO backend (YOLOv8 marine-debris checkpoint by default)."""

    def __init__(self, model_path: str, device: str = "cpu"):
        from ultralytics import YOLO
        self.model = YOLO(model_path)
        self.device = device
        self.class_names = self.model.names  # dict: id -> class name

    def detect_and_track(
        self, frame: np.ndarray, conf: float = 0.25, iou: float = 0.45, tracking_enabled: bool = True
    ) -> List[Detection]:
        if tracking_enabled:
            results = self.model.track(
                frame, conf=conf, iou=iou, device=self.device,
                tracker="bytetrack.yaml", persist=True, verbose=False,
            )
        else:
            results = self.model.predict(frame, conf=conf, iou=iou, device=self.device, verbose=False)

        detections: List[Detection] = []
        if not results:
            return detections

        r = results[0]
        if r.boxes is None:
            return detections

        boxes = r.boxes
        # r.masks is populated automatically when the loaded checkpoint is a
        # segmentation export (e.g. yolov8m-seg) - Ultralytics keeps both
        # .boxes and .masks in that case, indexed identically.
        masks = getattr(r, "masks", None)

        for i in range(len(boxes)):
            xyxy = boxes.xyxy[i].tolist()
            cls_id = int(boxes.cls[i].item())
            confidence = float(boxes.conf[i].item())
            track_id = int(boxes.id[i].item()) if (tracking_enabled and boxes.id is not None) else -1
            class_name = self.class_names.get(cls_id, f"class_{cls_id}")

            mask_pixel_count = None
            mask_total_pixels = None
            mask_polygon = None
            if masks is not None and i < len(masks.data):
                mask_array = masks.data[i].cpu().numpy()  # binary HxW mask at model resolution
                mask_pixel_count = int(mask_array.sum())
                mask_total_pixels = int(mask_array.shape[0] * mask_array.shape[1])
                if i < len(masks.xy):
                    mask_polygon = masks.xy[i].tolist()  # polygon in original-image pixel coords

            detections.append(Detection(
                track_id, class_name, confidence, *xyxy,
                mask_pixel_count=mask_pixel_count, mask_total_pixels=mask_total_pixels,
                mask_polygon=mask_polygon,
            ))
        return detections

    def draw_annotations(self, frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        import cv2
        annotated = frame.copy()
        overlay = frame.copy()
        color_map = {}
        palette = [(0, 200, 255), (0, 255, 120), (255, 120, 0), (200, 0, 255), (255, 255, 0)]
        has_mask = False

        for det in detections:
            if det.class_name not in color_map:
                color_map[det.class_name] = palette[len(color_map) % len(palette)]
            color = color_map[det.class_name]

            # Segmentation mask fill (only present for -seg checkpoints, like the shipped one)
            if det.mask_polygon:
                pts = np.array(det.mask_polygon, dtype=np.int32).reshape((-1, 1, 2))
                cv2.fillPoly(overlay, [pts], color)
                has_mask = True

            p1, p2 = (int(det.x1), int(det.y1)), (int(det.x2), int(det.y2))
            cv2.rectangle(annotated, p1, p2, color, 2)
            label = f"{det.class_name} {det.confidence:.2f}"
            if det.track_id >= 0:
                label = f"#{det.track_id} {label}"
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            cv2.rectangle(annotated, (p1[0], p1[1] - th - 8), (p1[0] + tw + 4, p1[1]), color, -1)
            cv2.putText(annotated, label, (p1[0] + 2, p1[1] - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)

        if has_mask:
            annotated = cv2.addWeighted(overlay, 0.35, annotated, 0.65, 0)
            # Redraw boxes/labels on top since addWeighted blends the whole frame
            for det in detections:
                color = color_map[det.class_name]
                p1, p2 = (int(det.x1), int(det.y1)), (int(det.x2), int(det.y2))
                cv2.rectangle(annotated, p1, p2, color, 2)
                label = f"{det.class_name} {det.confidence:.2f}"
                if det.track_id >= 0:
                    label = f"#{det.track_id} {label}"
                (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                cv2.rectangle(annotated, (p1[0], p1[1] - th - 8), (p1[0] + tw + 4, p1[1]), color, -1)
                cv2.putText(annotated, label, (p1[0] + 2, p1[1] - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)

        return annotated


DETECTOR_REGISTRY = {
    "yolov8m_marine": lambda: YoloDetector(settings.MODEL_PATH, settings.DEVICE),
    # Register future backends here, e.g.:
    # "yolov11_marine": lambda: YoloDetector("./models_weights/yolov11_marine.pt", settings.DEVICE),
    # "rtdetr_marine": lambda: RtDetrDetector("./models_weights/rtdetr_marine.pt", settings.DEVICE),
}


@lru_cache(maxsize=4)
def get_detector(model_name: str = "yolov8m_marine") -> BaseDetector:
    """Cached factory - the model is loaded into memory once per process per model_name."""
    factory = DETECTOR_REGISTRY.get(model_name, DETECTOR_REGISTRY["yolov8m_marine"])
    return factory()
