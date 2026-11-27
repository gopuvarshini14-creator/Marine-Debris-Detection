"""
Aggregates per-frame detections (each carrying a ByteTrack track_id) into
one record per unique physical object, so a piece of debris visible across
50 frames is counted once, not 50 times.
"""
from typing import Dict, List
from app.ai.inference import Detection


class TrackAggregator:
    def __init__(self):
        self._tracks: Dict[int, dict] = {}
        self._untracked_counter = -1  # fallback ID generator when tracking is disabled

    def ingest(self, frame_index: int, detections: List[Detection]):
        for det in detections:
            track_id = det.track_id
            if track_id < 0:
                # Tracking disabled or ID lost - treat as a standalone detection
                self._untracked_counter -= 1
                track_id = self._untracked_counter

            if track_id not in self._tracks:
                self._tracks[track_id] = {
                    "track_id": track_id,
                    "class_name": det.class_name,
                    "first_seen_frame": frame_index,
                    "last_seen_frame": frame_index,
                    "frame_count": 0,
                    "confidences": [],
                    "best_confidence": 0.0,
                    "best_bbox": (det.x1, det.y1, det.x2, det.y2),
                    "best_mask_pixels": det.mask_pixel_count or 0,
                }

            entry = self._tracks[track_id]
            entry["last_seen_frame"] = frame_index
            entry["frame_count"] += 1
            entry["confidences"].append(det.confidence)
            if det.confidence > entry["best_confidence"]:
                entry["best_confidence"] = det.confidence
                entry["best_bbox"] = (det.x1, det.y1, det.x2, det.y2)
                entry["best_mask_pixels"] = det.mask_pixel_count or entry["best_mask_pixels"]

    def summarize(self) -> List[dict]:
        """Return one summary dict per unique tracked object."""
        out = []
        for track_id, entry in self._tracks.items():
            confidences = entry["confidences"]
            out.append({
                "track_id": track_id,
                "class_name": entry["class_name"],
                "first_seen_frame": entry["first_seen_frame"],
                "last_seen_frame": entry["last_seen_frame"],
                "frame_count": entry["frame_count"],
                "best_confidence": entry["best_confidence"],
                "avg_confidence": sum(confidences) / len(confidences) if confidences else 0.0,
                "bbox": entry["best_bbox"],
                "mask_pixels": entry["best_mask_pixels"],
            })
        return out

    @property
    def unique_object_count(self) -> int:
        return len(self._tracks)
