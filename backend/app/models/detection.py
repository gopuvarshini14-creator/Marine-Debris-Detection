from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Detection(Base):
    """One row per unique tracked object (deduplicated across frames via track_id)."""
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"))

    track_id = Column(Integer, nullable=False)  # ByteTrack unique ID
    class_name = Column(String, nullable=False)  # e.g. plastic, metal, glass, rubber, fabric
    first_seen_frame = Column(Integer, default=0)
    last_seen_frame = Column(Integer, default=0)
    frame_count = Column(Integer, default=1)  # how many frames this object appeared in
    best_confidence = Column(Float, default=0.0)
    avg_confidence = Column(Float, default=0.0)

    # Bounding box at point of highest confidence (normalized 0-1)
    bbox_x1 = Column(Float, default=0.0)
    bbox_y1 = Column(Float, default=0.0)
    bbox_x2 = Column(Float, default=0.0)
    bbox_y2 = Column(Float, default=0.0)

    created_at = Column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="detections")
