"""
Pollution severity scoring.

Combines several signals into a single 0-100 severity score, then maps
that score to a Low / Medium / High / Critical label. Weights are
deliberately explicit and tunable rather than hidden magic numbers.
"""
from typing import List, Dict

# Debris materials considered especially harmful/persistent get a higher weight
CLASS_HAZARD_WEIGHT = {
    "plastic": 1.0,
    "rubber": 0.85,
    "metal": 0.7,
    "glass": 0.6,
    "fabric": 0.5,
    "fishing_net": 1.0,
    "unknown": 0.6,
}

SEVERITY_THRESHOLDS = [
    (25, "Low"),
    (50, "Medium"),
    (75, "High"),
    (101, "Critical"),
]


def classify_severity(score: float) -> str:
    for threshold, label in SEVERITY_THRESHOLDS:
        if score < threshold:
            return label
    return "Critical"


def compute_severity(
    unique_objects: List[dict],
    total_frames: int,
    frame_area_fraction_covered: float = 0.0,
) -> Dict[str, float]:
    """
    Inputs:
      unique_objects: list of track summaries (from TrackAggregator.summarize())
      total_frames: number of frames processed in the video
      frame_area_fraction_covered: avg fraction of frame area covered by
        debris bounding boxes (0-1), a proxy for spatial density.

    Returns dict with component scores and the final composite score/level.
    """
    n = len(unique_objects)
    if n == 0 or total_frames == 0:
        return {
            "object_count_score": 0.0,
            "density_score": 0.0,
            "plastic_ratio_score": 0.0,
            "coverage_score": 0.0,
            "confidence_score": 0.0,
            "composite_score": 0.0,
            "severity_level": "Low",
        }

    # 1. Raw object count -> logarithmic-ish scaling so 100 objects isn't
    #    "infinitely" worse than 20; capped at 100.
    object_count_score = min(100.0, (n / 40.0) * 100.0)

    # 2. Density = unique objects per frame processed
    density = n / max(total_frames, 1)
    density_score = min(100.0, density * 500.0)

    # 3. Plastic (and other high-hazard material) percentage
    hazard_weighted = sum(CLASS_HAZARD_WEIGHT.get(o["class_name"].lower(), 0.6) for o in unique_objects)
    plastic_ratio_score = min(100.0, (hazard_weighted / n) * 100.0)

    # 4. Frame coverage (spatial extent of debris in view)
    coverage_score = min(100.0, frame_area_fraction_covered * 300.0)

    # 5. Average detection confidence (higher confidence => more certain
    #    the pollution assessment itself is reliable, nudges score slightly)
    avg_conf = sum(o["avg_confidence"] for o in unique_objects) / n
    confidence_score = avg_conf * 100.0

    composite = (
        object_count_score * 0.30 +
        density_score * 0.25 +
        plastic_ratio_score * 0.25 +
        coverage_score * 0.15 +
        confidence_score * 0.05
    )
    composite = round(min(100.0, composite), 2)

    return {
        "object_count_score": round(object_count_score, 2),
        "density_score": round(density_score, 2),
        "plastic_ratio_score": round(plastic_ratio_score, 2),
        "coverage_score": round(coverage_score, 2),
        "confidence_score": round(confidence_score, 2),
        "composite_score": composite,
        "severity_level": classify_severity(composite),
    }
