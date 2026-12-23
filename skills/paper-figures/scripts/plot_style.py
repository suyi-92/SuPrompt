"""Top-journal publication plotting module (Schemes A / B / C, cold-start verified)."""
import math
from pathlib import Path
import shutil
import subprocess

from cycler import cycler
import fitz
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import font_manager, patheffects as pe
from matplotlib import pyplot as plt
from matplotlib.colors import to_rgba, to_rgb
from matplotlib.ticker import AutoMinorLocator, LogLocator, NullFormatter, NullLocator

DPI = 300

# Preset physical column widths (inches): IEEE standard and 180mm Nature/TOG standard
WIDTH_PRESETS_IN = {
    "ieee_single": 3.48,
    "ieee_double": 7.16,
    "mm180_single": 88.0 / 25.4,
    "mm180_double": 180.0 / 25.4,
}

PALETTES = {
    "A": dict(
        ink="#000000", text="#333333", frame="#1F1F1F", grid="#E4E4E4",
        primary="#0072BD", primary_strict="#0068AE", secondary="#E05A2B",
        alert="#C82423", accent1="#2A9D8F", accent2="#7E57C2", accent3="#E69F00",
        mist="#C6D3DF", base="#7F8C96", slate="#8C96A0",
        edges={
            "#0072BD": "#004E82", "#0068AE": "#004777", "#E05A2B": "#B8431B",
            "#2A9D8F": "#1B6B61", "#7E57C2": "#54358A", "#E69F00": "#8F6200",
            "#C6D3DF": "#5C6F82", "#7F8C96": "#4D575E", "#8C96A0": "#4A5560",
            "#C82423": "#8C1514",
        },
    ),
    "B": dict(
        ink="#000000", text="#333333", frame="#222222", grid="#EBEBEB",
        primary="#2878B5", primary_strict="#246DA4", secondary="#E66101",
        alert="#C82423", accent1="#1B9E77", accent2="#7570B3", accent3="#E69F00",
        mist="#D2DFEA", base="#808080", slate="#8C96A0",
        edges={
            "#2878B5": "#1A527D", "#246DA4": "#174A70", "#E66101": "#A64500",
            "#1B9E77": "#116B50", "#7570B3": "#4F4B80", "#E69F00": "#9A6900",
            "#D2DFEA": "#6E8599", "#808080": "#4D4D4D", "#8C96A0": "#4A5560",
            "#C82423": "#8C1514",
        },
    ),
    "C": dict(
        ink="#000000", text="#333333", frame="#1F1F1F", grid="#E5E5E5",
        primary="#2E6F9E", primary_strict="#2E6F9E", secondary="#EE7B4D",
        alert="#C82423", accent1="#2CA068", accent2="#8C7AA9", accent3="#E69F00",
        accent4="#56B4E9", mist="#CFD8E0", base="#B4BCC4", slate="#9AA3AC",
        edges={
            "#2E6F9E": "#1E4B6C", "#EE7B4D": "#B8552D", "#2CA068": "#1D6F47",
            "#8C7AA9": "#5F4F78", "#E69F00": "#8F6200", "#56B4E9": "#2D7CA8",
            "#CFD8E0": "#6F7F8E", "#B4BCC4": "#69737D", "#9AA3AC": "#5C6670",
            "#C82423": "#8C1514",
        },
    ),
}

# Scheme-specific font candidates & verified PostScript prefixes (normalized without spaces)
FONT_SPECS = {
    "A": dict(
        family="serif",
        strict_candidates=["Times New Roman"],
        portable_candidates=["Times New Roman", "Nimbus Roman", "STIXGeneral"],
        strict_prefixes=("TimesNewRoman", "STIX"),
        portable_prefixes=("TimesNewRoman", "NimbusRom", "STIX"),
    ),
    "B": dict(
        family="sans-serif",
        strict_candidates=["Helvetica", "Arial"],
        portable_candidates=["Helvetica", "Arial", "Liberation Sans"],
        strict_prefixes=("Helvetica", "Arial", "STIX"),
        portable_prefixes=("Helvetica", "Arial", "LiberationSans", "STIX"),
    ),
    "C": dict(
        family="serif",
        strict_candidates=["Times New Roman", "Linux Libertine O"],
        portable_candidates=["Times New Roman", "Linux Libertine O", "Nimbus Roman", "STIXGeneral"],
        strict_prefixes=("TimesNewRoman", "LinLibertine", "LinuxLibertine", "STIX"),
        portable_prefixes=("TimesNewRoman", "LinLibertine", "LinuxLibertine", "NimbusRom", "STIX"),
    ),
}

STATE = {"scheme": "A", "palette": PALETTES["A"], "closed": True, "default_grid": "both"}


def linear_luminance_255(hex_color):
    """Exact linearized sRGB Rec.709 luminance scaled to [0, 255]."""
    rgb = to_rgb(hex_color)
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 255.0 * (0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2])


def grayscale_delta(hex_a, hex_b):
    """Absolute linear luminance separation in [0, 255]."""
    return abs(linear_luminance_255(hex_a) - linear_luminance_255(hex_b))


def resolve_font(scheme, strict=False):
    """Resolve an approved scheme font; fail fast if no approved candidate is installed."""
    spec = FONT_SPECS[scheme]
    pool = spec["strict_candidates"] if strict else spec["portable_candidates"]
    for name in pool:
        try:
            font_manager.findfont(name, fallback_to_default=False)
            return name
        except ValueError:
            continue
    raise RuntimeError(
        f"No approved {'strict' if strict else 'portable'} font found for Scheme {scheme}: {pool}"
    )


def apply_style(scheme="A", *, strict_gray=False, closed=None, strict_font=False):
    """Reset rcParams to clean baseline, then apply Scheme A (IEEE/JCP), B (Nature), or C (ACM TOG)."""
    if scheme not in PALETTES:
        raise ValueError(f"Unknown scheme {scheme!r}; expected 'A', 'B', or 'C'.")
    pal = dict(PALETTES[scheme])
    if strict_gray:
        pal["primary"] = pal["primary_strict"]
    is_closed = (scheme == "A") if closed is None else bool(closed)
    tick_dir = "in" if is_closed else "out"
    spine_lw = {"A": 0.68, "B": 0.70, "C": 0.65}[scheme]
    chosen_font = resolve_font(scheme, strict=strict_font)
    spec = FONT_SPECS[scheme]
    cycle_colors = [pal["primary"], pal["secondary"], pal["accent1"],
                    pal["accent2"], pal["accent3"], pal["alert"], pal["base"]]

    STATE.update(
        scheme=scheme, palette=pal, closed=is_closed,
        default_grid={"A": "both", "B": None, "C": "y"}[scheme],
    )

    mpl.rcdefaults()
    mpl.rcParams.update({
        "path.simplify": False,
        "text.usetex": False,
        "font.family": spec["family"],
        "font.serif": [chosen_font, *FONT_SPECS["A"]["portable_candidates"]],
        "font.sans-serif": [chosen_font, *FONT_SPECS["B"]["portable_candidates"]],
        # Always use STIX math so PDF math glyphs keep extractable Unicode semantics (avoid stixsans PUA)
        "mathtext.fontset": "stix",
        "mathtext.default": "it",
        "font.size": 8.0,
        "text.color": pal["ink"],

        "axes.prop_cycle": cycler(color=cycle_colors),
        "axes.edgecolor": pal["frame"],
        "axes.labelcolor": pal["ink"],
        "axes.labelsize": 8.5,
        "axes.labelpad": 3.5,
        "axes.linewidth": spine_lw,
        "axes.axisbelow": True,
        "axes.facecolor": "white",
        "axes.grid": False,
        "axes.spines.top": is_closed,
        "axes.spines.right": is_closed,
        "axes.spines.bottom": True,
        "axes.spines.left": True,

        "xtick.bottom": True,
        "ytick.left": True,
        "xtick.labelbottom": True,
        "ytick.labelleft": True,
        "xtick.top": is_closed,
        "ytick.right": is_closed,
        "xtick.minor.visible": is_closed,
        "ytick.minor.visible": is_closed,

        "grid.color": pal["grid"],
        "grid.linewidth": 0.38,
        "grid.linestyle": ":",

        "legend.frameon": (scheme == "A"),
        "legend.fancybox": False,
        "legend.framealpha": 0.94,
        "legend.edgecolor": "#CCCCCC",
        "legend.facecolor": "#FFFFFF",
        "legend.fontsize": 8.0,
        "legend.labelcolor": pal["ink"],

        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "pdf.use14corefonts": False,
        "figure.dpi": 144,
        "figure.facecolor": "white",
        "figure.autolayout": False,
        "figure.constrained_layout.use": False,
        "savefig.facecolor": "white",
        "savefig.transparent": False,
        "savefig.bbox": None,
        "hatch.linewidth": 0.55,
        "axes.unicode_minus": True,

        **{
            f"{a}tick.{key}": val
            for a in "xy"
            for key, val in (
                ("direction", tick_dir),
                ("color", pal["frame"]),
                ("labelcolor", pal["ink"]),
                ("labelsize", 8.0),
                ("major.size", 3.2),
                ("minor.size", 1.7),
                ("major.width", 0.65),
                ("minor.width", 0.48),
                ("major.pad", 3.0),
            )
        },
    })
    return pal


def get_series():
    """Return locked primary/secondary/exploratory/guide styles for active scheme."""
    pal = STATE["palette"]
    primary = dict(color=pal["primary"], marker="o", ms=4.0, lw=1.35, ls="-",
                   mfc=pal["primary"], mec=pal["primary"], mew=0.55)
    secondary = dict(color=pal["secondary"], marker="s", ms=3.8, lw=1.30, ls=(0, (4, 2)),
                     mfc=pal["secondary"], mec=pal["secondary"], mew=0.55)
    exploratory = dict(color=pal["primary"], marker="D", ms=3.8, mfc=pal["primary"],
                       mec=pal["ink"], mew=0.45, ls="none")
    guide = dict(color="#666666", lw=0.75, ls=(0, (4, 2.5)), zorder=1)
    return dict(primary=primary, secondary=secondary, exploratory=exploratory, guide=guide)


def bar_style(color=None, hatch=None, *, opacity=0.86, lw=0.48, edge_style=None):
    """Bar styling with opaque PDF hatch ink independent of translucent fill.
    Defaults use opacity=0.86; pass opacity=0.26..0.28 for soft hatched bars.
    edge_style: None (auto: 'white_gap' for Scheme C, 'matched' for A/B), 'matched', 'white_gap', or 'none'.
    """
    pal = STATE["palette"]
    col = pal["primary"] if color is None else color
    alpha = float(opacity)
    resolved_edge = ("white_gap" if STATE["scheme"] == "C" else "matched") if edge_style is None else edge_style
    if resolved_edge == "white_gap":
        ec, edge_lw = "white", lw
    elif resolved_edge == "none":
        ec, edge_lw = "none", 0.0
    else:
        ec, edge_lw = pal["edges"].get(col.upper(), pal["frame"]), lw
    style = dict(fc=to_rgba(col, alpha), ec=ec, lw=edge_lw)
    if hatch:
        style["path_effects"] = [
            pe.Normal(),
            pe.PathPatchEffect(fc="none", ec=col, lw=0, hatch=hatch),
        ]
    return style


def canvas(height_in, width="ieee_double"):
    """Create fixed physical-width canvas (width may be preset key or float inches)."""
    w = WIDTH_PRESETS_IN[width] if isinstance(width, str) else float(width)
    return plt.figure(figsize=(w, float(height_in)))


def coords(fig, x_pt, y_pt):
    w, h = fig.get_size_inches() * 72.0
    return x_pt / w, 1.0 - y_pt / h


def panel(fig, x_pt, y_pt, w_pt, h_pt, *, grid="scheme", xmode="linear", ymode="linear"):
    """Add exact-pt axes; respects scheme grid & prevents illegal minor ticks on discrete axes."""
    left, bottom = coords(fig, x_pt, y_pt + h_pt)
    w, h = fig.get_size_inches() * 72.0
    ax = fig.add_axes([left, bottom, w_pt / w, h_pt / h])
    ax.grid(False)
    for axis, mode in ((ax.xaxis, xmode), (ax.yaxis, ymode)):
        if mode == "linear" and STATE["closed"]:
            axis.set_minor_locator(AutoMinorLocator(2))
        elif mode in ("categorical", "integer"):
            axis.set_minor_locator(NullLocator())
    use_grid = STATE["default_grid"] if grid == "scheme" else grid
    if use_grid:
        ax.grid(axis=use_grid, which="major")
    return ax


def panel_heading(fig, x_pt, y_pt, letter, title):
    """Unified heading: '(a) Title' for Schemes A/C, bold lowercase 'a  Title' for Scheme B."""
    if STATE["scheme"] == "B":
        tag, dx = letter.lower(), 11.0
    else:
        tag, dx = f"({letter.lower()})", 15.0
    fig.text(*coords(fig, x_pt, y_pt), tag, va="baseline", fontsize=9.5, weight="bold")
    fig.text(*coords(fig, x_pt + dx, y_pt), title, va="baseline", fontsize=9.0, weight="normal")


def categorical_axes(ax, axis, labels):
    line = ax.xaxis if axis == "x" else ax.yaxis
    line.set_ticks(range(len(labels)), labels)
    line.set_minor_locator(NullLocator())
    ax.tick_params(axis=axis, length=0)
    if axis == "y":
        ax.set_ylim(len(labels) - 0.34, -0.66)
    else:
        ax.set_xlim(-0.5, len(labels) - 0.5)


def integer_axes(ax, axis, ticks, limits=None):
    line = ax.xaxis if axis == "x" else ax.yaxis
    line.set_ticks(ticks, [f"{int(v):,}" for v in ticks])
    line.set_minor_locator(NullLocator())
    if limits is not None:
        getattr(ax, f"set_{axis}lim")(limits)


def _format_log_mark(m, base=10):
    if base == 10:
        exp = math.log10(m)
        k = int(round(exp))
        if abs(exp - k) < 1e-9:
            return rf"$10^{{{k}}}$" if (k <= -3 or k >= 4) else f"{m:g}"
    elif base == 2:
        exp2 = math.log2(m)
        k2 = int(round(exp2))
        if abs(exp2 - k2) < 1e-9:
            s2 = f"{m:g}"
            if 1e-3 <= m < 1e4 and "e" not in s2.lower():
                return s2
            return rf"$2^{{{k2}}}$"
    s = f"{m:g}"
    if "e" in s.lower() or m < 1e-3 or m >= 1e5:
        exp10 = math.log10(m)
        k_floor = int(math.floor(exp10))
        coeff = m / (10.0 ** k_floor)
        if abs(coeff - 1.0) < 1e-9:
            return rf"$10^{{{k_floor}}}$"
        return rf"${coeff:g}\times 10^{{{k_floor}}}$"
    return s


def log_axes(ax, axis, limits, marks, labels=None, base=10, minor=None):
    """Safe log axis: validates bounds, locks limits AFTER ticks, and formats every mark cleanly."""
    lo, hi = map(float, limits)
    if not (math.isfinite(lo) and math.isfinite(hi) and 0 < lo < hi):
        raise ValueError(f"Log limits must satisfy 0 < lo < hi; got {limits}")
    if any(not math.isfinite(float(m)) or float(m) <= 0 for m in marks):
        raise ValueError(f"Log tick marks must be finite and strictly positive; got {marks}")
    getattr(ax, f"set_{axis}scale")("log", base=base)
    line = ax.xaxis if axis == "x" else ax.yaxis
    if labels is None:
        labels = [_format_log_mark(float(m), base=base) for m in marks]
    line.set_ticks(marks, labels)
    getattr(ax, f"set_{axis}lim")((lo, hi))
    use_minor = STATE["closed"] if minor is None else bool(minor)
    if not use_minor:
        subs = ()
    elif base == 2:
        subs = (1.25, 1.5, 1.75)
    elif base == 10:
        subs = (2, 5) if hi / lo > 1e6 else tuple(range(2, 10))
    else:
        subs = ()
    line.set_minor_locator(LogLocator(base=base, subs=subs, numticks=100) if subs else NullLocator())
    line.set_minor_formatter(NullFormatter())


def shared_legend(fig, x_pt, y_pt, handles, *, ncol=None, **kwargs):
    """External shared legend: strictly borderless; accepts ncol without TypeError."""
    if kwargs.pop("frameon", False):
        raise ValueError("External shared_legend must remain borderless (frameon=False).")
    opts = dict(
        frameon=False, borderpad=0.35, labelspacing=0.30,
        handlelength=2.0, handletextpad=0.45, columnspacing=1.2, borderaxespad=0.45,
        ncol=len(handles) if ncol is None else int(ncol),
    )
    opts.update(kwargs)
    return fig.legend(handles=handles, loc="center", bbox_to_anchor=coords(fig, x_pt, y_pt), **opts)


def inside_legend(ax, *args, lw=0.55, **kwargs):
    """In-plot legend: Scheme A uses thin 0.55 pt #CCCCCC box; B/C default borderless."""
    lg = ax.legend(*args, **kwargs)
    if lg is not None and lg.get_frame_on():
        lg.get_frame().set_linewidth(lw)
    return lg


def threshold_line(ax, value, vertical=False, **kwargs):
    return (ax.axvline if vertical else ax.axhline)(value, **{**get_series()["guide"], **kwargs})


def point_label(ax, x, y, label, dx=0, dy=0, ha="center", **kwargs):
    kwargs.setdefault("clip_on", False)
    return ax.annotate(label, (x, y), xytext=(dx, dy), textcoords="offset points",
                       ha=ha, va="center", **kwargs)


def interval_plot(ax, lo, hi, y, *, color=None, lw=0.8, cap=4.6, cap_lw=None, zorder=2):
    """Draw exact [lo, hi] horizontal range with decoupled cap stroke width for narrow ranges."""
    c = STATE["palette"]["ink"] if color is None else color
    return ax.plot([lo, hi], [y, y], color=c, lw=lw, marker="|", ms=cap,
                   mew=lw if cap_lw is None else cap_lw, zorder=zorder)[0]


def _iter_all_axes(fig):
    """Yield every axes in fig including nested child_axes (e.g., inset_axes), deduplicated."""
    seen, stack = set(), list(fig.axes)
    while stack:
        ax = stack.pop(0)
        if id(ax) in seen:
            continue
        seen.add(id(ax))
        yield ax
        stack.extend(getattr(ax, "child_axes", ()))


def check_bounds(fig, pad_pt=0.25):
    """Fail fast if any visible figure/axes/inset legend, text, annotation, title, offset text, label, or in-view tick overflows canvas."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    fw, fh = fig.bbox.width, fig.bbox.height
    pad_px = pad_pt * fig.dpi / 72.0
    artists = [*fig.legends, *fig.texts]
    for ax in _iter_all_axes(fig):
        if not ax.get_visible():
            continue
        if ax.get_legend() is not None:
            artists.append(ax.get_legend())
        for txt in ax.texts:
            if not txt.get_visible():
                continue
            clipped_to_region = txt.get_clip_on() and (txt.get_clip_box() is not None or txt.get_clip_path() is not None)
            if not clipped_to_region:
                artists.append(txt)
        for lbl in (ax.title, getattr(ax, "_left_title", None), getattr(ax, "_right_title", None)):
            if lbl is not None and lbl.get_visible() and lbl.get_text().strip():
                artists.append(lbl)
        if not ax.axison:
            continue
        for axis in (ax.xaxis, ax.yaxis):
            if not axis.get_visible():
                continue
            for lbl in (axis.label, axis.get_offset_text()):
                if lbl is not None and lbl.get_visible() and lbl.get_text().strip():
                    artists.append(lbl)
            tr = axis.get_transform()
            v0, v1 = axis.get_view_interval()
            t0, t1 = float(tr.transform(v0)), float(tr.transform(v1))
            if not (math.isfinite(t0) and math.isfinite(t1)):
                continue
            t_lo, t_hi = (t0, t1) if t0 <= t1 else (t1, t0)
            t_tol = 1e-6 * max(abs(t_hi - t_lo), 1.0)
            for tk in [*axis.get_major_ticks(), *axis.get_minor_ticks()]:
                if not tk.get_visible():
                    continue
                loc = tk.get_loc()
                try:
                    t_loc = float(tr.transform(loc))
                except (ValueError, FloatingPointError):
                    continue
                if not (math.isfinite(t_loc) and (t_lo - t_tol <= t_loc <= t_hi + t_tol)):
                    continue
                for lbl in (tk.label1, tk.label2):
                    if lbl.get_visible() and lbl.get_text().strip():
                        artists.append(lbl)
    for artist in artists:
        if not artist.get_visible():
            continue
        bb = artist.get_window_extent(renderer=renderer)
        if bb.width <= 0 and bb.height <= 0:
            continue
        if bb.x0 < -pad_px or bb.x1 > fw + pad_px or bb.y0 < -pad_px or bb.y1 > fh + pad_px:
            raise ValueError(
                f"Artist overflows canvas ({fw:.1f}x{fh:.1f} px): bbox=({bb.x0:.1f},{bb.y0:.1f},{bb.x1:.1f},{bb.y1:.1f})"
            )


def render_preview(pdf_path, png_path, dpi=DPI):
    """Prefer pdftoppm when available; fall back seamlessly to PyMuPDF (fitz)."""
    if shutil.which("pdftoppm"):
        subprocess.run(
            ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", str(pdf_path), str(Path(png_path).with_suffix(""))],
            check=True,
        )
    else:
        with fitz.open(pdf_path) as doc:
            doc[0].get_pixmap(dpi=dpi, alpha=False).save(str(png_path))


def save_vector(fig, out_dir, stem, *, check_overflow=True):
    """Check bounds, save deterministic pure-vector PDF, and render 300 dpi preview PNG."""
    if check_overflow:
        check_bounds(fig)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    pdf = out / f"{stem}.pdf"
    png = out / f"{stem}.png"
    fig.savefig(pdf, metadata={"CreationDate": None})
    plt.close(fig)
    render_preview(pdf, png, dpi=DPI)
    return pdf, png
