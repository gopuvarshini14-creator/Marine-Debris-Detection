import os
import json
import traceback
from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db, SessionLocal
from app.models.video import Video, ProcessingStatus
from app.models.detection import Detection as DetectionModel
from app.models.mission import HotspotPoint
from app.models.user import User
from app.utils.security import get_current_user
from app.ai.pipeline import process_video, process_image
from app.config import settings

router = APIRouter(prefix="/api/detect", tags=["Detection"])

# Simple in-memory progress tracker: {video_id: {"processed": int, "total": int}}
PROGRESS: dict[int, dict] = {}


def _run_pipeline(video_id: int):
    """Runs in a background thread. Opens its own DB session (thread safety)."""
    db = SessionLocal()
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            return

        video.status = ProcessingStatus.PROCESSING
        db.commit()

        input_path = video.stored_path
        output_dir = settings.PROCESSED_DIR
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, f"processed_{video_id}.mp4")

        def on_progress(processed, total):
            PROGRESS[video_id] = {"processed": processed, "total": total}

        results = process_video(
            input_path=input_path,
            output_path=output_path,
            model_name=video.model_name,
            confidence=video.confidence_threshold,
            iou=video.iou_threshold,
            preprocessing_enabled=video.preprocessing_enabled,
            tracking_enabled=video.tracking_enabled,
            progress_callback=on_progress,
        )

        # Persist per-object detections
        for obj in results["unique_objects"]:
            bbox = obj["bbox"]
            db.add(DetectionModel(
                video_id=video_id,
                track_id=obj["track_id"],
                class_name=obj["class_name"],
                first_seen_frame=obj["first_seen_frame"],
                last_seen_frame=obj["last_seen_frame"],
                frame_count=obj["frame_count"],
                best_confidence=obj["best_confidence"],
                avg_confidence=obj["avg_confidence"],
                bbox_x1=bbox[0], bbox_y1=bbox[1], bbox_x2=bbox[2], bbox_y2=bbox[3],
            ))

        # Register a GPS hotspot point for this mission if coordinates were given
        if video.latitude is not None and video.longitude is not None:
            db.add(HotspotPoint(
                video_id=video_id,
                mission_name=video.mission_name,
                latitude=video.latitude,
                longitude=video.longitude,
                depth_meters=video.depth_meters,
                debris_count=results["unique_objects_tracked"],
                severity_weight=results["severity_score"] / 100.0,
            ))

        video.processed_path = output_path
        video.status = ProcessingStatus.COMPLETED
        video.total_frames = results["total_frames"]
        video.frames_processed = results["frames_processed"]
        video.total_objects_detected = results["total_objects_detected"]
        video.unique_objects_tracked = results["unique_objects_tracked"]
        video.avg_confidence = results["avg_confidence"]
        video.avg_fps = results["avg_fps"]
        video.processing_time_seconds = results["processing_time_seconds"]
        video.severity_score = results["severity_score"]
        video.severity_level = results["severity_level"]
        video.severity_breakdown_json = json.dumps(results["severity_breakdown"])
        video.completed_at = datetime.utcnow()
        db.commit()

    except Exception:
        traceback.print_exc()
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = ProcessingStatus.FAILED
            db.commit()
    finally:
        PROGRESS.pop(video_id, None)
        db.close()


def _run_image_pipeline(video_id: int):
    """
    Synchronous counterpart to _run_pipeline() for single-image uploads.
    Runs inline (no BackgroundTasks needed) since a single frame is fast -
    the caller awaits this directly instead of polling progress.
    """
    db = SessionLocal()
    try:
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            return

        video.status = ProcessingStatus.PROCESSING
        db.commit()

        input_path = video.stored_path
        output_dir = settings.PROCESSED_DIR
        os.makedirs(output_dir, exist_ok=True)
        ext = os.path.splitext(video.original_filename)[1] or ".jpg"
        output_path = os.path.join(output_dir, f"processed_{video_id}{ext}")

        results = process_image(
            input_path=input_path,
            output_path=output_path,
            model_name=video.model_name,
            confidence=video.confidence_threshold,
            iou=video.iou_threshold,
            preprocessing_enabled=video.preprocessing_enabled,
        )

        for obj in results["unique_objects"]:
            bbox = obj["bbox"]
            db.add(DetectionModel(
                video_id=video_id,
                track_id=obj["track_id"],
                class_name=obj["class_name"],
                first_seen_frame=0,
                last_seen_frame=0,
                frame_count=1,
                best_confidence=obj["best_confidence"],
                avg_confidence=obj["avg_confidence"],
                bbox_x1=bbox[0], bbox_y1=bbox[1], bbox_x2=bbox[2], bbox_y2=bbox[3],
            ))

        if video.latitude is not None and video.longitude is not None:
            db.add(HotspotPoint(
                video_id=video_id,
                mission_name=video.mission_name,
                latitude=video.latitude,
                longitude=video.longitude,
                depth_meters=video.depth_meters,
                debris_count=results["unique_objects_tracked"],
                severity_weight=results["severity_score"] / 100.0,
            ))

        video.processed_path = output_path
        video.status = ProcessingStatus.COMPLETED
        video.total_frames = 1
        video.frames_processed = 1
        video.total_objects_detected = results["total_objects_detected"]
        video.unique_objects_tracked = results["unique_objects_tracked"]
        video.avg_confidence = results["avg_confidence"]
        video.avg_fps = results["avg_fps"]
        video.processing_time_seconds = results["processing_time_seconds"]
        video.severity_score = results["severity_score"]
        video.severity_level = results["severity_level"]
        video.severity_breakdown_json = json.dumps(results["severity_breakdown"])
        video.completed_at = datetime.utcnow()
        db.commit()
    except Exception:
        traceback.print_exc()
        video = db.query(Video).filter(Video.id == video_id).first()
        if video:
            video.status = ProcessingStatus.FAILED
            db.commit()
    finally:
        db.close()


@router.post("/{video_id}/run")
def run_detection(
    video_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    if current_user.role != "admin" and video.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if video.status == ProcessingStatus.PROCESSING:
        raise HTTPException(status_code=409, detail="Video is already being processed")

    if video.media_type == "image":
        # Fast enough to just run inline and return the finished result immediately
        _run_image_pipeline(video_id)
        db.refresh(video)
        return {"detail": "Processing complete", "video_id": video_id, "status": video.status}

    background_tasks.add_task(_run_pipeline, video_id)
    return {"detail": "Processing started", "video_id": video_id}


@router.get("/{video_id}/progress")
def get_progress(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    progress = PROGRESS.get(video_id, {"processed": video.frames_processed, "total": video.total_frames})
    return {"status": video.status, **progress}
