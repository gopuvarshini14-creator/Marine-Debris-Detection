from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.video import Video, ProcessingStatus
from app.schemas.user import UserOut
from app.utils.security import require_admin

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/users/{user_id}/toggle-active")
def toggle_active(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = not user.is_active
    db.commit()
    return {"id": user.id, "is_active": user.is_active}


@router.patch("/users/{user_id}/role")
def set_role(user_id: int, role: str, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    if role not in ("admin", "analyst", "viewer"):
        raise HTTPException(status_code=400, detail="Invalid role")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = role
    db.commit()
    return {"id": user.id, "role": user.role}


@router.get("/stats")
def system_stats(db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    total_users = db.query(User).count()
    total_videos = db.query(Video).count()
    completed = db.query(Video).filter(Video.status == ProcessingStatus.COMPLETED).count()
    processing = db.query(Video).filter(Video.status == ProcessingStatus.PROCESSING).count()
    failed = db.query(Video).filter(Video.status == ProcessingStatus.FAILED).count()
    total_objects = db.query(Video).with_entities(
        Video.unique_objects_tracked
    ).filter(Video.status == ProcessingStatus.COMPLETED).all()
    return {
        "total_users": total_users,
        "total_videos": total_videos,
        "completed_videos": completed,
        "processing_videos": processing,
        "failed_videos": failed,
        "total_objects_detected": sum(x[0] for x in total_objects),
    }
