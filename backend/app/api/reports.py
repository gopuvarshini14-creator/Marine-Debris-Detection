import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.video import Video, ProcessingStatus
from app.models.detection import Detection
from app.models.mission import HotspotPoint
from app.models.report import Report
from app.models.user import User
from app.utils.security import get_current_user
from app.reports.pdf_generator import generate_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.post("/{video_id}/generate")
def generate_pdf_report(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    if current_user.role != "admin" and video.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if video.status != ProcessingStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Video must finish processing before a report can be generated")

    detections = db.query(Detection).filter(Detection.video_id == video_id).all()
    own_hotspots = db.query(HotspotPoint).filter(HotspotPoint.video_id == video_id).all()
    other_hotspots = db.query(HotspotPoint).filter(HotspotPoint.video_id != video_id).limit(200).all()
    path = generate_report(video, detections, own_hotspots=own_hotspots, other_hotspots=other_hotspots)

    report = Report(video_id=video_id, file_path=path)
    db.add(report)
    db.commit()
    db.refresh(report)
    return {"detail": "Report generated", "report_id": report.id}


@router.get("/{video_id}/download")
def download_report(video_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    report = (
        db.query(Report).filter(Report.video_id == video_id).order_by(Report.generated_at.desc()).first()
    )
    if not report or not os.path.exists(report.file_path):
        raise HTTPException(status_code=404, detail="No report found - generate one first")
    return FileResponse(report.file_path, filename=f"MarineGuard_Report_{video_id}.pdf", media_type="application/pdf")


@router.get("")
def list_reports(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Report).join(Video)
    if current_user.role != "admin":
        q = q.filter(Video.owner_id == current_user.id)
    reports = q.order_by(Report.generated_at.desc()).all()
    return [{"id": r.id, "video_id": r.video_id, "generated_at": r.generated_at} for r in reports]
