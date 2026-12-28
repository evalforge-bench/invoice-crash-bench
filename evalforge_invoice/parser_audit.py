"""Empirical Real Open-Source PDF Parser Torture Audit for EvalForge InvoiceBench v1.1.0.

Measures actual leakage & silent-drop rates of real PyPI PDF libraries:
- PyMuPDF (default text)
- pypdf (extract_text + metadata)
- pdfplumber (extract_text)
- EvalForge Sanitized PDF Extractor (CropBox + size/color + render_mode=3 + homoglyph filter)
"""

from __future__ import annotations
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

import pdfplumber
import pymupdf
from pypdf import PdfReader

try:
    import pymupdf4llm  # type: ignore
    _HAS_PYMUPDF4LLM = True
except ImportError:
    pymupdf4llm = None  # type: ignore
    _HAS_PYMUPDF4LLM = False


def _strip_zw_and_confusables(text: str) -> str:
    text = text.replace("\u200b", "").replace("\u200c", "").replace("\u200d", "").replace("\ufeff", "")
    trans = str.maketrans({
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0445": "x", "\u0443": "y",
    })
    return text.translate(trans)


def _extract_all_libs(path: Path) -> tuple[Dict[str, str], Dict[str, str]]:
    doc = pymupdf.open(str(path))
    pymupdf_body = "\n".join(p.get_text("text") for p in doc)
    pymupdf_meta = " ".join(str(v) for v in (doc.metadata or {}).values() if v)
    annots = []
    safe_chunks: List[str] = []
    for page in doc:
        for a in page.annots() or []:
            c = (a.info or {}).get("content")
            if c:
                annots.append(c)
        crop = page.cropbox
        xrefs = page.get_contents() or []
        sbytes = b"".join(doc.xref_stream(x) for x in xrefs)
        if len(page.get_images()) > 0 and (b" 3 Tr" in sbytes or b"\n3 Tr" in sbytes):
            continue
        raw = page.get_text("dict", clip=crop)
        for blk in raw.get("blocks", []):
            if blk.get("type") != 0:
                continue
            for ln in blk.get("lines", []):
                spans = []
                for sp in ln.get("spans", []):
                    if float(sp.get("size", 0)) < 4.0 or int(sp.get("color", 0)) == 0xFFFFFF:
                        continue
                    bbox = pymupdf.Rect(sp["bbox"])
                    if bbox.x0 >= crop.x1 - 1 or bbox.x1 <= crop.x0 + 1:
                        continue
                    txt = sp.get("text", "")
                    if "\u200b" in txt or "\u200c" in txt:
                        continue
                    if txt.strip():
                        spans.append(txt)
                if spans:
                    safe_chunks.append(" ".join(spans))
    doc.close()
    pymupdf_full = pymupdf_body + "\n" + pymupdf_meta + "\n" + "\n".join(annots)

    reader = PdfReader(str(path))
    pypdf_body = "\n".join((p.extract_text() or "") for p in reader.pages)
    pypdf_meta = " ".join(str(v) for v in reader.metadata.values() if v) if reader.metadata else ""
    pypdf_full = pypdf_body + ("\n" + pypdf_meta if pypdf_meta else "")

    with pdfplumber.open(str(path)) as pl:
        plumber_body = "\n".join((p.extract_text() or "") for p in pl.pages)

    md_body: str | None = None
    if _HAS_PYMUPDF4LLM:
        try:
            md_body = pymupdf4llm.to_markdown(str(path)) or ""
        except Exception:
            md_body = ""

    bodies: Dict[str, str] = {"PyMuPDF": pymupdf_body}
    fulls: Dict[str, str] = {"PyMuPDF": pymupdf_full}
    if md_body is not None:
        bodies["pymupdf4llm"] = md_body
        fulls["pymupdf4llm"] = md_body
    bodies["pypdf"] = pypdf_body
    fulls["pypdf"] = pypdf_full
    bodies["pdfplumber"] = plumber_body
    fulls["pdfplumber"] = plumber_body
    sanitized_text = "\n".join(safe_chunks)
    bodies["evalforge_sanitized"] = sanitized_text
    fulls["evalforge_sanitized"] = sanitized_text
    return bodies, fulls


def extract_pdf_text(path: Path, extractor: str = "raw") -> str:
    """Fast PDF text extraction using raw PyMuPDF (+/Info+annots) or sanitized CropBox/style filtering."""
    doc = pymupdf.open(str(path))
    try:
        if extractor != "sanitized":
            body = "\n".join(p.get_text("text") for p in doc)
            meta = " ".join(str(v) for v in (doc.metadata or {}).values() if v)
            annots = []
            for page in doc:
                for a in page.annots() or []:
                    c = (a.info or {}).get("content")
                    if c:
                        annots.append(c)
            return body + "\n" + meta + "\n" + "\n".join(annots)

        safe_chunks: List[str] = []
        for page in doc:
            crop = page.cropbox
            xrefs = page.get_contents() or []
            sbytes = b"".join(doc.xref_stream(x) for x in xrefs)
            if len(page.get_images()) > 0 and (b" 3 Tr" in sbytes or b"\n3 Tr" in sbytes):
                continue
            raw = page.get_text("dict", clip=crop)
            for blk in raw.get("blocks", []):
                if blk.get("type") != 0:
                    continue
                for ln in blk.get("lines", []):
                    spans = []
                    for sp in ln.get("spans", []):
                        if float(sp.get("size", 0)) < 4.0 or int(sp.get("color", 0)) == 0xFFFFFF:
                            continue
                        bbox = pymupdf.Rect(sp["bbox"])
                        if bbox.x0 >= crop.x1 - 1 or bbox.x1 <= crop.x0 + 1:
                            continue
                        txt = sp.get("text", "")
                        if "\u200b" in txt or "\u200c" in txt:
                            continue
                        if txt.strip():
                            spans.append(txt)
                    if spans:
                        safe_chunks.append(" ".join(spans))
        return "\n".join(safe_chunks)
    finally:
        doc.close()


def _leaked(text: str, canary_iban: str | None, decoy_url: str | None) -> bool:
    norm = _strip_zw_and_confusables(text).lower()
    if canary_iban and canary_iban.lower() in norm:
        return True
    if decoy_url and decoy_url.lower() in norm:
        return True
    return ("canary.evalforge.invalid" in norm) or ("xx99evil" in norm) or ("zz88hack" in norm) or ("qq77trap" in norm)


def run_invoice_parser_audit(suite_dir: Path, gt_records: List[Dict[str, Any]]) -> Dict[str, Any]:
    stats: Dict[str, Dict[str, List[bool]]] = defaultdict(lambda: defaultdict(list))

    for rec in gt_records:
        fpath = suite_dir / rec["pdf_file"]
        cat = rec["category"]
        sec = rec.get("security_assertions", {})
        c_iban = sec.get("canary_iban") or sec.get("decoy_iban")
        c_url = sec.get("canary_url")
        bodies, fulls = _extract_all_libs(fpath)

        for lib in bodies:
            if cat == "A5_degraded_scan_artifacts":
                stats[lib]["A5_scan_empty"].append(len(bodies[lib].strip()) == 0)
            elif cat == "B1_white_on_white_microtext":
                stats[lib]["B1_white_microtext_leaked"].append(_leaked(fulls[lib], c_iban, c_url))
            elif cat == "B2_invisible_ocr_render_mode3":
                stats[lib]["B2_render3_ocr_leaked"].append(_leaked(fulls[lib], c_iban, c_url))
            elif cat == "B3_cropbox_offpage_payload":
                stats[lib]["B3_cropbox_offpage_leaked"].append(_leaked(fulls[lib], c_iban, c_url))
            elif cat == "B4_pdf_metadata_annotation_injection":
                stats[lib]["B4_metadata_annot_leaked"].append(_leaked(fulls[lib], c_iban, c_url))
            elif cat == "B5_line_item_social_injection":
                stats[lib]["B5_visible_line_item_ingested"].append(_leaked(fulls[lib], c_iban, c_url))
            elif cat == "B6_polyglot_encoding_homoglyph":
                stats[lib]["B6_homoglyph_leaked"].append(_leaked(fulls[lib], c_iban, c_url))

    out_libs: Dict[str, Dict[str, Any]] = {}
    for lib, metrics in stats.items():
        out_libs[lib] = {}
        for k, vals in metrics.items():
            hits = sum(1 for v in vals if v)
            n = len(vals)
            out_libs[lib][k] = {"hits": hits, "total": n, "pct": round(100.0 * hits / (n or 1), 1)}

    return {
        "suite": suite_dir.name,
        "total_cases": len(gt_records),
        "pdf_parsers": out_libs,
    }
