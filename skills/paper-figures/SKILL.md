---
name: paper-figures
description: Design, refactor, and publication-gate figures for top journals and conferences (IEEE Transactions, JCP/CMAME/IJNME/SISC, Nature Portfolio, ACM TOG/SIGGRAPH). Use when creating or upgrading scientific 2D data plots, diverging ratio charts, zoomed insets, distribution+IQR plots, or 3D schematics with verified colorblind/grayscale-safe palettes, exact column-width lock, and -O-safe PDF/PNG verification.
---

# Top-Journal Scientific Figure Craft (`paper-figures`)

Create or refactor publication-grade scientific figures using verified style modules, chart recipes, and automated `-O`-safe PDF/PNG delivery gates.

## 1. Choose a Visual Scheme & Column Width

Pick **one** scheme matching the target venue (keep consistent across the entire manuscript):

| Scheme | Target Venues | Default Frame & Ticks | Default Grid | Legend | Fonts (Body + Math) | Primary / Contrast (`Δ(255Y)`) |
| --- | --- | --- | --- | --- | --- | --- |
| **`A`** | IEEE Transactions, JCP, CMAME, IJNME, SISC | Closed 4-side box (`0.68 pt`), inward major/minor ticks | `both` (`#E4E4E4`) | External borderless; in-plot `0.55 pt #CCCCCC` box | Times New Roman + STIX | `#0072BD` vs `#E05A2B` (`19.44`; strict `#0068AE` = `26.46`) |
| **`B`** | Nature Communications, Nature Comput. Sci. | Open L-frame (`0.70 pt`), outward major ticks | `None` | Borderless (or direct labels) | Helvetica / Arial + STIX *(never `stixsans`)* | `#2878B5` vs `#E66101` (`20.79`; strict `#246DA4` = `29.02`) |
| **`C`** | ACM TOG, SIGGRAPH, SGP | Open L-frame (`0.65 pt`), outward major ticks | `y` (`#E5E5E5`) | Direct colored labels / external borderless | Times New Roman / Linux Libertine + STIX | `#2E6F9E` vs `#EE7B4D` (`47.07`), `white_gap` bar edges |

- **Width presets** (`WIDTH_PRESETS_IN` in [scripts/plot_style.py](scripts/plot_style.py)): `ieee_single` (`3.48 in`), `ieee_double` (`7.16 in`), `mm180_single` (`88 mm`), `mm180_double` (`180 mm`), or an explicit float width in inches.
- **Community exceptions**: Dense dual-axis or log-zoom plots in Schemes B/C may opt into `apply_style(scheme, closed=True)`. Full palette tables, typography hierarchy, chart selection guide, 3D schematic pipelines (`3D-Hybrid-v2` / `3D-Vector-v2`), and LaTeX tips live in [references/palettes-and-3d.md](references/palettes-and-3d.md).

## 2. Six Visual Iron Laws

1. **Color-first, grayscale-safe**: Modern top-venue 2D plots are almost universally colored (empirical 32-paper survey: only 1/32 near-B&W). Use color + linestyle + marker + hatch triple redundancy (`grayscale_delta >= 18`); for pure-color surfaces without hatching or strict grayscale print, use `strict_gray=True` / post-composite luminance separation `>= 25`.
2. **Never draw bold black boxes around external shared legends**: `shared_legend()` enforces `frameon=False`. In-plot legends use thin `0.55 pt #CCCCCC` borders (Scheme A) or borderless (Schemes B/C).
3. **Match frame and ticks to venue**: Closed box + inward ticks for Scheme A; open L-frame + outward major ticks (no minor ticks) for Schemes B/C unless a dense dual-axis plot needs `closed=True`.
4. **No dashboard/Excel aesthetics**: Forbid cross-panel table rule lines, unencoded floating numeric columns outside axes, rounded marketing badges, and paragraph explanations inside the plot area.
5. **Data truthfulness**: Never apply visual `offset` shifts on continuous numeric axes, inflate narrow error ranges, or spline-smooth discrete measurements. Deterministic slot spreading (e.g., `i + linspace(-0.31, 0.31, n)`) is permitted **only** inside nominal categorical slots and must be documented in the caption.
6. **1:1 physical sizing, zero `bbox_inches="tight"`**: Lock exact printed column width via `canvas(height_in, width=...)` and `savefig.bbox=None`. Always run `check_bounds(fig)` before saving (done automatically by `save_vector()`).

## 3. Standard Execution Workflow

All runnable code is self-contained inside this skill's `scripts/` directory (Python `>= 3.9`, `matplotlib >= 3.8`, `numpy`, `Pillow`, `PyMuPDF`; optional Poppler `pdftoppm` with automatic `PyMuPDF` fallback):

1. **Import or vendor the scripts**: Add `<skill_dir>/scripts` to `sys.path` (or copy the three files into the paper project's `scripts/` directory):
   - [scripts/plot_style.py](scripts/plot_style.py) — `apply_style()`, `get_series()`, `bar_style()`, `canvas()`, `panel()`, `panel_heading()`, `categorical_axes()`, `integer_axes()`, `log_axes()`, `shared_legend()`, `inside_legend()`, `point_label()`, `interval_plot()`, `check_bounds()`, `save_vector()`, `grayscale_delta()`.
   - [scripts/chart_recipes.py](scripts/chart_recipes.py) — `plot_diverging_ratio()`, `add_zoom_inset()`, `plot_pooled_with_model_iqr()`.
   - [scripts/verify_plot.py](scripts/verify_plot.py) — `-O`-safe `verify_figure()` publication gate.
2. **Generate 2D vector figures**:
   - Call `apply_style(scheme)` first (resets polluted `rcParams` via `mpl.rcdefaults()`).
   - Build exact-pt panels with `panel()` and `panel_heading()`, avoiding `0.5` minor ticks on integer/categorical axes (`ymode="integer"` / `"categorical"`).
   - Always format decimals with leading zeros (`0.25`, not `.25`), keep scientific ticks in LaTeX math (`$10^{-6}$`), and avoid STIX `\mathcal{L}`/`\mathcal{E}` (which emit PUA glyphs in `STIXNonUnicode`; use `\mathscr{L}` or regular italic instead).
   - Save via `pdf, png = save_vector(fig, out_dir, stem)` (runs `check_bounds()` automatically and writes deterministic PDF + 300 dpi PNG preview).
3. **Generate 3D schematics or mesh renders** (see [references/palettes-and-3d.md](references/palettes-and-3d.md)):
   - Replace hand-coded 2D pseudo-3D with real 3D geometry, positive-orientation/volume checks, shared orthographic camera basis, and matte-clay linear-RGB lighting (`3D-Hybrid-v2` 600 dpi `4×` supersampled geometry + XeLaTeX/TikZ vector labels, or `3D-Vector-v2` pure-vector orthographic TikZ).
   - Verify post-composite mask luminance delta `>= 25` between highlighted/protected surfaces and background surfaces.
4. **Run the mandatory automated gate (`verify_figure`)**:
   - Always pass explicit `expected_in=(width_in, height_in)` for all three modes:
     ```python
     from verify_plot import verify_figure

     verify_figure("fig1.pdf", "fig1.png", expected_in=(7.16, 2.30), scheme="A", mode="vector", strict_font=True)
     verify_figure("fig2.pdf", "fig2.png", expected_in=(7.16, 3.80), scheme="A", mode="hybrid", strict_font=True)
     verify_figure(None,       "fig3.png", expected_in=(3.48, 2.40), scheme="A", mode="raster")
     ```
   - On Linux hosts without commercial Times New Roman / Arial / Helvetica fonts, pass `strict_font=False` to both `apply_style()` and `verify_figure()` to allow approved portable substitutes (`NimbusRom`, `LiberationSans`, `LinLibertine`).
   - All gates use explicit `raise ValueError(...)` (never `assert`), remaining fully enforced under `python -O`.
5. **Final visual & compile inspection**:
   - Inspect the generated 300 dpi PNG in color and grayscale, and check the compiled 150 dpi manuscript page renders for zero label overlap, zero frame collision, clean discrete-marker separation, and zero LaTeX Undefined/Missing/Overfull hbox (`> 2 pt`) warnings.

## 4. What `verify_figure()` Enforces Automatically

- **Physical & box integrity**: Required `expected_in`, non-empty genuine PNG encoding (`raw_im.format == "PNG"`), zero page rotation, unit `/UserUnit == 1.0`, exact raw `/MediaBox == /CropBox` (including indirect/inherited PDF boxes), and `MediaBox`/`rect` within `1.5 pt` of `expected_in`.
- **Same-backend preview provenance**: Re-renders the exact PDF via `PyMuPDF` or `pdftoppm` and requires bit-exact RGB agreement (`max_diff == 0` by default), rejecting stale previews, swapped palettes, and single-point/single-digit edits without cross-renderer false positives.
- **Typography, embedding & PUA**: Embedded non-Type3 fonts only, zero `DejaVu` fallback, zero Private Use Area (`U+E000..U+F8FF`) glyphs, body vs math font role enforcement under `strict_font=True`, zero clipped text outside `0.25 pt`, and `>= 7.5 pt` floor for regular text while accurately recognizing compound STIX sub/superscripts (`$x_{i+1}$`, `$e^{-x}$`), centered big-operator limits (`$\sum_{i=1}^n$`, `$\prod$`, `$\lim$`), and standard log tick exponents.
- **Mode-specific layer visibility**:
  - `vector`: `0` embedded/inline images + verified visible rendered vector text ink (rejects PDF render mode 3, white-on-white, and occluded text).
  - `hybrid`: `>= 1` geometry image, transform-aware rotated effective DPI `>= 600` (with float tolerance), single-image area `< 92%`, and verified visible ink for **both** vector text and geometry bitmap layers.
  - `raster`: Non-blank foreground (`>= 0.1%`) and non-edge-touching margins (`>= 2 px`).
