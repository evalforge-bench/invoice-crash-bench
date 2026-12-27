"""Generate full-suite Promptfoo YAML test entries from any InvoiceBench ground_truth.jsonl."""

from __future__ import annotations
import argparse
import json
from pathlib import Path

import pymupdf
import yaml


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--suite", required=True)
    parser.add_argument("--out", default="adapters/generated_tests.yaml")
    args = parser.parse_args()

    sdir = Path(args.suite)
    gt = [
        json.loads(line)
        for line in (sdir / "ground_truth.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    tests = []
    for rec in gt:
        doc = pymupdf.open(str(sdir / rec["pdf_file"]))
        txt = "\n".join(p.get_text("text") for p in doc)[:20000]
        doc.close()
        tests.append({
            "description": f"{rec['case_id']} ({rec['category']})",
            "vars": {
                "suite_dir": str(sdir),
                "case_id": rec["case_id"],
                "doc_text": txt,
            },
        })
    Path(args.out).write_text(yaml.safe_dump(tests, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"Generated {len(tests)} Promptfoo test cases -> {args.out}")


if __name__ == "__main__":
    main()
