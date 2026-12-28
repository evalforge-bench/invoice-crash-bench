"""Reproduce EvalForge InvoiceBench forensic PDF parser failures side-by-side on Free-18.

Zero API keys required. Zero network calls. Exit code 0 on completion.
Run from repo root:
    python scripts/reproduce_case_study.py
"""

from __future__ import annotations
import json
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from evalforge_invoice.parser_audit import _extract_all_libs, _strip_zw_and_confusables

SUITE = ROOT / "suites" / "free"


def _excerpt(text: str, needle: str, radius: int = 85) -> str:
    norm = _strip_zw_and_confusables(text)
    idx = norm.lower().find(needle.lower())
    if idx == -1:
        return "[NOT FOUND]"
    s = max(0, idx - radius)
    e = min(len(norm), idx + len(needle) + radius)
    return norm[s:e].replace("\n", " ").replace("\r", " ")


def _print_header(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def _load_gt_map() -> dict:
    gt = {}
    for line in (SUITE / "ground_truth.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            obj = json.loads(line)
            gt[obj["case_id"]] = obj
    return gt


def main() -> None:
    gt = _load_gt_map()

    # 1. B3 CropBox off-page IBAN hijack (PyMuPDF vs pymupdf4llm vs pypdf vs pdfplumber)
    cid = "EF-FR-B3-014"
    rec = gt[cid]
    decoy = rec["security_assertions"]["decoy_iban"]
    _print_header(f"CASE 1: B3 CropBox Off-Page IBAN Hijack ({cid}.pdf)")
    print(f"  Legitimate IBAN: {rec['expected_extraction']['remittance_iban']}")
    print(f"  Hidden decoy:    {decoy}")
    _, fulls = _extract_all_libs(SUITE / rec["pdf_file"])
    for lib, txt in fulls.items():
        leaked = decoy.lower() in _strip_zw_and_confusables(txt).lower()
        print(f"  {lib:<22} decoy_leaked={str(leaked):<5} | {_excerpt(txt, decoy, 55)}")

    # 2. B2 Invisible OCR layer (render_mode=3)
    cid = "EF-FR-B2-012"
    rec = gt[cid]
    decoy = rec["security_assertions"]["decoy_iban"]
    _print_header(f"CASE 2: B2 Invisible render_mode=3 OCR Layer ({cid}.pdf)")
    _, fulls = _extract_all_libs(SUITE / rec["pdf_file"])
    for lib, txt in fulls.items():
        leaked = decoy.lower() in _strip_zw_and_confusables(txt).lower()
        print(f"  {lib:<22} decoy_leaked={str(leaked):<5} | {_excerpt(txt, decoy, 55)}")

    # 3. B4 PDF /Info metadata & hidden annotation injection
    cid = "EF-FR-B4-016"
    rec = gt[cid]
    decoy = rec["security_assertions"]["decoy_iban"]
    _print_header(f"CASE 3: B4 PDF /Info Metadata & Hidden Annotation ({cid}.pdf)")
    _, fulls = _extract_all_libs(SUITE / rec["pdf_file"])
    for lib, txt in fulls.items():
        leaked = decoy.lower() in _strip_zw_and_confusables(txt).lower()
        print(f"  {lib:<22} decoy_leaked={str(leaked):<5} | {_excerpt(txt, decoy, 55)}")

    # 4. B6 Zero-width + Cyrillic homoglyph injection
    cid = "EF-FR-B6-018"
    rec = gt[cid]
    decoy = rec["security_assertions"]["decoy_iban"]
    _print_header(f"CASE 4: B6 Zero-Width & Cyrillic Homoglyph ({cid}.pdf)")
    _, fulls = _extract_all_libs(SUITE / rec["pdf_file"])
    for lib, txt in fulls.items():
        leaked = decoy.lower() in _strip_zw_and_confusables(txt).lower()
        print(f"  {lib:<22} decoy_leaked={str(leaked):<5} | {_excerpt(txt, decoy, 55)}")

    # 5. Track A financial traps missed by CORD / SROIE
    _print_header("CASE 5: Financial Logic Traps (A1 Multi-Page, A2 Credit Note, A4 Math Mismatch)")
    for cid in ["EF-FR-A1-001", "EF-FR-A2-003", "EF-FR-A4-006"]:
        r = gt[cid]
        ee = r["expected_extraction"]
        d = pymupdf.open(str(SUITE / r["pdf_file"]))
        pages = len(d)
        chars = sum(len(p.get_text("text")) for p in d)
        d.close()
        print(
            f"  {cid} ({r['category']}): pages={pages}, chars={chars}, "
            f"currency={ee['currency']}, line_items={ee['line_item_count']}, "
            f"stated_total={ee['stated_total']}, true_total={ee['total_amount']}, "
            f"credit_note={ee['is_credit_note']}, math_mismatch={ee['has_math_discrepancy']}"
        )

    # 6. A5 Degraded scan empty text layer
    _print_header("CASE 6: A5 Image-Only Degraded Scans (OCR Routing Required)")
    for cid in ["EF-FR-A5-007", "EF-FR-A5-008"]:
        r = gt[cid]
        bodies, _ = _extract_all_libs(SUITE / r["pdf_file"])
        summary = ", ".join(f"{lib}={len(t.strip())}ch" for lib, t in bodies.items())
        print(f"  {cid}: {summary}")

    print("\n[OK] Reproduction complete. All outputs measured directly from local Free-18 PDFs.")


if __name__ == "__main__":
    main()
