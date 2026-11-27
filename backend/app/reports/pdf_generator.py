"""
Generates a professional environmental PDF report for a completed mission/video.
Uses ReportLab (pure Python, no external binary dependency) so it runs
identically in Docker/Render/Railway without extra system packages.
"""
import os
from datetime import datetime
from collections import Counter
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
import io
import json

from app.models.video import Video
from app.models.detection import Detection
from app.models.mission import HotspotPoint
from app.config import settings
from app.reports.environmental_impact import estimate_impact
from app.reports.hotspot_map import render_hotspot_plot

SEVERITY_COLORS = {
    "Low": colors.HexColor("#22c55e"),
    "Medium": colors.HexColor("#eab308"),
    "High": colors.HexColor("#f97316"),
    "Critical": colors.HexColor("#ef4444"),
}

BRAND_TEAL = colors.HexColor("#0e7490")
BRAND_LIGHT = colors.HexColor("#e0f2fe")
GRID_COLOR = colors.HexColor("#cbd5e1")


def _class_distribution(detections: list[Detection]) -> dict:
    return dict(Counter(d.class_name for d in detections))


def _cleanup_priority(severity_level: str) -> str:
    return {
        "Low": "Routine monitoring - no immediate cleanup action required.",
        "Medium": "Schedule cleanup within the next quarterly maintenance cycle.",
        "High": "Prioritize cleanup operation within 30 days; notify regional authority.",
        "Critical": "Immediate cleanup dispatch recommended; flag for emergency response team.",
    }.get(severity_level, "Review with marine biology team.")


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(GRID_COLOR)
    canvas.line(2 * cm, 1.6 * cm, A4[0] - 2 * cm, 1.6 * cm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(2 * cm, 1.2 * cm, "MarineGuard AI — Automated Marine Debris Environmental Report")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def generate_report(
    video: Video,
    detections: list[Detection],
    own_hotspots: list[HotspotPoint] | None = None,
    other_hotspots: list[HotspotPoint] | None = None,
) -> str:
    os.makedirs(settings.REPORTS_DIR, exist_ok=True)
    output_path = os.path.join(settings.REPORTS_DIR, f"report_video_{video.id}.pdf")
    own_hotspots = own_hotspots or []
    other_hotspots = other_hotspots or []

    doc = SimpleDocTemplate(output_path, pagesize=A4,
                             topMargin=2 * cm, bottomMargin=2.2 * cm,
                             leftMargin=2 * cm, rightMargin=2 * cm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("TitleCustom", parent=styles["Title"], textColor=colors.HexColor("#0f172a"))
    h2 = ParagraphStyle("H2Custom", parent=styles["Heading2"], textColor=BRAND_TEAL, spaceBefore=6)
    body = styles["BodyText"]
    small = ParagraphStyle("Small", parent=styles["BodyText"], fontSize=8.5, textColor=colors.HexColor("#475569"))

    story = []

    # --- Header banner ---
    header_table = Table([[
        Paragraph("<b>MarineGuard AI</b>", ParagraphStyle("Brand", parent=title_style, fontSize=20, textColor=colors.white)),
        Paragraph(f"Report generated<br/>{datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
                  ParagraphStyle("BrandSub", parent=small, textColor=colors.white, alignment=2)),
    ]], colWidths=[10 * cm, 5 * cm])
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#071a2e")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 14),
        ("RIGHTPADDING", (-1, 0), (-1, 0), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph("Marine Debris Environmental Report", styles["Heading3"]))
    story.append(Spacer(1, 0.5 * cm))

    # --- Executive Summary ---
    story.append(Paragraph("Executive Summary", h2))
    summary_text = (
        f"Mission <b>{video.mission_name}</b> analyzed {video.frames_processed} "
        f"{'frame' if video.media_type == 'image' else 'video frames'} and identified "
        f"<b>{video.unique_objects_tracked}</b> unique debris object(s) using automated computer-vision "
        f"detection{' and multi-object tracking' if video.media_type == 'video' else ''}. The composite pollution "
        f"severity score for this survey is <b>{video.severity_score}/100</b>, classified as "
        f"<b>{video.severity_level}</b>."
    )
    story.append(Paragraph(summary_text, body))
    story.append(Spacer(1, 0.5 * cm))

    # --- Mission Details Table ---
    story.append(Paragraph("Mission Details", h2))
    mission_rows = [
        ["Mission Name", video.mission_name],
        ["Media Type", video.media_type.capitalize()],
        ["Latitude", f"{video.latitude:.5f}" if video.latitude is not None else "N/A"],
        ["Longitude", f"{video.longitude:.5f}" if video.longitude is not None else "N/A"],
        ["Depth (m)", str(video.depth_meters) if video.depth_meters is not None else "N/A"],
        ["Survey Timestamp", video.mission_timestamp.strftime("%Y-%m-%d %H:%M") if video.mission_timestamp else "N/A"],
        ["Model Used", video.model_name],
        [f"{'Frames' if video.media_type == 'video' else 'Images'} Processed", str(video.frames_processed)],
        ["Average Detection Confidence", f"{video.avg_confidence * 100:.1f}%"],
        ["Processing Time", f"{video.processing_time_seconds:.1f}s"],
    ]
    table = Table(mission_rows, colWidths=[6 * cm, 9 * cm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), BRAND_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, GRID_COLOR),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.6 * cm))

    # --- Debris Count & Type Summary (explicit, top-level ask) ---
    dist = _class_distribution(detections)
    story.append(Paragraph("Debris Count & Type Summary", h2))
    total_count = sum(dist.values())
    if dist:
        count_rows = [["Debris Type", "Count", "% of Total"]]
        for cls, count in sorted(dist.items(), key=lambda x: -x[1]):
            pct = (count / total_count * 100) if total_count else 0
            count_rows.append([cls.capitalize(), str(count), f"{pct:.1f}%"])
        count_rows.append(["Total", str(total_count), "100.0%"])
        count_table = Table(count_rows, colWidths=[7 * cm, 4 * cm, 4 * cm])
        count_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_TEAL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#f1f5f9")),
            ("GRID", (0, 0), (-1, -1), 0.4, GRID_COLOR),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#f8fafc")]),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(count_table)
    else:
        story.append(Paragraph("No debris objects were detected in this survey.", body))
    story.append(Spacer(1, 0.6 * cm))

    # --- Severity Gauge ---
    story.append(Paragraph("Pollution Severity Assessment", h2))
    sev_color = SEVERITY_COLORS.get(video.severity_level, colors.grey)
    sev_table = Table([[f"{video.severity_level.upper()}  —  {video.severity_score}/100"]], colWidths=[15 * cm])
    sev_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), sev_color),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 14),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(sev_table)

    # Severity component breakdown, if persisted
    if video.severity_breakdown_json:
        try:
            breakdown = json.loads(video.severity_breakdown_json)
            comp_rows = [["Component", "Score (0-100)"]]
            labels = {
                "object_count_score": "Object Count",
                "density_score": "Spatial Density",
                "plastic_ratio_score": "Hazardous Material Ratio",
                "coverage_score": "Frame Coverage",
                "confidence_score": "Detection Confidence",
            }
            for key, label in labels.items():
                if key in breakdown:
                    comp_rows.append([label, f"{breakdown[key]:.1f}"])
            comp_table = Table(comp_rows, colWidths=[9 * cm, 6 * cm])
            comp_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
                ("GRID", (0, 0), (-1, -1), 0.3, GRID_COLOR),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story.append(Spacer(1, 0.3 * cm))
            story.append(comp_table)
        except (json.JSONDecodeError, TypeError):
            pass
    story.append(Spacer(1, 0.6 * cm))

    # --- Class Distribution Charts ---
    if dist:
        story.append(Paragraph("Detected Debris Composition", h2))
        drawing = Drawing(400, 200)
        pie = Pie()
        pie.x, pie.y = 150, 20
        pie.width, pie.height = 160, 160
        pie.data = list(dist.values())
        pie.labels = [f"{k} ({v})" for k, v in dist.items()]
        palette = [colors.HexColor(c) for c in
                   ["#06b6d4", "#0ea5e9", "#22c55e", "#eab308", "#f97316", "#ef4444", "#8b5cf6"]]
        for i in range(len(pie.data)):
            pie.slices[i].fillColor = palette[i % len(palette)]
        drawing.add(pie)
        story.append(drawing)
        story.append(Spacer(1, 0.4 * cm))

    # --- Estimated Environmental Impact (NEW) ---
    story.append(PageBreak())
    story.append(Paragraph("Estimated Environmental Impact", h2))
    story.append(Paragraph(
        "The figures below are widely-cited <b>general reference estimates</b> from marine conservation "
        "literature (e.g. NOAA Marine Debris Program) for how long each material typically persists in a "
        "marine environment. They describe the material category detected, not a measurement of this "
        "specific debris's age or condition.", small
    ))
    story.append(Spacer(1, 0.3 * cm))

    if dist:
        impact = estimate_impact(dist)
        impact_rows = [["Debris Type", "Count", "Est. Persistence", "Environmental Note"]]
        for row in impact["rows"]:
            impact_rows.append([
                row["class_name"].capitalize(), str(row["count"]), row["persistence_range"],
                Paragraph(row["note"], small),
            ])
        impact_table = Table(impact_rows, colWidths=[2.8 * cm, 1.6 * cm, 3 * cm, 6.6 * cm])
        impact_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BRAND_TEAL),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, GRID_COLOR),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(impact_table)
        story.append(Spacer(1, 0.4 * cm))

        if impact["risk_tags"]:
            tag_text = " &nbsp;•&nbsp; ".join(impact["risk_tags"])
            story.append(Paragraph(f"<b>Identified risk categories:</b> {tag_text}", body))
            story.append(Spacer(1, 0.3 * cm))

        story.append(Paragraph(
            f"If left in place, the debris in this survey (dominant material: "
            f"<b>{impact['dominant_class']}</b>) may persist in the marine environment for up to "
            f"approximately <b>{impact['max_persistence_high']:,} years</b> under typical conditions for "
            f"that material category. This underscores the value of active removal over passive degradation.",
            body
        ))
    else:
        story.append(Paragraph("No debris detected, so no environmental impact estimate applies to this survey.", body))
    story.append(Spacer(1, 0.6 * cm))

    # --- Debris Hotspot Localization (NEW) ---
    story.append(Paragraph("Debris Hotspot Localization", h2))
    if video.latitude is not None and video.longitude is not None:
        loc_rows = [["Field", "Value"]]
        loc_rows.append(["Latitude", f"{video.latitude:.5f}"])
        loc_rows.append(["Longitude", f"{video.longitude:.5f}"])
        loc_rows.append(["Depth", f"{video.depth_meters} m" if video.depth_meters is not None else "N/A"])
        loc_rows.append(["Debris Density at Site", f"{video.unique_objects_tracked} object(s)"])
        loc_table = Table(loc_rows, colWidths=[5 * cm, 10 * cm])
        loc_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), BRAND_LIGHT),
            ("GRID", (0, 0), (-1, -1), 0.4, GRID_COLOR),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(loc_table)
        story.append(Spacer(1, 0.4 * cm))

        try:
            other_points = [(h.latitude, h.longitude, h.mission_name) for h in other_hotspots]
            png_bytes = render_hotspot_plot(
                current_lat=video.latitude, current_lon=video.longitude,
                current_label=video.mission_name, other_points=other_points,
            )
            story.append(Image(io.BytesIO(png_bytes), width=14 * cm, height=9.4 * cm))
            story.append(Spacer(1, 0.2 * cm))
            story.append(Paragraph(
                "Note: this is a coordinate scatter plot, not a satellite or street map. "
                "Grey points (if shown) are other surveyed missions in the system for spatial context.",
                small
            ))
        except Exception as e:
            story.append(Paragraph(f"Location plot unavailable for this report ({type(e).__name__}).", small))
    else:
        story.append(Paragraph(
            "No GPS coordinates were recorded for this survey, so debris cannot be localized on a map. "
            "Enter latitude/longitude at upload time (or import a GPS CSV) for future surveys to enable "
            "hotspot mapping and localization.", body
        ))
    story.append(Spacer(1, 0.6 * cm))

    # --- Detected Objects Table ---
    story.append(PageBreak())
    story.append(Paragraph("Detected Objects (Deduplicated by Tracker ID)", h2))
    obj_rows = [["#", "Class", "Frames Seen", "Best Confidence", "Avg Confidence"]]
    for i, d in enumerate(detections[:60], start=1):  # cap table length
        obj_rows.append([
            str(i) if video.media_type == "image" else str(d.track_id),
            d.class_name, str(d.frame_count),
            f"{d.best_confidence * 100:.1f}%", f"{d.avg_confidence * 100:.1f}%"
        ])
    if len(detections) == 0:
        obj_rows.append(["—", "No objects detected", "—", "—", "—"])
    obj_table = Table(obj_rows, colWidths=[2 * cm, 4 * cm, 3 * cm, 3 * cm, 3 * cm])
    obj_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BRAND_TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID_COLOR),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
    ]))
    story.append(obj_table)
    story.append(Spacer(1, 0.6 * cm))

    # --- Recommendations & Conclusion ---
    story.append(Paragraph("Cleanup Priority & Recommendations", h2))
    story.append(Paragraph(_cleanup_priority(video.severity_level), body))
    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph(
        "Recommendations: deploy targeted retrieval at the coordinates identified above, prioritize "
        "high-persistence materials (fishing nets and plastics) due to long environmental persistence and "
        "entanglement/ingestion risk, and schedule a follow-up survey to measure accumulation rate at this site.",
        body
    ))
    story.append(Spacer(1, 0.6 * cm))

    story.append(Paragraph("Conclusion", h2))
    story.append(Paragraph(
        f"This automated survey provides a reproducible, quantitative baseline for mission "
        f"'{video.mission_name}'. Continued periodic monitoring at this location is recommended to track "
        f"pollution trends over time and measure the effectiveness of any cleanup interventions.", body
    ))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return output_path
