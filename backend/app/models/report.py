from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"))
    file_path = Column(String, nullable=False)
    generated_at = Column(DateTime, default=datetime.utcnow)

    video = relationship("Video", back_populates="reports")
