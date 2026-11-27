"""
Orchestrates the full MarineGuard processing pipeline:

  Video -> Frame Extraction -> [Enhancement] -> Detection -> Tracking
        -> Severity Assessment -> Annotated video output + structured results

Runs synchronously in a background thread (see api/detect.py). If USE_CELERY
is enabled and a worker is running, the same `process_video()` function is
what the Celery task calls - the pipeline logic itself doesn't change.
"""
import cv2
import time
import os
from typing import Optional

from app.ai.preprocessing import enhance_frame
from app.ai.inference import get_detector
from app.ai.tracking import TrackAggregator
from app.ai.severity import compute_severity
from app.config import settings


def process_image(
    input_path: str,
    output_path: str,
    model_name: str = "yolov8m_marine",
    confidence: float = 0.25,
    iou: float = 0.45,
    preprocessing_enabled: bool = True,
) -> dict:
    """
    Single-image counterpart to process_video() - runs the same detection +
    severity logic on one frame instead of a video stream. Tracking is
    meaningless for a single frame, so it's always disabled here; each
    detection is still treated as one unique object for severity scoring.
    """
    detector = get_detector(model_name)

    frame = cv2.imread(input_path)
    if frame is None:
        raise RuntimeError(f"Could not read image file: {input_path}")

    height, width = frame.shape[:2]
    frame_area = float(width * height) if width and height else 1.0

    start_time = time.time()

    working_frame = frame
    if preprocessing_enabled:
        working_frame = enhance_frame(frame)

    detections = detector.detect_and_track(
        working_frame, conf=confidence, iou=iou, tracking_enabled=False
    )

    aggregator = TrackAggregator()
    aggregator.ingest(0, detections)
    unique_objects = aggregator.summarize()

    mask_fractions = [
        d.mask_pixel_count / d.mask_total_pixels
        for d in detections if d.mask_pixel_count is not None and d.mask_total_pixels
    ]
    if mask_fractions:
        coverage = min(1.0, sum(mask_fractions))
    else:
        box_area = sum(max(0.0, (d.x2 - d.x1)) * max(0.0, (d.y2 - d.y1)) for d in detections)
        coverage = min(1.0, box_area / frame_area)

    severity = compute_severity(
        unique_objects=unique_objects, total_frames=1, frame_area_fraction_covered=coverage,
    )

    annotated = detector.draw_annotations(working_frame, detections)
    cv2.imwrite(output_path, annotated)

    processing_time = time.time() - start_time
    avg_confidence = (sum(d.confidence for d in detections) / len(detections)) if detections else 0.0

    return {
        "total_frames": 1,
        "frames_processed": 1,
        "total_objects_detected": len(detections),
        "unique_objects_tracked": len(unique_objects),
        "avg_confidence": round(avg_confidence, 4),
        "avg_fps": round(1 / processing_time, 2) if processing_time > 0 else 0.0,
        "processing_time_seconds": round(processing_time, 2),
        "severity_score": severity["composite_score"],
        "severity_level": severity["severity_level"],
        "severity_breakdown": severity,
        "unique_objects": unique_objects,
    }


def process_video(
    input_path: str,
    output_path: str,
    model_name: str = "yolov8m_marine",
    confidence: float = 0.25,
    iou: float = 0.45,
    preprocessing_enabled: bool = True,
    tracking_enabled: bool = True,
    progress_callback: Optional[callable] = None,
) -> dict:
    """
    Processes a video end-to-end and writes an annotated copy to output_path.
    Returns a results dict matching the Video model's summary fields.
    """
    detector = get_detector(model_name)

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video file: {input_path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    aggregator = TrackAggregator()
    frame_index = 0
    total_conf_sum = 0.0
    total_conf_count = 0
    coverage_fractions = []
    frame_area = float(width * height) if width and height else 1.0

    start_time = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        working_frame = frame
        if preprocessing_enabled:
            working_frame = enhance_frame(frame)

        detections = detector.detect_and_track(
            working_frame, conf=confidence, iou=iou, tracking_enabled=tracking_enabled
        )
        aggregator.ingest(frame_index, detections)

        # Track running confidence + spatial coverage stats.
        # Prefer real segmentation mask area (accurate debris shape/extent)
        # when the checkpoint is a -seg model; fall back to bbox area otherwise.
        # Mask fractions are normalized against each mask's OWN tensor resolution
        # (not the source frame's), since Ultralytics mask tensors aren't always
        # the same size as the input frame.
        frame_box_area = 0.0
        mask_fractions_this_frame = []
        for det in detections:
            total_conf_sum += det.confidence
            total_conf_count += 1
            frame_box_area += max(0.0, (det.x2 - det.x1)) * max(0.0, (det.y2 - det.y1))
            if det.mask_pixel_count is not None and det.mask_total_pixels:
                mask_fractions_this_frame.append(det.mask_pixel_count / det.mask_total_pixels)

        if mask_fractions_this_frame:
            coverage_fractions.append(min(1.0, sum(mask_fractions_this_frame)))
        else:
            coverage_fractions.append(min(1.0, frame_box_area / frame_area))

        annotated = detector.draw_annotations(working_frame, detections)
        writer.write(annotated)

        frame_index += 1
        if progress_callback and total_frames > 0:
            progress_callback(frame_index, total_frames)

    cap.release()
    writer.release()

    processing_time = time.time() - start_time
    unique_objects = aggregator.summarize()
    avg_coverage = sum(coverage_fractions) / len(coverage_fractions) if coverage_fractions else 0.0

    severity = compute_severity(
        unique_objects=unique_objects,
        total_frames=frame_index,
        frame_area_fraction_covered=avg_coverage,
    )

    avg_confidence = (total_conf_sum / total_conf_count) if total_conf_count else 0.0
    avg_fps = frame_index / processing_time if processing_time > 0 else 0.0

    return {
        "total_frames": total_frames or frame_index,
        "frames_processed": frame_index,
        "total_objects_detected": total_conf_count,
        "unique_objects_tracked": aggregator.unique_object_count,
        "avg_confidence": round(avg_confidence, 4),
        "avg_fps": round(avg_fps, 2),
        "processing_time_seconds": round(processing_time, 2),
        "severity_score": severity["composite_score"],
        "severity_level": severity["severity_level"],
        "severity_breakdown": severity,
        "unique_objects": unique_objects,
    }
