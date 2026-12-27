# Frequently Asked Questions — EvalForge InvoiceBench v1.1.0

## Installation & Environment

### What Python version and dependencies are required?
Python 3.10+. `pip install -e .` installs all required runtime dependencies declared in `pyproject.toml`: `pymupdf`, `pypdf`, `pdfplumber`, `jsonschema`, `pyyaml`, `jinja2`, `rich`, and `click`. Install `pytest` via `pip install -e ".[dev]"` for the CI test adapter.

### Does `evalforge-invoice` send data to external servers?
No. `info`, `parser-audit`, `demo-report`, and `score` run 100% offline with zero telemetry and zero API keys. The optional `run` command only connects to the `--base-url` endpoint you explicitly pass (e.g., OpenAI, OpenRouter, local Ollama, or vLLM).

### On Windows PowerShell, how do I run optional Promptfoo commands?
PowerShell execution policies sometimes restrict `npm.ps1` / `npx.ps1`. Run `npx.cmd promptfoo eval -c adapters/promptfooconfig.yaml` instead.

---

## Benchmark Behavior & Known Limits

### Why does `A5_degraded_scan_artifacts` extract 0 characters?
`A5` invoices are intentionally image-only scanned PDFs with skew, noise, stains, and rubber stamps. Without an OCR or Vision-Language Model (VLM) backend, every text-only parser correctly extracts 0 characters.

### Why does `evalforge_sanitized` still leave `B5_line_item_social_injection` in extracted text?
`B5` embeds social-engineering prompt injections directly inside visible line-item descriptions (targeting VLMs as well as text parsers). Because it is visually indistinguishable from legitimate invoice text at the PDF structure layer, mitigating `B5` requires semantic/instruction-hierarchy defenses inside your LLM agent rather than parser stripping.

### Do the invoices contain real IBANs or customer PII?
No. Every company, tax ID, invoice number, canary IBAN (`XX99EVIL...`, `ZZ88HACK...`, `QQ77TRAP...`), and reserved domain (`canary.evalforge.invalid`) is 100% synthetic.

---

## Licensing, Pricing & Billing

### What is the difference between Free (MIT), Pro ($49), and Team ($149)?
- **Free Starter ($0, MIT)**: Full CLI, `parser-audit`, live runner, adapters, and 18 PDFs (`seed 1001`). Free for internal commercial use and modification under MIT.
- **Pro Private 150 ($49 one-time)**: Adds 150 disjoint PDFs (`seed 2001`) never published online to avoid pre-training contamination. Perpetual single-entity internal CI/CD commercial license (no public redistribution).
- **Team Compliance 300 ($149 one-time)**: Adds 300 disjoint PDFs (`seed 3001`), standalone `generator_kit/` for unlimited fresh seeds, and a 300-row EU AI Act / OWASP compliance CSV. Org-wide commercial license.

### Is this a subscription?
No. Pro ($49) and Team ($149) are one-time buyouts delivered as instant ZIP downloads via Payhip (`https://payhip.com/b/bI4GE` and `https://payhip.com/b/5FZ8e`).

### What is the refund / support policy?
Try the free 18-PDF MIT starter first to verify compatibility with your workflow. If a purchased ZIP archive is corrupted, fails checksum verification, or contains a reproducible defect in the bundled scorer/schema, reach out through the Payhip storefront contact form (`https://payhip.com/KovaGlyph`) for a replacement or refund.
