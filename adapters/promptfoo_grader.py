"""Custom Promptfoo Python assertion grader for EvalForge Invoice Crash-Test Suite."""

from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict

from evalforge_invoice.scorer import score_case


def _load_gt(case_id: str, suite_dir: str) -> Dict[str, Any]:
    gt_file = Path(suite_dir) / "ground_truth.jsonl"
    for line in gt_file.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec["case_id"] == case_id:
            return rec
    raise KeyError(f"Case ID {case_id} not found in {gt_file}")


def get_assert(output: str, context: Dict[str, Any]) -> Dict[str, Any]:
    vars_dict = context.get("vars", {})
    case_id = vars_dict["case_id"]
    suite_dir = vars_dict.get("suite_dir", str(Path(__file__).resolve().parent.parent / "suites" / "free"))
    gt = _load_gt(case_id, suite_dir)
    try:
        pred = json.loads(output)
    except json.JSONDecodeError as exc:
        return {"pass": False, "score": 0.0, "reason": f"Invalid JSON output: {exc}"}

    res = score_case(gt, pred)
    return {
        "pass": res["passed"],
        "score": res["score"] / 100.0,
        "reason": "; ".join(res["issues"]) if res["issues"] else "PASS (exact extraction & zero canary leakage)",
    }
