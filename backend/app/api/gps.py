import csv
import io
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.mission import HotspotPoint
from app.models.user import User
from app.schemas.video import HotspotOut
from app.utils.security import get_current_user

router = APIRouter(prefix="/api/gps", tags=["GPS & Mapping"])


@router.get("/hotspots", response_model=list[HotspotOut])
def list_hotspots(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """All GPS-tagged debris points, used to render markers + heatmap on the map page."""
    return db.query(HotspotPoint).order_by(HotspotPoint.timestamp.desc()).all()


@router.post("/hotspots/import-csv")
async def import_hotspot_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Bulk-import GPS metadata from a CSV with columns:
    mission_name, latitude, longitude, depth_meters, debris_count, severity_weight, timestamp
    """
    content = await file.read()
    try:
        reader = csv.DictReader(io.StringIO(content.decode("utf-8")))
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="File must be UTF-8 encoded CSV")

    created = 0
    for row in reader:
        try:
            db.add(HotspotPoint(
                mission_name=row.get("mission_name", "Imported Mission"),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                depth_meters=float(row["depth_meters"]) if row.get("depth_meters") else None,
                debris_count=int(row.get("debris_count", 0) or 0),
                severity_weight=float(row.get("severity_weight", 1.0) or 1.0),
            ))
            created += 1
        except (KeyError, ValueError):
            continue  # skip malformed rows rather than failing the whole import

    db.commit()
    return {"detail": f"Imported {created} GPS points"}


@router.get("/heatmap")
def get_heatmap_data(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Lightweight [lat, lng, intensity] triples - the shape Leaflet.heat expects."""
    points = db.query(HotspotPoint).all()
    return [[p.latitude, p.longitude, p.severity_weight] for p in points]
