from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class VideoUploadMeta(BaseModel):
    mission_name: str = "Untitled Mission"
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    depth_meters: Optional[float] = None
    confidence_threshold: float = 0.25
    iou_threshold: float = 0.45
    preprocessing_enabled: bool = True
    tracking_enabled: bool = True
    model_name: str = "yolov8m_marine"


class DetectionOut(BaseModel):
    id: int
    track_id: int
    class_name: str
    frame_count: int
    best_confidence: float
    avg_confidence: float
    bbox_x1: float
    bbox_y1: float
    bbox_x2: float
    bbox_y2: float

    class Config:
        from_attributes = True


class VideoOut(BaseModel):
    id: int
    mission_name: str
    media_type: str
    original_filename: str
    status: str
    latitude: Optional[float]
    longitude: Optional[float]
    depth_meters: Optional[float]
    total_frames: int
    frames_processed: int
    total_objects_detected: int
    unique_objects_tracked: int
    avg_confidence: float
    avg_fps: float
    processing_time_seconds: float
    severity_score: float
    severity_level: str
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class VideoDetail(VideoOut):
    detections: List[DetectionOut] = []

    class Config:
        from_attributes = True


class HotspotOut(BaseModel):
    id: int
    mission_name: str
    latitude: float
    longitude: float
    depth_meters: Optional[float]
    debris_count: int
    severity_weight: float
    timestamp: datetime

    class Config:
        from_attributes = True
