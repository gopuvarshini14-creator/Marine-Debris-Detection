from collections import Counter
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.video import Video, ProcessingStatus
from app.models.detection import Detection
from app.models.user import User
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


def _scoped_video_query(db: Session, user: User):
    q = db.query(Video)
    if user.role != "admin":
        q = q.filter(Video.owner_id == user.id)
    return q


@router.get("/summary")
def get_summary(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    videos = _scoped_video_query(db, current_user).all()
    completed = [v for v in videos if v.status == ProcessingStatus.COMPLETED]

    total_objects = sum(v.unique_objects_tracked for v in completed)
    total_frames = sum(v.frames_processed for v in completed)
    avg_confidence = (sum(v.avg_confidence for v in completed) / len(completed)) if completed else 0.0
    avg_processing_time = (sum(v.processing_time_seconds for v in completed) / len(completed)) if completed else 0.0
    avg_severity = (sum(v.severity_score for v in completed) / len(completed)) if completed else 0.0

    video_ids = [v.id for v in completed]
    class_counts = Counter()
    if video_ids:
        rows = db.query(Detection.class_name, func.count(Detection.id)).filter(
            Detection.video_id.in_(video_ids)
        ).group_by(Detection.class_name).all()
        class_counts = Counter({name: count for name, count in rows})

    total_class_objs = sum(class_counts.values()) or 1
    class_percentages = {
        cls: round((count / total_class_objs) * 100, 2) for cls, count in class_counts.items()
    }

    return {
        "total_videos": len(videos),
        "completed_videos": len(completed),
        "total_objects_detected": total_objects,
        "frames_processed": total_frames,
        "average_confidence": round(avg_confidence, 4),
        "average_processing_time_seconds": round(avg_processing_time, 2),
        "average_severity_score": round(avg_severity, 2),
        "class_distribution": class_counts,
        "class_percentages": class_percentages,
    }


@router.get("/trend")
def get_monthly_trend(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Objects detected & videos processed grouped by month for trend charts."""
    videos = _scoped_video_query(db, current_user).filter(Video.status == ProcessingStatus.COMPLETED).all()
    buckets: dict[str, dict] = {}
    for v in videos:
        key = (v.completed_at or v.created_at).strftime("%Y-%m")
        b = buckets.setdefault(key, {"month": key, "videos": 0, "objects": 0, "avg_severity_sum": 0.0})
        b["videos"] += 1
        b["objects"] += v.unique_objects_tracked
        b["avg_severity_sum"] += v.severity_score

    trend = []
    for key in sorted(buckets.keys()):
        b = buckets[key]
        trend.append({
            "month": b["month"],
            "videos": b["videos"],
            "objects": b["objects"],
            "avg_severity": round(b["avg_severity_sum"] / b["videos"], 2) if b["videos"] else 0,
        })
    return trend


@router.get("/severity-distribution")
def get_severity_distribution(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    videos = _scoped_video_query(db, current_user).filter(Video.status == ProcessingStatus.COMPLETED).all()
    counts = Counter(v.severity_level for v in videos)
    return dict(counts)
