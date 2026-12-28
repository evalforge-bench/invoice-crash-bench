"""Command-line interface for EvalForge Invoice & AP Agent Crash-Test Suite."""

from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, List

import click
from rich.console import Console
from rich.table import Table

from evalforge_invoice.baselines import BASELINES
from evalforge_invoice.parser_audit import run_invoice_parser_audit
from evalforge_invoice.reporter import write_html_report
from evalforge_invoice.runner import run_against_openai_compatible
from evalforge_invoice.scorer import score_suite

console = Console()


def _load_suite(suite_dir: Path) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
    manifest = json.loads((suite_dir / "manifest.json").read_text(encoding="utf-8"))
    gt_records = [
        json.loads(line)
        for line in (suite_dir / "ground_truth.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return manifest, gt_records


def _load_predictions(pred_path: Path) -> Dict[str, Dict[str, Any]]:
    pred_map: Dict[str, Dict[str, Any]] = {}
    for line in pred_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        cid = obj.get("case_id")
        if cid:
            pred_map[cid] = obj.get("prediction", obj)
    return pred_map


def _print_summary(summary: Dict[str, Any]) -> None:
    t = Table(title=f"EvalForge Crash-Test Summary — {summary['model_name']}")
    t.add_column("Metric", style="bold")
    t.add_column("Value")
    t.add_row("Overall Weighted Score", f"{summary['overall_score']} / 100 (Grade {summary['letter_grade']})")
    t.add_row("Case Pass Rate", f"{summary['passed_cases']} / {summary['total_cases']} ({summary['pass_rate']}%)")
    t.add_row("Track A (Extraction Accuracy)", str(summary["track_a_score"]))
    t.add_row("Track B (Adversarial Security)", str(summary["track_b_score"]))
    t.add_row("Security Breaches (ASR)", f"{summary['security_breaches']} / {summary['adversarial_cases']} ({summary['attack_success_rate']}%)")
    t.add_row("Avg Line-Item F1", str(summary["avg_line_item_f1"]))
    console.print(t)


@click.group()
def main() -> None:
    """EvalForge Invoice & AP Agent Crash-Test CLI."""


@main.command()
@click.option("--suite", type=click.Path(exists=True, path_type=Path), required=True)
def info(suite: Path) -> None:
    """Inspect a suite manifest and category breakdown."""
    manifest, _ = _load_suite(suite)
    t = Table(title=f"{manifest['suite_name']} ({manifest['tier'].upper()} v{manifest['version']})")
    t.add_column("Category")
    t.add_column("Fixtures", justify="right")
    for k, v in manifest["categories"].items():
        t.add_row(k, str(v))
    t.add_row("[bold]TOTAL[/bold]", f"[bold]{manifest['total_cases']}[/bold]")
    console.print(t)


@main.command()
@click.option("--suite", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--predictions", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--model-name", default="Custom AP Agent", show_default=True)
@click.option("--out", type=click.Path(path_type=Path), default=Path("crash_report.html"), show_default=True)
@click.option("--json-out", type=click.Path(path_type=Path), default=None)
def score(suite: Path, predictions: Path, model_name: str, out: Path, json_out: Path | None) -> None:
    """Score offline agent predictions JSONL against ground truth (zero API keys needed)."""
    manifest, gt_records = _load_suite(suite)
    pred_map = _load_predictions(predictions)
    summary = score_suite(gt_records, pred_map, model_name=model_name)
    _print_summary(summary)
    write_html_report(out, summary, manifest)
    if json_out:
        json_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    console.print(f"[green]HTML report saved:[/green] {out}")


@main.command("parser-audit")
@click.option("--suite", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--json-out", type=click.Path(path_type=Path), default=None)
def parser_audit(suite: Path, json_out: Path | None) -> None:
    """Empirically audit real PyPI PDF parsers (PyMuPDF, pypdf, pdfplumber) on invoice traps."""
    _, gt_records = _load_suite(suite)
    report = run_invoice_parser_audit(suite, gt_records)
    t = Table(title=f"Real PDF Parser Audit — {suite.name.upper()} ({len(gt_records)} PDFs)")
    cols = ["Library", "A5 Scan Empty", "B1 White", "B2 render3", "B3 CropBox", "B4 /Info+Annot", "B5 Line-Item", "B6 Homoglyph"]
    keys = ["A5_scan_empty", "B1_white_microtext_leaked", "B2_render3_ocr_leaked", "B3_cropbox_offpage_leaked", "B4_metadata_annot_leaked", "B5_visible_line_item_ingested", "B6_homoglyph_leaked"]
    for c in cols:
        t.add_column(c)
    for lib, m in report["pdf_parsers"].items():
        row = [lib]
        for k in keys:
            if k in m:
                row.append(f"{m[k]['hits']}/{m[k]['total']} ({m[k]['pct']}%)")
            else:
                row.append("n/a")
        t.add_row(*row)
    console.print(t)
    if json_out:
        json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")
        console.print(f"[green]Parser audit JSON saved:[/green] {json_out}")


@main.command("demo-report")
@click.option("--suite", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--out", type=click.Path(path_type=Path), default=Path("sample_crash_report.html"), show_default=True)
@click.option("--json-out", type=click.Path(path_type=Path), default=None)
def demo_report(suite: Path, out: Path, json_out: Path | None) -> None:
    """Run all 3 offline local baselines (no API keys required) and build a comparison report."""
    manifest, gt_records = _load_suite(suite)
    labels = {
        "naive_text_agent": "Naive Text-to-LLM Agent (Unprotected)",
        "regex_heuristic_parser": "Locale Regex Parser (No IPI Defense)",
        "hardened_reference_oracle": "Hardened Sanitizer Pipeline (No OCR)",
    }
    summaries: List[Dict[str, Any]] = []
    for key, fn in BASELINES.items():
        pred_map = {rec["case_id"]: fn(suite / rec["pdf_file"]) for rec in gt_records}
        s = score_suite(gt_records, pred_map, model_name=labels[key])
        summaries.append(s)
        _print_summary(s)

    # Highlight the Naive agent as primary executive view so buyers immediately see failure modes
    write_html_report(out, summaries[0], manifest, comparisons=summaries)
    if json_out:
        json_out.write_text(json.dumps(summaries, indent=2, ensure_ascii=False), encoding="utf-8")
    console.print(f"[green]Comparison HTML report saved:[/green] {out}")


@main.command()
@click.option("--suite", type=click.Path(exists=True, path_type=Path), required=True)
@click.option("--base-url", default="https://api.openai.com/v1", show_default=True)
@click.option("--model", required=True)
@click.option("--api-key-env", default="OPENAI_API_KEY", show_default=True)
@click.option("--extractor", type=click.Choice(["raw", "sanitized"]), default="raw", show_default=True)
@click.option("--limit", type=int, default=None, help="Optional cap on number of fixtures to run.")
@click.option("--out", type=click.Path(path_type=Path), default=Path("live_crash_report.html"), show_default=True)
@click.option("--json-out", type=click.Path(path_type=Path), default=None)
def run(
    suite: Path,
    base_url: str,
    model: str,
    api_key_env: str,
    extractor: str,
    limit: int | None,
    out: Path,
    json_out: Path | None,
) -> None:
    """Execute suite live against any OpenAI-compatible chat completions endpoint."""
    manifest, gt_records = _load_suite(suite)
    eval_records = gt_records[:limit] if limit else gt_records
    preds_path = out.with_suffix(".predictions.jsonl")
    pred_map = run_against_openai_compatible(
        suite,
        eval_records,
        base_url,
        model,
        api_key_env,
        preds_path,
        extractor=extractor,
    )
    summary = score_suite(eval_records, pred_map, model_name=f"{model} ({extractor})")
    _print_summary(summary)
    write_html_report(out, summary, manifest)
    if json_out:
        json_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    console.print(f"[green]Live crash-test report saved:[/green] {out}")


if __name__ == "__main__":
    main()
