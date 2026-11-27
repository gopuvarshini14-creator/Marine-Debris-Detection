from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class ProcessingStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"))
    mission_name = Column(String, nullable=False, default="Untitled Mission")
    media_type = Column(String, nullable=False, default="video")  # "video" or "image"

    original_filename = Column(String, nullable=False)
    stored_path = Column(String, nullable=False)
    processed_path = Column(String, nullable=True)

    # GPS / metadata
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    depth_meters = Column(Float, nullable=True)
    mission_timestamp = Column(DateTime, nullable=True)

    # Processing config used
    confidence_threshold = Column(Float, default=0.25)
    iou_threshold = Column(Float, default=0.45)
    preprocessing_enabled = Column(Boolean, default=True)
    tracking_enabled = Column(Boolean, default=True)
    model_name = Column(String, default="yolov8m_marine")

    # Results summary
    status = Column(Enum(ProcessingStatus), default=ProcessingStatus.UPLOADED)
    total_frames = Column(Integer, default=0)
    frames_processed = Column(Integer, default=0)
    total_objects_detected = Column(Integer, default=0)
    unique_objects_tracked = Column(Integer, default=0)
    avg_confidence = Column(Float, default=0.0)
    avg_fps = Column(Float, default=0.0)
    processing_time_seconds = Column(Float, default=0.0)
    severity_score = Column(Float, default=0.0)
    severity_level = Column(String, default="Low")  # Low / Medium / High / Critical
    severity_breakdown_json = Column(Text, nullable=True)  # raw component scores from compute_severity()

    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    owner = relationship("User", back_populates="videos")
    detections = relationship("Detection", back_populates="video", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="video", cascade="all, delete-orphan")
