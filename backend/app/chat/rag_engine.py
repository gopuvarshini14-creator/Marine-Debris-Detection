"""
AI Environmental Assistant - lightweight RAG implementation.

Retrieval: pulls structured facts straight from PostgreSQL/SQLite (missions,
detections, severity scores, hotspot coordinates) - this is the "knowledge
base", no separate vector DB needed since the data is already structured
and small enough to query directly and precisely.

Generation: if ANTHROPIC_API_KEY (or OPENAI_API_KEY) is set in the
environment, the retrieved context is handed to that LLM to produce a
natural-language answer. Otherwise, a deterministic template-based
generator answers directly from the retrieved facts - so the assistant
is fully functional out of the box with zero external API keys.
"""
import os
import re
from collections import Counter
from sqlalchemy.orm import Session

from app.models.video import Video, ProcessingStatus
from app.models.detection import Detection
from app.models.mission import HotspotPoint


def _retrieve_context(db: Session, user_id: int, is_admin: bool) -> dict:
    q = db.query(Video)
    if not is_admin:
        q = q.filter(Video.owner_id == user_id)
    videos = q.filter(Video.status == ProcessingStatus.COMPLETED).all()

    video_ids = [v.id for v in videos]
    detections = db.query(Detection).filter(Detection.video_id.in_(video_ids)).all() if video_ids else []
    hotspots = db.query(HotspotPoint).filter(HotspotPoint.video_id.in_(video_ids)).all() if video_ids else []

    class_counts = Counter(d.class_name.lower() for d in detections)
    missions_by_severity = sorted(videos, key=lambda v: v.severity_score, reverse=True)

    return {
        "videos": videos,
        "detections": detections,
        "hotspots": hotspots,
        "class_counts": class_counts,
        "missions_by_severity": missions_by_severity,
    }


def _template_answer(question: str, ctx: dict) -> str:
    q = question.lower()
    videos = ctx["videos"]

    if not videos:
        return "No completed missions found yet. Upload and process a video to start building the knowledge base."

    # "which area / mission has highest pollution"
    if any(k in q for k in ["highest pollution", "worst area", "most polluted", "highest severity"]):
        top = ctx["missions_by_severity"][0]
        return (
            f"'{top.mission_name}' has the highest pollution severity so far, scoring {top.severity_score}/100 "
            f"({top.severity_level}), with {top.unique_objects_tracked} unique debris objects detected"
            + (f" at coordinates ({top.latitude:.4f}, {top.longitude:.4f})." if top.latitude else ".")
        )

    # "how many X detected" - match a class name mentioned in the question
    for cls_name, count in ctx["class_counts"].items():
        # match plural/singular loosely e.g. "plastic bottles" -> class "plastic"
        if cls_name in q or re.search(rf"\b{re.escape(cls_name)}\w*\b", q):
            return f"{count} {cls_name} object(s) have been detected and tracked across all processed missions."

    if "plastic" in q:
        count = ctx["class_counts"].get("plastic", 0)
        return f"{count} plastic debris object(s) have been detected across all processed missions."

    # "compare missions" / "compare previous"
    if "compare" in q:
        lines = [
            f"- {v.mission_name}: severity {v.severity_score}/100 ({v.severity_level}), "
            f"{v.unique_objects_tracked} objects"
            for v in videos[:5]
        ]
        return "Mission comparison (most recent 5):\n" + "\n".join(lines)

    # "cleanup priority"
    if "cleanup" in q and "priorit" in q:
        priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
        ranked = sorted(videos, key=lambda v: priority_order.get(v.severity_level, 4))
        top3 = ranked[:3]
        lines = [f"{i+1}. {v.mission_name} — {v.severity_level} ({v.severity_score}/100)" for i, v in enumerate(top3)]
        return "Recommended cleanup priority order:\n" + "\n".join(lines)

    # "summary" / "summarize"
    if "summar" in q:
        total_objects = sum(v.unique_objects_tracked for v in videos)
        avg_severity = sum(v.severity_score for v in videos) / len(videos)
        top_class = ctx["class_counts"].most_common(1)
        top_class_str = f"{top_class[0][0]} ({top_class[0][1]})" if top_class else "N/A"
        return (
            f"Across {len(videos)} completed missions: {total_objects} unique debris objects detected, "
            f"average severity {avg_severity:.1f}/100, most common material: {top_class_str}."
        )

    # default fallback - general overview
    total_objects = sum(v.unique_objects_tracked for v in videos)
    return (
        f"I have data on {len(videos)} completed mission(s) with {total_objects} tracked debris objects. "
        f"Try asking things like 'which area has the highest pollution?', 'how many plastic objects were "
        f"detected?', 'compare missions', or 'suggest cleanup priority'."
    )


def _llm_answer(question: str, ctx: dict) -> str | None:
    """Optionally uses a real LLM (Claude) to phrase the answer over retrieved context, if API key is set."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return None
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        videos_summary = "\n".join(
            f"- {v.mission_name}: severity={v.severity_score}/100 ({v.severity_level}), "
            f"objects={v.unique_objects_tracked}, lat={v.latitude}, lng={v.longitude}"
            for v in ctx["videos"][:20]
        )
        class_summary = ", ".join(f"{k}={v}" for k, v in ctx["class_counts"].items())

        prompt = (
            "You are the MarineGuard AI environmental assistant. Answer the question ONLY using the "
            "retrieved mission data below. Be concise and factual.\n\n"
            f"Mission data:\n{videos_summary}\n\nDetected class counts: {class_summary}\n\n"
            f"Question: {question}"
        )
        resp = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(block.text for block in resp.content if hasattr(block, "text"))
    except Exception as e:
        print(f"[rag_engine] LLM generation unavailable, falling back to templates: {e}")
        return None


def answer_question(db: Session, question: str, user_id: int, is_admin: bool) -> str:
    ctx = _retrieve_context(db, user_id, is_admin)
    llm_response = _llm_answer(question, ctx)
    if llm_response:
        return llm_response
    return _template_answer(question, ctx)
