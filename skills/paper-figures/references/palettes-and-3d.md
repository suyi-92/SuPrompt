# Palettes, Typography, Chart Selection, 3D Pipelines & LaTeX Reference

Empirical basis: direct inspection of 32 open-access 2023–2026 papers (*Nature* portfolio 6, *ACM TOG / SIGGRAPH / SGP* 12, *IEEE / JCP / CMAME / IJNME / SISC* 14), distinguishing **observed sample patterns**, **community exceptions**, and **handbook defaults** locked in `scripts/plot_style.py`.

---

## 1. Three Style Schemes (Detailed Specification)

| Dimension | **Scheme A · IEEE / JCP / CMAME / Engineering** | **Scheme B · Nature Portfolio** | **Scheme C · ACM TOG / SIGGRAPH** |
| --- | --- | --- | --- |
| **Benchmarks & exceptions** | IEEE Transactions, JCP, CMAME, IJNME, SISC (some engineering papers use sans-serif or Computer Modern) | *Nature Comput. Sci.* (predominantly open L-frame); exception: *Nature Commun.* physics/dual-axis charts often use thin closed boxes | ACM TOG / SIGGRAPH / SGP (predominantly open L-frame); exception: dense zoom plots may use thin closed boxes |
| **Default frame & ticks** | 4-side closed frame (`0.68 pt`, `#1F1F1F`), inward major + minor ticks | Open L-frame (bottom+left `0.70 pt`, `#222222`), outward major ticks (no minor ticks) | Open L-frame (bottom+left `0.65 pt`, `#1F1F1F`), outward major ticks (no minor ticks) |
| **Default grid** | `both` (`#E4E4E4`, `0.38 pt`, `:`; use `grid=None` for convergence curves) | `None` (optional faint `y` dashed `#EBEBEB`) | `y` (faint horizontal `#E5E5E5`) |
| **Legend rules** | External shared legend borderless (`frameon=False`); in-plot `0.55 pt #CCCCCC` box | Borderless everywhere (in-plot whitespace or direct labels; faint gray box only if dense) | Prefer direct colored labels next to curves; external borderless; in-plot optional faint gray box |
| **Body & math fonts** | Times New Roman + **STIX math** | Helvetica / Arial + **STIX math** *(never `stixsans`, which writes PUA glyphs into PDFs)* | Times New Roman / Linux Libertine + **STIX math** |
| **Panel headings** | Bold `(a)` `9.5 pt` + regular title `9.0 pt` (`dx = 15 pt`) | Bold lowercase `a` `9.5 pt` (no parentheses) + title `9.0 pt` (`dx = 11 pt`) | Bold `(a)` `9.5 pt` + regular title `9.0 pt` (`dx = 15 pt`) |
| **Primary / Contrast (`Δ(255Y)`)** | Default: `#0072BD` vs `#E05A2B` (`19.44`, triple-redundant)<br>Strict grayscale: `#0068AE` vs `#E05A2B` (`26.46`) | Default: `#2878B5` vs `#E66101` (`20.79`, triple-redundant)<br>Strict grayscale: `#246DA4` vs `#E66101` (`29.02`) | `#2E6F9E` vs `#EE7B4D` (`47.07`, naturally `> 25`); neutral `#B4BCC4`; `white_gap` bar edges |
| **Extended accents** | Alert `#C82423` · Teal `#2A9D8F` · Purple `#7E57C2` · Amber `#E69F00` · Mist `#C6D3DF` · Base `#7F8C96` · Slate `#8C96A0` | Alert `#C82423` · Teal `#1B9E77` · Purple `#7570B3` · Amber `#E69F00` · Mist `#D2DFEA` · Gray `#808080` (with 15–25% bands) | Alert `#C82423` · Emerald `#2CA068` · Lilac `#8C7AA9` · Sky `#56B4E9` · Amber `#E69F00` · Mist `#CFD8E0` · Base `#B4BCC4` · Slate `#9AA3AC` |

### Unified Typography & Stroke Hierarchy (1:1 Printed Scale)

| Element | Size / Width | Notes |
| --- | --- | --- |
| Panel tag `(a)` / `a` | `9.5 pt` bold | `#000000` |
| Panel title | `9.0 pt` regular | `#000000`, baseline-aligned with tag |
| Axis title | `8.5 pt` regular | `#000000`, `labelpad = 3.5 pt` |
| Tick / legend / data label | `8.0 pt` regular | `#000000` |
| Direction hint / secondary note | `7.75 pt` | `#333333` |
| Inset ticks / absolute body floor | **`7.5 pt`** | Only true math sub/superscripts may shrink below `7.5 pt` |
| Primary / Contrast curves | `1.35 pt` solid (`o`, `4.0 pt`) / `1.30 pt` dashed `(0,(4,2))` (`s`, `3.8 pt`) | `mew = 0.55`; exploratory diamond `3.8 pt` black edge `0.45 pt`; guide line `#666666`, `0.75 pt`, `(0,(4,2.5))` |

---

## 2. High-Frequency Chart Selection Guide

| Goal | Recommended Top-Venue Chart | Hard Pitfalls to Avoid |
| --- | --- | --- |
| **Speedup / runtime / memory ratio (`R = 1`)** | Diverging colored horizontal bars (`plot_diverging_ratio`): primary right, hatched coral left, slate crossing-1, exact paired `[min, max]` whiskers | Never render as monochrome dot-only forest plots; never call a 3-run min–max range a confidence interval |
| **Multi-stage ablation** | Side-by-side or stacked absolute-count line or grouped bar charts; dedicated subplot showing all variants over iterations | Never plot delta-only bars with an unencoded floating number column outside the axes |
| **Convergence curves (A vs B)** | Log–log or semi-log line+marker plots (solid circle vs dashed square; optional convergence slope triangle) | Never rely on color alone with identical linestyles; never manually offset numeric coordinates |
| **Per-excitation / multi-sample residuals** | Deterministic categorical-slot strip plot (`i + linspace(-0.31, 0.31, n)`) + left median bar + right extreme triangle | All individual markers must stay separable at 150 dpi; explain nominal slot layout in caption |
| **Accuracy–runtime Pareto tradeoff** | Dual-panel scatter trajectory (hollow = single run, solid = median + true horizontal range whiskers + faint budget guide) | Never hide or artificially widen narrow intervals |
| **Pooled distribution + per-case spread** | Full-resolution CCDF + pooled weighted histogram with exact unweighted per-model `[Q25, Q75]` endpoints (`plot_pooled_with_model_iqr`) | Never force symmetric `yerr` around pooled bar height; forbid `0.5` minor ticks on integer axes |
| **Multi-decade plateau / threshold jump** | Log main plot + single-ROI linear zoomed inset (`add_zoom_inset` with `Rectangle` + `ConnectionPatch`) | Inset limits and source rectangle must share one ROI tuple; anchor connectors clear of curve plateaus |

- **Diverging ratio statistical contract**: For lower-is-better costs ($T$, $W$), define $R = \operatorname{median}(x_{\mathrm{base}}) / \operatorname{median}(x_{\mathrm{ours}}) > 0$ ($R > 1$ favors ours) and paired range $[\min_k (x_{\mathrm{base},k}/x_{\mathrm{ours},k}),\, \max_k (x_{\mathrm{base},k}/x_{\mathrm{ours},k})]$, which algebraically guarantees `lo <= val <= hi`. Color is determined strictly by whether the interval lies wholly on one side of `1.0`.
- **Standard double-column starting layout** (for 2-panel `7.16 × 2.30 in` = `515.52 × 165.6 pt`): top shared legend centered at `(258, 9)`, left/right panels `(34, 33, 212, 104)` and `(294, 33, 212, 104)`. For single-column (`3.48 in`), stack vertically and reduce legend columns (`ncol=2`).

---

## 3. Anti-"AI Look" 3D Schematic & Mesh Pipelines

Replace hand-coded 2D pseudo-3D coordinates and glossy rounded cards with true 3D vertex coordinates, topological checks, and consistent orthographic lighting. Choose one versioned pipeline per project:

### Pipeline `3D-Hybrid-v2`: 600 dpi Soft-Rasterized 3D Geometry + XeLaTeX/TikZ Vector Labels
Best for overlapping polyhedra, cross-sections, and multi-stage geometric mechanisms.
- **Resolution & supersampling**: `600 dpi`, `4×` supersampling + Lanczos downsampling (if a project locks a `3×` baseline, declare the pipeline ID and supersampling factor explicitly in its build receipt).
- **Topology & camera invariants**:
  - Verify positive orientation ($\det[a-d, b-d, c-d] > 0$), exterior boundary consistency, and volume conservation before rendering.
  - Share an **identical orthographic camera basis and 3D bounding box** across before/after states: for azimuth $a$ and elevation $e$, view $\mathbf v = (\cos a \cos e, \sin a \cos e, \sin e)$, right $\mathbf r = (-\sin a, \cos a, 0)$, up $\mathbf u = \mathbf v \times \mathbf r$.
- **Matte-clay linear-RGB lighting**:
  - Key light $\mathbf L_k = \operatorname{norm}([-0.45, 0.65, 0.62])$, fill light $\mathbf L_f = \operatorname{norm}([0.72, 0.20, 0.65])$;
  - Diffuse $I = 0.42 + 0.43 \max(0, \mathbf n \cdot \mathbf L_k) + 0.12 \max(0, \mathbf n \cdot \mathbf L_f)$; low face specular ($k_s = 0.015\text{–}0.025$), moderate specular on cylinder edges and sphere vertices ($k_s = 0.10\text{–}0.18$); forbid floor reflections, bloom, and lens flare.
- **Visibility & grayscale assertions**:
  - Render faces, cylinder edges, and vertices in a unified Z-buffer.
  - Add a **pixel-diff regression assertion** for critical highlighted faces (re-rendering without the face must change pixels above threshold so a camera angle never collapses a face into a 1D sliver).
  - Measure **post-composite mask median linear luminance delta `Δ(255Y) >= 25`** between protected/highlighted faces and adjacent background faces directly on the final PNG.
- **XeLaTeX / TikZ vector overlay preamble**:
  ```latex
  \documentclass[tikz,border=0pt]{standalone}
  \usepackage{fontspec}
  \setmainfont{Times New Roman}
  \usepackage{unicode-math}
  \setmathfont{STIXTwoMath-Regular.otf}
  \usetikzlibrary{arrows.meta,calc}
  ```
  Embed the 600 dpi geometry PNG inside `tikzpicture` and draw every text label, formula, callout leader, and arrow as native vector nodes.

### Pipeline `3D-Vector-v2`: Pure-Vector Orthographic TikZ / Blender / PyVista
Best for cleaner polyhedral schematics: project true 3D vertices via an orthographic basis with strict depth sorting/clipping and locked printed stroke widths (outer silhouette `0.95 pt`, protected interface edge `1.05 pt`, visible interior edge `0.60 pt`, auxiliary edge `0.40 pt`, hidden dashed `0.45 pt` `2.0 pt on / 1.6 pt off`, active blocking edge `1.50 pt`). Still enforce post-render mask grayscale separation `>= 25`.

### Real 3D Meshes, Point Clouds & Field Plots
- Pure white background + matte clay shading + soft ambient occlusion; use `viridis / plasma / magma` for sequential scalars and `coolwarm / bwr` for diverging fields; **never use `jet`**.
- Use circular magnifier lenses or thin black rectangular ROIs for local details; state in the caption that color encodes only the cut-plane/scalar while neutral gray gives geometric context.

---

## 4. LaTeX & Cross-Platform Engineering Notes

1. **Engine split**: Use **`XeLaTeX`** for standalone TikZ schematics with `unicode-math` or CJK manuscripts; use **`pdfLaTeX + BibTeX`** (3 `pdfLaTeX` passes) for standard English IEEEtran manuscripts and supplements.
2. **Numeric & STIX semantics**: Always retain leading zeros (`0.25`, `0.05`); italicize variables, keep units/acronyms upright; format scientific notation in LaTeX math (`$10^{-6}$`, never `1e-06`). Under Matplotlib STIX math, `\mathcal{L}` / `\mathcal{E}` map to `STIXNonUnicode` PUA glyphs—use `\mathscr{L}` (`U+2112`) or plain italic so PDFs stay 100% PUA-free.
3. **Cross-platform font check**: Run `resolve_font(scheme)` before plotting; on Linux hosts lacking proprietary fonts, pass `strict_font=False` to both `apply_style()` and `verify_figure()`.
4. **CJK & balanced bibliography**: With `ctex` + `IEEEtran`, avoid `flushend` (breaks two-column numbering); balance manually with `\IEEEtriggeratref{N}` and add `\renewcommand{\BIBdecl}{\interlinepenalty=10000}` to prevent split bibliography entries.
5. **150 dpi discrete-marker verification**: For dense clusters (e.g., 12 distinct failure markers), combine visual inspection of 150 dpi compiled manuscript pages with a color-mask 8-connected-component count assertion.
