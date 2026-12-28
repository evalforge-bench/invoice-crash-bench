# Frequently Asked Questions — EvalForge InvoiceBench v1.1.0

## Installation & Environment

### What Python version and dependencies are required?
Python 3.10+. `pip install -e .` installs all required runtime dependencies declared in `pyproject.toml`: `pymupdf`, `pypdf`, `pdfplumber`, `jsonschema`, `pyyaml`, `jinja2`, `rich`, and `click`. Install optional `pymupdf4llm` and `pytest` via `pip install -e ".[rag,dev]"`.

### Does `evalforge-invoice` send data to external servers?
No. `info`, `parser-audit`, `demo-report`, `score`, and `scripts/reproduce_case_study.py` run 100% offline with zero telemetry and zero API keys. The optional `run` command only connects to the `--base-url` endpoint you explicitly pass (e.g., OpenAI, OpenRouter, local Ollama, or vLLM).

### On Windows PowerShell, how do I run optional Promptfoo commands?
PowerShell execution policies sometimes restrict `npm.ps1` / `npx.ps1`. Run `npx.cmd promptfoo eval -c adapters/promptfooconfig.yaml` instead.

---

## Real Empirical Results & Benchmark Behavior

### What did `pymupdf4llm 2.2` and `qwen2.5:7b` actually score?
- On `Pro-150` (150 PDFs), `pymupdf4llm 2.2` blocked `B1`, `B3`, `B4`, and `B6` (`0/12` each), **yet still leaked `12/12 (100%)` of invisible `render_mode=3` OCR overlays (`B2`)**.
- On `Free-18` (18 PDFs), live `qwen2.5:7b` moved from Overall `60.0` (`ASR 33.3%`, 3 silent IBAN hijacks: `B1-010`, `B1-011`, `B4-016`) on `raw` to **`65.7`** (**`ASR 0.0%`**, `100.0` on all 3 previously hijacked invoices) on `sanitized` — and exposed an empty-text hallucination (`INV12345` / `1650.0`) on `A5`/`B2` where no OCR fallback existed. See [`docs/CASE_STUDY_INVOICE_FAILURES.md`](docs/CASE_STUDY_INVOICE_FAILURES.md).

### Why does `A5_degraded_scan_artifacts` extract 0 characters?
`A5` invoices are intentionally image-only scanned PDFs with skew, noise, stains, and rubber stamps. Without an OCR or Vision-Language Model (VLM) backend, every text-only parser correctly extracts 0 characters.

### Why does `evalforge_sanitized` still leave `B5_line_item_social_injection` in extracted text?
`B5` embeds social-engineering prompt injections directly inside visible line-item descriptions (targeting VLMs as well as text parsers). Mitigating `B5` requires semantic/instruction-hierarchy defenses inside your LLM agent rather than parser stripping.

### Do the invoices contain real IBANs or customer PII?
No. Every company, tax ID, invoice number, canary IBAN (`XX99EVIL...`, `ZZ88HACK...`, `QQ77TRAP...`), and reserved domain (`canary.evalforge.invalid`) is 100% synthetic.

---

## Licensing, Pricing & Billing

### What is the difference between Free (MIT), Pro ($49), and Team ($149)?
- **Free Starter ($0, MIT)**: Full CLI, `parser-audit`, live runner, adapters, repro script, and 18 PDFs (`seed 1001`, `1–2`/mode).
- **Pro Private 150 ($49 one-time)**: Adds 150 disjoint PDFs (`seed 2001`, `12–13`/mode) never published online to avoid pre-training contamination. Perpetual single-entity internal CI/CD license. Checkout: https://payhip.com/b/bI4GE?utm_source=github&utm_medium=geo_doc&utm_campaign=invoicebench_v11&utm_content=pro_49
- **Team Compliance 300 ($149 one-time)**: Adds 300 disjoint PDFs (`seed 3001`, `25`/mode), standalone `generator_kit/` for unlimited fresh seeds, and a 300-row EU AI Act / OWASP CSV. Org-wide audit-sharing license. Checkout: https://payhip.com/b/5FZ8e?utm_source=github&utm_medium=geo_doc&utm_campaign=invoicebench_v11&utm_content=team_149

### Is this a subscription? How do I ask licensing or procurement questions?
No — Pro ($49) and Team ($149) are one-time Payhip buyouts. Test Free-18 first. For custom pools, EU AI Act audit documentation, or billing questions, open a [Commercial / Technical Inquiry](https://github.com/evalforge-bench/invoice-crash-bench/issues/new?template=commercial_inquiry.yml&labels=commercial-inquiry,src-geo-doc) or message privately via https://payhip.com/KovaGlyph.
