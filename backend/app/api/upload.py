import os
from datetime import datetime
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.video import Video, ProcessingStatus
from app.models.user import User
from app.schemas.video import VideoOut, VideoDetail
from app.utils.security import get_current_user
from app.utils.storage import save_upload
from app.config import settings

router = APIRouter(prefix="/api/videos", tags=["Videos"])

VIDEO_EXTENSIONS = {".mp4", ".avi", ".mov", ".mkv"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
ALLOWED_EXTENSIONS = VIDEO_EXTENSIONS | IMAGE_EXTENSIONS


@router.post("/upload", response_model=VideoOut)
async def upload_video(
    file: UploadFile = File(...),
    mission_name: str = Form("Untitled Mission"),
    latitude: float | None = Form(None),
    longitude: float | None = Form(None),
    depth_meters: float | None = Form(None),
    confidence_threshold: float = Form(0.25),
    iou_threshold: float = Form(0.45),
    preprocessing_enabled: bool = Form(True),
    tracking_enabled: bool = Form(True),
    model_name: str = Form("yolov8m_marine"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type '{ext}'. Allowed: {ALLOWED_EXTENSIONS}")
    media_type = "image" if ext in IMAGE_EXTENSIONS else "video"

    stored_path = save_upload(file, "uploads")

    video = Video(
        owner_id=current_user.id,
        mission_name=mission_name,
        media_type=media_type,
        original_filename=file.filename,
        stored_path=stored_path,
        latitude=latitude,
        longitude=longitude,
        depth_meters=depth_meters,
        mission_timestamp=datetime.utcnow(),
        confidence_threshold=confidence_threshold,
        iou_threshold=iou_threshold,
        preprocessing_enabled=preprocessing_enabled,
        tracking_enabled=tracking_enabled,
        model_name=model_name,
        status=ProcessingStatus.UPLOADED,
    )
    db.add(video)
    db.commit()
    db.refresh(video)
    return video


@router.get("", response_model=list[VideoOut])
def list_videos(
    skip: int = 0, limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Video)
    if current_user.role != "admin":
        query = query.filter(Video.owner_id == current_user.id)
    return query.order_by(Video.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{video_id}", response_model=VideoDetail)
def get_video(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    if current_user.role != "admin" and video.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this video")
    return video


@router.get("/{video_id}/download/original")
def download_original(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video or not os.path.exists(video.stored_path):
        raise HTTPException(status_code=404, detail="Original video not found")
    return FileResponse(video.stored_path, filename=video.original_filename)


@router.get("/{video_id}/download/processed")
def download_processed(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video or not video.processed_path or not os.path.exists(video.processed_path):
        raise HTTPException(status_code=404, detail="Processed video not available yet")
    return FileResponse(video.processed_path, filename=f"processed_{video.original_filename}")


@router.delete("/{video_id}")
def delete_video(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    if current_user.role != "admin" and video.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this video")

    for path in [video.stored_path, video.processed_path]:
        if path and os.path.exists(path):
            os.remove(path)

    db.delete(video)
    db.commit()
    return {"detail": "Video deleted"}
