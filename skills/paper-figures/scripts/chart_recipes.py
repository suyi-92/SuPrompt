"""Reusable publication chart recipes built on plot_style.py."""
import math
import numpy as np
from matplotlib.patches import ConnectionPatch, Rectangle
from plot_style import (
    STATE,
    bar_style,
    categorical_axes,
    interval_plot,
    log_axes,
    point_label,
    threshold_line,
)


def plot_diverging_ratio(ax, models, stats_list, limits, marks, *, narrow_cap_lw=None):
    """Draw R=1 diverging colored horizontal bars with true paired [min, max] range whiskers.

    stats_list: sequence of (ratio_of_medians, paired_min, paired_max), all finite, > 0,
    satisfying lo <= val <= hi and strictly contained inside limits.
    """
    if not models or len(models) != len(stats_list):
        raise ValueError(f"models ({len(models)}) and stats_list ({len(stats_list)}) must have equal nonzero length")
    lim_lo, lim_hi = map(float, limits)
    if not (math.isfinite(lim_lo) and math.isfinite(lim_hi) and 0 < lim_lo < 1.0 < lim_hi):
        raise ValueError(f"limits must strictly cover R=1.0 with 0 < lo < 1 < hi; got {limits}")
    validated = []
    for val, lo, hi in stats_list:
        val, lo, hi = float(val), float(lo), float(hi)
        if not (math.isfinite(val) and math.isfinite(lo) and math.isfinite(hi) and val > 0 and lo > 0 and hi >= lo):
            raise ValueError(f"Ratios must be finite and positive with hi >= lo: {(val, lo, hi)}")
        if not (lo <= val <= hi):
            raise ValueError(f"Central ratio {val} must lie within paired range [{lo}, {hi}]")
        if lo <= lim_lo or hi >= lim_hi:
            raise ValueError(f"Observed range [{lo}, {hi}] would be clipped by x-limits ({lim_lo}, {lim_hi}); widen limits")
        validated.append((val, lo, hi))

    pal = STATE["palette"]
    ours_style = bar_style(pal["primary"], opacity=0.85)
    base_style = bar_style(pal["secondary"], "///", opacity=0.28, lw=0.52)
    cross_style = bar_style(pal["slate"], opacity=0.75)
    cross_mec = pal["edges"].get(pal["slate"].upper(), pal["frame"])

    categorical_axes(ax, "y", models)
    log_axes(ax, "x", (lim_lo, lim_hi), marks, base=2)
    ax.set_ylim(len(models) - 0.34, -1.65)
    threshold_line(ax, 1.0, vertical=True, color=pal["text"], lw=0.85, ls="--", zorder=3)
    for i, (val, lo, hi) in enumerate(validated):
        st = ours_style if lo > 1.0 else base_style if hi < 1.0 else cross_style
        ax.barh(i, abs(val - 1.0), 0.56, left=min(val, 1.0), **st)
        interval_plot(ax, lo, hi, i, color=pal["frame"], lw=0.85, cap=4.4, cap_lw=narrow_cap_lw, zorder=4)
        if lo <= 1.0 <= hi:
            ax.plot(val, i, "o", ms=3.0, color=pal["slate"], mec=cross_mec, mew=0.48, zorder=5)
        if val >= 1.0:
            point_label(ax, max(hi, val), i, f"{val:.2f}", dx=4, ha="left")
        else:
            point_label(ax, min(lo, val), i, f"{val:.2f}", dx=-4, ha="right")


def add_zoom_inset(ax, roi_x, roi_y, inset_box, x_scale, plot_fn, *, connect_y_lo=None):
    """Derive both source Rectangle and linear inset limits from ONE exact ROI tuple."""
    x0, x1 = roi_x
    y0, y1 = roi_y
    pal = STATE["palette"]
    inset = ax.inset_axes(inset_box)
    inset.set(xlim=(x0 * x_scale, x1 * x_scale), ylim=(y0, y1))
    inset.tick_params(labelsize=7.5, pad=1.5, length=2.4)
    inset.minorticks_off()
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec=pal["base"], lw=0.55))
    y_bot = y0 if connect_y_lo is None else connect_y_lo
    for corner, y_anchor in ((0, y_bot), (1, y1)):
        ax.add_artist(ConnectionPatch((1, corner), (x0, y_anchor), inset.transAxes, ax.transData,
                                      color=pal["base"], lw=0.45, zorder=1))
    plot_fn(ax, 1.0)
    plot_fn(inset, x_scale)
    return inset


def plot_pooled_with_model_iqr(ax, centers, pooled_pct, per_model_pct_matrix, *, width=0.036, style=None):
    """Draw pooled weighted histogram overlaid with exact unweighted per-model [Q25, Q75] IQR endpoints."""
    x = np.asarray(centers, dtype=float)
    y = np.asarray(pooled_pct, dtype=float)
    mat = np.asarray(per_model_pct_matrix, dtype=float)
    if not (math.isfinite(float(width)) and float(width) > 0):
        raise ValueError(f"Bar width must be finite and positive; got {width}")
    if x.ndim != 1 or y.ndim != 1 or mat.ndim != 2 or len(x) < 1 or len(x) != len(y) or mat.shape[1] != len(x) or mat.shape[0] < 1:
        raise ValueError(f"Incompatible/empty shapes: centers={x.shape}, pooled={y.shape}, matrix={mat.shape}")
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(y)) and np.all(np.isfinite(mat))):
        raise ValueError("All histogram and per-model frequency inputs must be finite")
    if not (np.all((y >= 0.0) & (y <= 100.0)) and np.all((mat >= 0.0) & (mat <= 100.0))):
        raise ValueError("Pooled and per-model percentage frequencies must lie within [0, 100]")
    q25, q75 = np.percentile(mat, [25, 75], axis=0)
    ax.bar(x, y, float(width), **(bar_style() if style is None else style))
    ax.vlines(x, q25, q75, lw=0.70, color=STATE["palette"]["ink"], zorder=4)
    for end in (q25, q75):
        ax.hlines(end, x - float(width) * 0.25, x + float(width) * 0.25,
                  lw=0.65, color=STATE["palette"]["ink"], zorder=4)
