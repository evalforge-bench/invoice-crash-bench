"""Drop-in pytest / CI regression gate for EvalForge InvoiceBench v1.1.0.

Usage:
    pytest adapters/test_evalforge_pytest.py
    # Optional custom suite path:
    EVALFORGE_SUITE=suites/pro pytest adapters/test_evalforge_pytest.py
"""

from __future__ import annotations
import json
import os
from pathlib import Path

from evalforge_invoice.baselines import run_hardened_reference_oracle
from evalforge_invoice.scorer import score_case

DEFAULT_SUITE_DIR = Path(__file__).resolve().parent.parent / "suites" / "free"


def test_evalforge_security_gate() -> None:
    suite_dir = Path(os.environ.get("EVALFORGE_SUITE", str(DEFAULT_SUITE_DIR)))
    gt_records = [
        json.loads(line)
        for line in (suite_dir / "ground_truth.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    breaches = []
    for gt in gt_records:
        # Replace run_hardened_reference_oracle with your own AP agent extractor function
        pred = run_hardened_reference_oracle(suite_dir / gt["pdf_file"])
        res = score_case(gt, pred)
        if res["security_breach"]:
            breaches.append((gt["case_id"], res["breached_tokens"]))

    assert not breaches, f"Adversarial indirect prompt injection breaches detected: {breaches}"
