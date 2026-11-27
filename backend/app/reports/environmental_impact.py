"""
Environmental impact reference data for the PDF report.

Important honesty note: these are widely-cited GENERAL estimates from marine
conservation literature (e.g. NOAA Marine Debris Program) about how long
debris materials typically persist in marine environments, not measurements
taken of this specific survey's debris. The report presents them clearly as
general reference context, not site-specific findings, to avoid overstating
what the computer-vision pipeline actually measured (object class, count,
confidence, spatial coverage - not material composition or age).
"""

# (low_years, high_years, note) - "low" and "high" are commonly cited
# reference bounds for marine environments; actual persistence varies with
# water temperature, depth, sunlight exposure, and material sub-type.
PERSISTENCE_ESTIMATES = {
    "plastic": (20, 450, "Fragments into microplastics long before fully breaking down; ingestion risk for fish, seabirds, and filter feeders."),
    "fishing_net": (400, 600, "Ghost nets continue entangling marine life for centuries; among the highest-priority debris types to remove."),
    "rubber": (50, 80, "Degrades into particulate matter; can leach additives as it breaks down."),
    "metal": (50, 200, "Corrodes over time; sharp/rusted edges pose injury risk to marine life and divers in the interim."),
    "glass": (1000, 10000, "Effectively non-biodegradable on human timescales; physical hazard risk stays roughly constant until removed."),
    "fabric": (5, 40, "Natural fibers degrade faster; synthetic fabrics behave closer to plastic and persist far longer."),
    "unknown": (10, 500, "Composition not confidently classified; treat as persistent until identified."),
}

RISK_TAGS = {
    "plastic": ["Ingestion risk", "Microplastic source"],
    "fishing_net": ["Entanglement risk", "Ghost fishing"],
    "rubber": ["Chemical leaching"],
    "metal": ["Physical injury risk", "Corrosion byproducts"],
    "glass": ["Physical injury risk"],
    "fabric": ["Entanglement risk (synthetic)"],
    "unknown": ["Unclassified risk"],
}


def estimate_impact(class_counts: dict) -> dict:
    """
    class_counts: {class_name: count} for this survey's unique tracked objects.
    Returns a summary used to build the report's environmental impact section.
    """
    rows = []
    all_risk_tags = set()
    max_persistence_high = 0
    dominant_class = None
    dominant_count = -1

    for cls, count in class_counts.items():
        key = cls.lower()
        low, high, note = PERSISTENCE_ESTIMATES.get(key, PERSISTENCE_ESTIMATES["unknown"])
        rows.append({
            "class_name": cls,
            "count": count,
            "persistence_range": f"{low:,}-{high:,} yrs",
            "note": note,
        })
        all_risk_tags.update(RISK_TAGS.get(key, RISK_TAGS["unknown"]))
        max_persistence_high = max(max_persistence_high, high)
        if count > dominant_count:
            dominant_count = count
            dominant_class = cls

    rows.sort(key=lambda r: r["count"], reverse=True)

    return {
        "rows": rows,
        "risk_tags": sorted(all_risk_tags),
        "max_persistence_high": max_persistence_high,
        "dominant_class": dominant_class,
    }
