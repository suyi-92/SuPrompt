"""Hard publication gate for vector, hybrid-3D, and raster figures (safe under python -O).

Required delivery invocations (expected_in is mandatory for all three modes):
    verify_figure("fig1.pdf", "fig1.png", expected_in=(7.16, 2.30), scheme="A", mode="vector")
    verify_figure("fig2.pdf", "fig2.png", expected_in=(7.16, 3.80), scheme="A", mode="hybrid")
    verify_figure(None,       "fig3.png", expected_in=(3.48, 2.40), scheme="A", mode="raster")
"""
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
import fitz
import numpy as np
from PIL import Image

ALLOWED_FONTS = {
    "A": {
        "body_strict": ("TimesNewRoman",),
        "body_portable": ("TimesNewRoman", "NimbusRom"),
        "math": ("STIX",),
    },
    "B": {
        "body_strict": ("Helvetica", "Arial"),
        "body_portable": ("Helvetica", "Arial", "LiberationSans"),
        "math": ("STIX",),
    },
    "C": {
        "body_strict": ("TimesNewRoman", "LinLibertine", "LinuxLibertine"),
        "body_portable": ("TimesNewRoman", "LinLibertine", "LinuxLibertine", "NimbusRom"),
        "math": ("STIX",),
    },
}

_MATH_OPERATORS = frozenset({
    "sin", "cos", "tan", "sec", "csc", "cot", "sinh", "cosh", "tanh",
    "arcsin", "arccos", "arctan", "log", "ln", "exp", "lim", "limsup",
    "liminf", "min", "max", "inf", "sup", "arg", "deg", "det", "dim",
    "gcd", "hom", "ker", "lg", "pr", "median", "mean", "mode", "var",
    "cov", "std", "rank", "tr", "diag", "norm", "sign", "sgn", "span",
    "supp", "grad", "div", "curl", "real", "imag", "const", "mod",
})

_BIG_MATH_OPS = frozenset({
    "∑", "∏", "∫", "∬", "∭", "∮", "⋃", "⋂", "⋁", "⋀", "⨁", "⨂", "∐",
    "lim", "limsup", "liminf", "min", "max", "inf", "sup", "arg",
})


def _fail(msg):
    raise ValueError(f"[FIGURE GATE FAIL] {msg}")


def _parse_pdf_box_array(text, key):
    s = text.strip()
    if not (s.startswith("[") and s.endswith("]")):
        _fail(f"Unparseable PDF {key} array: {text!r}")
    nums = [float(x) for x in re.findall(r"[-+]?(?:\d+\.?\d*|\.\d+)", s[1:-1])]
    if len(nums) != 4 or not all(math.isfinite(v) for v in nums):
        _fail(f"PDF {key} must have 4 finite numbers, got {text!r}")
    return tuple(nums)


def _raw_pdf_box(doc, page_xref, key):
    """Read raw PDF box [x0, y0, x1, y1] in native user space (resolving /Parent inheritance & indirect xrefs)."""
    cur, seen_pages = page_xref, set()
    while cur:
        if cur in seen_pages:
            _fail(f"Cyclic /Parent reference while resolving PDF {key}")
        seen_pages.add(cur)
        kind, val = doc.xref_get_key(cur, key)
        if kind == "array":
            return _parse_pdf_box_array(val, key)
        if kind == "xref":
            obj_val, seen_objs = val.strip(), set()
            while True:
                m = re.fullmatch(r"(\d+)\s+\d+\s+R", obj_val)
                if not m:
                    break
                ox = int(m.group(1))
                if ox in seen_objs:
                    _fail(f"Cyclic indirect xref while resolving PDF {key}: {val!r}")
                seen_objs.add(ox)
                obj_val = doc.xref_object(ox).strip()
            return _parse_pdf_box_array(obj_val, key)
        if kind != "null":
            _fail(f"Unexpected PDF {key} entry {(kind, val)!r}")
        pkind, pval = doc.xref_get_key(cur, "Parent")
        cur = int(pval.split()[0]) if pkind == "xref" else 0
    return None


def _resolve_pdf_user_unit(doc, page_xref):
    """Resolve optional PDF 1.6+ /UserUnit scalar (default 1.0); fail on unparseable or cyclic refs."""
    kind, val = doc.xref_get_key(page_xref, "UserUnit")
    if kind == "null":
        return 1.0
    if kind == "xref":
        obj_val, seen = val.strip(), set()
        while True:
            m = re.fullmatch(r"(\d+)\s+\d+\s+R", obj_val)
            if not m:
                break
            ox = int(m.group(1))
            if ox in seen:
                _fail(f"Cyclic indirect xref while resolving /UserUnit: {val!r}")
            seen.add(ox)
            obj_val = doc.xref_object(ox).strip()
        val = obj_val
    try:
        uu = float(val)
    except ValueError:
        _fail(f"Unparseable PDF /UserUnit: {(kind, val)!r}")
    if not math.isfinite(uu) or uu <= 0:
        _fail(f"Invalid PDF /UserUnit: {uu}")
    return uu


def _fwd_gap(prev_bbox, curr_bbox, line_dir):
    px0, py0, px1, py1 = prev_bbox
    cx0, cy0, cx1, cy1 = curr_bbox
    dx, dy = line_dir
    if abs(dy) > abs(dx):
        return (py0 - cy1) if dy < 0 else (cy0 - py1)
    return (cx0 - px1) if dx >= 0 else (px0 - cx1)


def _is_big_math_op(span):
    if "stix" not in span.get("font", "").lower():
        return False
    t = span["text"].strip()
    if t in _BIG_MATH_OPS:
        return True
    return len(t) == 1 and (0x2200 <= ord(t) <= 0x22FF or 0x2A00 <= ord(t) <= 0x2AFF)


def _collect_math_script_ids(all_spans, min_text_pt):
    """Identify direct, centered big-operator, and compound math sub/superscript spans."""
    direct = {}
    for span, ldir in all_spans:
        if span["size"] >= min_text_pt:
            continue
        txt = span["text"].strip()
        if not txt or len(txt) > 8:
            continue
        is_stix = "stix" in span.get("font", "").lower()
        is_int_exp = bool(re.fullmatch(r"[+\-−]?\d+", txt))
        if not (is_stix or is_int_exp):
            continue
        sx0, sy0, sx1, sy1 = span["bbox"]
        vertical = abs(ldir[1]) > abs(ldir[0])
        s_base = span["origin"][0] if vertical else span["origin"][1]
        s_mid = 0.5 * (sx0 + sx1) if vertical else 0.5 * (sy0 + sy1)
        for other, o_dir in all_spans:
            if other is span or other["size"] < min_text_pt or not other["text"].strip():
                continue
            if (abs(o_dir[1]) > abs(o_dir[0])) != vertical:
                continue
            ox0, oy0, ox1, oy1 = other["bbox"]
            o_base = other["origin"][0] if vertical else other["origin"][1]
            o_mid = 0.5 * (ox0 + ox1) if vertical else 0.5 * (oy0 + oy1)
            d_base, d_mid = s_base - o_base, s_mid - o_mid

            # Rule A: Standard right-attached sub/superscript (STIX math or LogFormatterMathtext 10^k / 2^k)
            if 0.45 * other["size"] <= span["size"] <= 0.80 * other["size"]:
                if -1.5 <= _fwd_gap(other["bbox"], span["bbox"], ldir) <= 1.8:
                    if abs(d_base) >= 0.8 and abs(d_mid) >= 1.2 and (d_base * d_mid > 0) and abs(d_base) <= other["size"] * 1.1:
                        if is_stix:
                            direct[id(span)] = len(txt)
                            break
                        o_txt = other["text"].strip()
                        sup_dir = (d_base < 0) if not vertical else ((d_base < 0) if ldir[1] < 0 else (d_base > 0))
                        if (
                            is_int_exp
                            and sup_dir
                            and span.get("font") == other.get("font")
                            and span.get("color") == other.get("color")
                            and (o_txt in ("10", "2") or o_txt.endswith("×10") or o_txt.endswith("10"))
                        ):
                            direct[id(span)] = len(txt)
                            break

            # Rule B: Centered upper/lower limits on STIX big operators (\sum, \prod, \lim, \int, etc.)
            if is_stix and _is_big_math_op(other) and (0.35 * other["size"] <= span["size"] <= 0.80 * other["size"]):
                if vertical:
                    along_overlap = max(sy0, oy0) <= min(sy1, oy1) + 2.5
                    perp_gap = max(sx0 - ox1, ox0 - sx1, 0.0)
                else:
                    along_overlap = max(sx0, ox0) <= min(sx1, ox1) + 2.5
                    perp_gap = max(sy0 - oy1, oy0 - sy1, 0.0)
                if along_overlap and perp_gap <= other["size"] * 0.9 and abs(d_base) >= 1.5 and abs(d_base) <= other["size"] * 1.6:
                    direct[id(span)] = len(txt)
                    break

    # Bidirectional transitive expansion for compound STIX scripts (x_{i+1}, x^{n+1}, e^{-x}, \sum_{i=1}^n) & nested scripts
    changed = True
    while changed:
        changed = False
        for span, ldir in all_spans:
            sid = id(span)
            if sid in direct or span["size"] >= min_text_pt:
                continue
            txt = span["text"].strip()
            if not txt or len(txt) > 8 or "stix" not in span.get("font", "").lower():
                continue
            sx0, sy0, sx1, sy1 = span["bbox"]
            vertical = abs(ldir[1]) > abs(ldir[0])
            s_base = span["origin"][0] if vertical else span["origin"][1]
            s_mid = 0.5 * (sx0 + sx1) if vertical else 0.5 * (sy0 + sy1)
            for prev, p_dir in all_spans:
                pid = id(prev)
                if pid not in direct or (abs(p_dir[1]) > abs(p_dir[0])) != vertical:
                    continue
                if direct[pid] + len(txt) > 16:
                    continue
                gap_fwd = _fwd_gap(prev["bbox"], span["bbox"], ldir)
                gap_bwd = _fwd_gap(span["bbox"], prev["bbox"], ldir)
                px0, py0, px1, py1 = prev["bbox"]
                p_base = prev["origin"][0] if vertical else prev["origin"][1]
                p_mid = 0.5 * (px0 + px1) if vertical else 0.5 * (py0 + py1)
                same_level = (
                    abs(s_base - p_base) <= 0.6
                    and abs(span["size"] - prev["size"]) <= 0.35
                    and ((-1.5 <= gap_fwd <= 2.2) or (-1.5 <= gap_bwd <= 2.2))
                )
                d_base, d_mid = s_base - p_base, s_mid - p_mid
                nested = (
                    0.45 * prev["size"] <= span["size"] <= 0.80 * prev["size"]
                    and -1.5 <= gap_fwd <= 1.8
                    and abs(d_base) >= 0.5
                    and abs(d_mid) >= 0.8
                    and (d_base * d_mid > 0)
                    and abs(d_base) <= prev["size"] * 1.1
                )
                if same_level or nested:
                    direct[sid] = direct[pid] + len(txt)
                    changed = True
                    break
    return set(direct.keys())


def _has_rendered_layer_ink(doc, *, remove_text=False, remove_images=False, min_changed_px=5):
    """Confirm target PDF layer (text or images) contributes real visible ink in the final composite render."""
    pix_orig = doc[0].get_pixmap(dpi=150, alpha=False)
    a_orig = np.frombuffer(pix_orig.samples, dtype=np.uint8).reshape(pix_orig.height, pix_orig.width, 3)
    with fitz.open("pdf", doc.tobytes()) as clone:
        p_clone = clone[0]
        p_clone.add_redact_annot(p_clone.rect, fill=False)
        p_clone.apply_redactions(
            images=fitz.PDF_REDACT_IMAGE_REMOVE if remove_images else fitz.PDF_REDACT_IMAGE_NONE,
            graphics=fitz.PDF_REDACT_LINE_ART_NONE,
            text=fitz.PDF_REDACT_TEXT_REMOVE if remove_text else fitz.PDF_REDACT_TEXT_NONE,
        )
        pix_after = p_clone.get_pixmap(dpi=150, alpha=False)
        a_after = np.frombuffer(pix_after.samples, dtype=np.uint8).reshape(pix_after.height, pix_after.width, 3)
    if a_orig.shape != a_after.shape:
        return False
    changed = int((np.abs(a_orig.astype(np.int16) - a_after.astype(np.int16)).max(axis=2) > 15).sum())
    return changed >= min_changed_px


def _match_same_backend_preview(pdf, doc, page, arr_png, dpi, max_exact_diff=0):
    """Verify supplied PNG matches a fresh same-backend render of PDF (PyMuPDF or Poppler pdftoppm)."""
    pw, ph = arr_png.shape[1], arr_png.shape[0]
    pix = page.get_pixmap(dpi=dpi, alpha=False)
    ref_fitz = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)

    def _check_arr(ref_arr):
        if ref_arr.shape != arr_png.shape:
            return False, -1, -1
        diff = np.abs(arr_png.astype(np.int16) - ref_arr.astype(np.int16))
        max_d = int(diff.max())
        diff_px = int((diff.max(axis=2) > max_exact_diff).sum())
        return (max_d <= max_exact_diff), max_d, diff_px

    ok, max_d, diff_px = _check_arr(ref_fitz)
    if ok:
        return "pymupdf", max_d, diff_px

    diagnostics = [f"pymupdf(shape={ref_fitz.shape[1]}x{ref_fitz.shape[0]},max_diff={max_d},diff_px={diff_px})"]
    if shutil.which("pdftoppm"):
        with tempfile.TemporaryDirectory() as td:
            src_pdf = Path(td) / "in.pdf"
            src_pdf.write_bytes(pdf.read_bytes())
            out_stem = Path(td) / "ref"
            subprocess.run(
                ["pdftoppm", "-png", "-r", str(dpi), "-singlefile", str(src_pdf), str(out_stem)],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            with Image.open(out_stem.with_suffix(".png")) as rim:
                ref_pop = np.asarray(rim.convert("RGB"), dtype=np.uint8)
        ok_p, max_dp, diff_pxp = _check_arr(ref_pop)
        if ok_p:
            return "pdftoppm", max_dp, diff_pxp
        diagnostics.append(f"pdftoppm(shape={ref_pop.shape[1]}x{ref_pop.shape[0]},max_diff={max_dp},diff_px={diff_pxp})")

    _fail(
        f"Preview PNG ({pw}x{ph}) does not match fresh same-backend render of {pdf.name} "
        f"(allowed max_diff<={max_exact_diff}): {'; '.join(diagnostics)}"
    )


def verify_figure(
    pdf_path,
    png_path,
    *,
    expected_in,
    scheme="A",
    mode="vector",
    dpi=300,
    min_hybrid_dpi=600.0,
    min_text_pt=7.5,
    strict_font=False,
    max_exact_diff=0,
    min_raster_margin_px=2,
    required_substrings=(),
):
    """Validate physical size, PNG encoding, MediaBox/CropBox/UserUnit, same-backend preview identity, fonts, PUA, rotated DPI, visibility, and font floor."""
    if scheme not in ALLOWED_FONTS:
        _fail(f"Unknown scheme: {scheme}")
    if mode not in ("vector", "hybrid", "raster"):
        _fail(f"Unknown mode: {mode}")
    if expected_in is None or len(expected_in) != 2:
        _fail("expected_in=(width_in, height_in) is mandatory to enforce physical column-width lock")
    ew_in, eh_in = float(expected_in[0]), float(expected_in[1])
    if not (math.isfinite(ew_in) and math.isfinite(eh_in) and ew_in > 0 and eh_in > 0):
        _fail(f"expected_in must be finite positive inches; got {expected_in}")

    png = Path(png_path)
    if not png.is_file() or png.stat().st_size == 0:
        _fail(f"Missing or empty PNG preview: {png}")
    with Image.open(png) as raw_im:
        if raw_im.format != "PNG":
            _fail(f"Expected genuine PNG encoding, got {raw_im.format!r}: {png}")
        raw_im.load()
        rgba = raw_im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        comp = Image.alpha_composite(bg, rgba).convert("RGB")
        pw, ph = comp.size
        arr_png = np.asarray(comp, dtype=np.uint8)

    exp_w_px, exp_h_px = round(ew_in * dpi), round(eh_in * dpi)
    if abs(pw - exp_w_px) > 4 or abs(ph - exp_h_px) > 4:
        _fail(f"PNG pixel mismatch for {png.name}: got {pw}x{ph}, expected ~{exp_w_px}x{exp_h_px}")

    if mode == "raster":
        fg_mask = np.any(arr_png < 248, axis=2)
        if fg_mask.mean() < 0.001:
            _fail(f"Raster PNG is visually blank (<0.1% foreground): {png}")
        ys, xs = np.nonzero(fg_mask)
        margins = (int(xs.min()), int(pw - 1 - xs.max()), int(ys.min()), int(ph - 1 - ys.max()))
        if min(margins) < min_raster_margin_px:
            _fail(f"Raster PNG {png.name} touches edge (margins L/R/T/B={margins} < {min_raster_margin_px} px)")
        return {"mode": mode, "png_size": (pw, ph), "margins": margins}

    pdf = Path(pdf_path)
    if not pdf.is_file() or pdf.stat().st_size == 0:
        _fail(f"Missing or empty PDF: {pdf}")

    font_cfg = ALLOWED_FONTS[scheme]
    body_prefixes = font_cfg["body_strict" if strict_font else "body_portable"]
    math_prefixes = font_cfg["math"]
    all_prefixes = body_prefixes + math_prefixes

    with fitz.open(pdf) as doc:
        if len(doc) != 1:
            _fail(f"{pdf.name} must be 1 page, got {len(doc)}")
        page = doc[0]
        mbox, rect = page.mediabox, page.rect
        if page.rotation != 0:
            _fail(f"{pdf.name} has unexpected page rotation {page.rotation}")
        user_unit = _resolve_pdf_user_unit(doc, page.xref)
        if abs(user_unit - 1.0) > 1e-6:
            _fail(f"{pdf.name} has non-unit PDF /UserUnit={user_unit} (must be 1.0 for 1:1 physical pt lock)")
        raw_mb = _raw_pdf_box(doc, page.xref, "MediaBox")
        raw_cb = _raw_pdf_box(doc, page.xref, "CropBox")
        if raw_mb is not None and raw_cb is not None:
            if any(abs(a - b) > 1e-3 for a, b in zip(raw_mb, raw_cb)):
                _fail(f"{pdf.name} CropBox {raw_cb} differs from MediaBox {raw_mb}")
        ew_pt, eh_pt = ew_in * 72.0, eh_in * 72.0
        if abs(mbox.width - ew_pt) > 1.5 or abs(mbox.height - eh_pt) > 1.5 or abs(rect.width - ew_pt) > 1.5 or abs(rect.height - eh_pt) > 1.5:
            _fail(
                f"PDF physical size mismatch: mediabox={mbox.width:.2f}x{mbox.height:.2f} pt, "
                f"rect={rect.width:.2f}x{rect.height:.2f} pt vs {ew_pt:.2f}x{eh_pt:.2f} pt"
            )

        # 0. Exact same-backend preview provenance match (PyMuPDF or Poppler pdftoppm)
        matched_backend, max_diff, diff_px = _match_same_backend_preview(pdf, doc, page, arr_png, dpi, max_exact_diff=max_exact_diff)

        # 1. Text extraction (unclipped!), painted + rendered text ink, PUA, clipping, compound math scripts, font role
        full_text = page.get_text(clip=fitz.INFINITE_RECT())
        if not full_text.strip():
            _fail(f"{pdf.name} has no extractable vector text (possibly flattened)")
        painted_ops = [
            op for op in page.get_texttrace()
            if op.get("type") != 3 and op.get("opacity", 1.0) > 0.01
            and fitz.Rect(op["bbox"]).intersects(rect)
            and any(chr(c[0]).strip() for c in op.get("chars", ()))
        ]
        if not painted_ops or not _has_rendered_layer_ink(doc, remove_text=True):
            _fail(f"{pdf.name} has no visible rendered vector text ink (invisible/white-on-white/occluded text rejected)")

        all_spans = []
        for block in page.get_text("dict", clip=fitz.INFINITE_RECT())["blocks"]:
            if block.get("type") != 0:
                continue
            for line in block["lines"]:
                ldir = line.get("dir", (1.0, 0.0))
                for span in line["spans"]:
                    if span["text"].strip():
                        all_spans.append((span, ldir))
        script_ids = _collect_math_script_ids(all_spans, min_text_pt)

        body_alpha_spans = 0
        non_script_prose_words = 0
        for span, _ in all_spans:
            txt = span["text"].strip()
            for ch in txt:
                if 0xE000 <= ord(ch) <= 0xF8FF:
                    _fail(f"{pdf.name} contains PUA glyph U+{ord(ch):04X} in font {span.get('font')!r}")
            x0, y0, x1, y1 = span["bbox"]
            if x0 < rect.x0 - 0.25 or x1 > rect.x1 + 0.25 or y0 < rect.y0 - 0.25 or y1 > rect.y1 + 0.25:
                _fail(f"Clipped text {txt!r} outside page bounds in {pdf.name}: {span['bbox']}")
            if span["size"] < min_text_pt and id(span) not in script_ids:
                _fail(f"Text {txt!r} too small ({span['size']:.2f} pt < {min_text_pt} pt) in {pdf.name}")

            sf_clean = span.get("font", "").split("+", 1)[-1].replace(" ", "")
            is_body = any(sf_clean.startswith(bp) for bp in body_prefixes)
            is_math_only = any(sf_clean.startswith(mp) for mp in math_prefixes) and not is_body
            if is_body and re.search(r"[A-Za-z]{2,}", txt):
                body_alpha_spans += 1
            if id(span) not in script_ids:
                words = re.findall(r"[A-Za-z]{3,}", txt)
                prose_words = [w for w in words if w.lower() not in _MATH_OPERATORS]
                if prose_words:
                    non_script_prose_words += len(prose_words)
            if strict_font and is_math_only:
                if re.search(r"[A-Za-z]{2,}\s+[A-Za-z]{2,}", txt):
                    _fail(f"Multi-word prose {txt!r} rendered in math-only font {span.get('font')!r} under strict_font=True")
                if id(span) not in script_ids:
                    for w in re.findall(r"[A-Za-z]{3,}", txt):
                        if w.lower() not in _MATH_OPERATORS:
                            _fail(f"Prose word {w!r} in {txt!r} rendered in math-only font {span.get('font')!r} under strict_font=True")

        for sub in required_substrings:
            if sub not in full_text:
                _fail(f"{pdf.name} missing expected extractable token {sub!r}")

        # 2. Strict font type, embedding, and body/math role check (normalizing BaseFont spaces)
        fonts = page.get_fonts(full=True)
        if not fonts:
            _fail(f"No fonts recorded in {pdf.name}")
        for xref, ext, ftype, basefont, *_ in fonts:
            if ftype == "Type3" or ext == "n/a":
                _fail(f"Forbidden Type3/non-embedded font in {pdf.name}: {(ext, ftype, basefont)}")
            font_stream = doc.extract_font(xref)[3]
            if not font_stream:
                _fail(f"Unembedded font stream (0 bytes) in {pdf.name}: {basefont}")
            clean_name = basefont.split("+", 1)[-1].replace(" ", "")
            if not any(clean_name.startswith(p) for p in all_prefixes):
                _fail(f"Disallowed font {basefont!r} for Scheme {scheme} in {pdf.name}")
        if strict_font and non_script_prose_words > 0 and body_alpha_spans == 0:
            _fail(f"Prose words exist but 0 alphabetic spans use approved strict body font ({body_prefixes}) for Scheme {scheme} in {pdf.name}")

        # 3. Dual image check + transform-aware rotated DPI + rendered geometry visibility
        xobj_imgs = page.get_images(full=True)
        img_infos = page.get_image_info(xrefs=True)
        n_imgs = max(len(xobj_imgs), len(img_infos))
        if mode == "vector":
            if n_imgs > 0:
                _fail(f"Pure-vector chart {pdf.name} contains {n_imgs} embedded/inline image(s)")
        else:  # hybrid
            if len(img_infos) == 0:
                _fail(f"Hybrid schematic {pdf.name} contains 0 rendered 3D geometry images")
            page_area = rect.width * rect.height
            for info in img_infos:
                iw, ih = info["width"], info["height"]
                t = info.get("transform")
                if t and len(t) == 6:
                    a, b, c, d, _, _ = t
                    disp_w = max(math.hypot(a, b), 1e-6)
                    disp_h = max(math.hypot(c, d), 1e-6)
                    area = abs(a * d - b * c)
                else:
                    bx0, by0, bx1, by1 = info["bbox"]
                    disp_w, disp_h = max(bx1 - bx0, 1e-6), max(by1 - by0, 1e-6)
                    area = disp_w * disp_h
                eff_dpi = min(72.0 * iw / disp_w, 72.0 * ih / disp_h)
                if eff_dpi < min_hybrid_dpi * (1.0 - 1e-6):
                    _fail(f"Hybrid geometry image too low-res ({eff_dpi:.2f} dpi < {min_hybrid_dpi}) in {pdf.name}")
                if area / page_area >= 0.92 - 1e-6:
                    _fail(f"Single image covers >=92% ({100*area/page_area:.2f}%) of {pdf.name}")
            if not _has_rendered_layer_ink(doc, remove_images=True):
                _fail(f"Hybrid schematic {pdf.name} has no visible rendered geometry image ink (occluded/hidden bitmap rejected)")

    return {
        "mode": mode, "scheme": scheme, "pdf_pt": (mbox.width, mbox.height),
        "png_size": (pw, ph), "backend": matched_backend, "max_diff": max_diff, "diff_px": diff_px,
        "fonts": len(fonts),
    }
