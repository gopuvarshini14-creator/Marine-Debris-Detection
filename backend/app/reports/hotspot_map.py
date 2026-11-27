"""
Renders a simple scatter-style location plot (latitude vs longitude) for the
PDF report's hotspot localization section. This is NOT a real basemap/tile
map (no internet access at PDF-generation time, and no map tile license is
assumed) - it's a deliberately plain coordinate plot that places this
survey's point in context against other recorded missions, with gridlines
and axis labels making clear it's a coordinate chart, not a satellite map.
"""
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def render_hotspot_plot(
    current_lat: float,
    current_lon: float,
    current_label: str,
    other_points: list[tuple[float, float, str]],
) -> bytes:
    """Returns PNG bytes of a lat/lon scatter plot, current mission highlighted."""
    fig, ax = plt.subplots(figsize=(6.2, 4.2), dpi=150)
    fig.patch.set_facecolor("white")

    if other_points:
        other_lats = [p[0] for p in other_points]
        other_lons = [p[1] for p in other_points]
        ax.scatter(other_lons, other_lats, c="#94a3b8", s=40, alpha=0.6,
                   edgecolors="none", label="Other surveyed missions", zorder=2)

    ax.scatter([current_lon], [current_lat], c="#f97316", s=160, marker="*",
               edgecolors="#7c2d12", linewidths=0.8, label=current_label, zorder=3)

    ax.set_xlabel("Longitude", fontsize=9, color="#334155")
    ax.set_ylabel("Latitude", fontsize=9, color="#334155")
    ax.set_title("Survey Location (coordinate plot, not a satellite map)", fontsize=10, color="#0e7490")
    ax.grid(True, linestyle="--", alpha=0.3)
    ax.tick_params(labelsize=8, colors="#334155")
    for spine in ax.spines.values():
        spine.set_color("#cbd5e1")
    ax.legend(fontsize=7, loc="best", framealpha=0.9)

    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format="png", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return buf.read()
