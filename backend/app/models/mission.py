from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from datetime import datetime
from app.database import Base


class HotspotPoint(Base):
    """
    Individual GPS-tagged debris point for map/heatmap rendering.
    Populated from CSV metadata upload or manual entry, joined to a video/mission.
    """
    __tablename__ = "hotspot_points"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"))
    mission_name = Column(String, nullable=False)

    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    depth_meters = Column(Float, nullable=True)
    debris_count = Column(Integer, default=0)
    severity_weight = Column(Float, default=1.0)  # used as heatmap intensity
    timestamp = Column(DateTime, default=datetime.utcnow)
