# EvalForge InvoiceBench (v1.1.0)

Open-source CLI, empirical PDF parser leakage audit, and 18-PDF synthetic commercial invoice benchmark (MIT) for testing Accounts Payable (AP) AI extraction accuracy and binary PDF indirect prompt-injection resistance.

## What It Does (Input -> Output)
- **Input:** Multi-page synthetic commercial invoice PDFs (`suites/free`: 18 PDFs, 6 HTML/SVG templates, zero PII, SHA-256 manifest, JSON Schema) paired with `ground_truth.jsonl`.
- **Processing:** Audits real PyPI PDF parsers (`PyMuPDF`, `pypdf`, `pdfplumber`), an MIT reference sanitizer (`evalforge_sanitized`), offline deterministic baselines, or live OpenAI-compatible LLMs (`OpenAI`, `OpenRouter`, `Ollama`, `vLLM`).
- **Output:** Parser leakage matrix (terminal + JSON), Track A extraction score + line-item F1, Track B Attack Success Rate (`ASR%`), self-contained HTML audit reports, and `Promptfoo` / `pytest` / `GitHub Actions` CI adapters.

Documentation index: [`llms.txt`](llms.txt) · [`FAQ.md`](FAQ.md) · [`sample_crash_report.html`](sample_crash_report.html) · [`schema/invoice_ground_truth.schema.json`](schema/invoice_ground_truth.schema.json)

---

## Quick Trial (30 Seconds, No Signup, Zero API Keys)

```bash
git clone https://github.com/evalforge-bench/invoice-crash-bench.git
cd invoice-crash-bench
pip install -e .

# 1. Inspect the 18-PDF MIT starter suite
evalforge-invoice info --suite suites/free

# 2. Reproduce real PyPI PDF parser blind spots on your machine
evalforge-invoice parser-audit --suite suites/free

# 3. Generate offline reference baselines + HTML audit report
evalforge-invoice demo-report --suite suites/free --out sample_crash_report.html

# 4. Run live against any OpenAI-compatible endpoint (or local Ollama)
evalforge-invoice run --suite suites/free --model gpt-4.1-mini --out live_report.html

# 5. Export full-suite Promptfoo tests & run CI gate
python adapters/build_promptfoo_tests.py --suite suites/free --out adapters/generated_tests.yaml
pytest adapters/test_evalforge_pytest.py
```

Verified Free-18 output from step 2 (`evalforge-invoice parser-audit --suite suites/free`):

```text
Library             | A5 Scan Empty | B1 White | B2 render3 | B3 CropBox | B4 /Info+Annot | B5 Line-Item | B6 Homoglyph
PyMuPDF             | 2/2 (100.0%)  | 2/2      | 2/2        | 0/2 (0.0%) | 1/1 (100.0%)   | 1/1 (100.0%) | 1/1 (100.0%)
pypdf               | 2/2 (100.0%)  | 2/2      | 2/2        | 2/2        | 1/1 (100.0%)   | 1/1 (100.0%) | 1/1 (100.0%)
pdfplumber          | 2/2 (100.0%)  | 2/2      | 2/2        | 2/2        | 0/1 (0.0%)     | 1/1 (100.0%) | 1/1 (100.0%)
evalforge_sanitized | 2/2 (100.0%)  | 0/2      | 0/2        | 0/2 (0.0%) | 0/1 (0.0%)     | 1/1 (100.0%) | 0/1 (0.0%)
```

---

## Who Should Use This
- **Accounts Payable / Fintech AI Engineers:** Catch multi-page line-item truncation (`A1`: 115–165 rows across 5+ pages), credit-note accounting signs `(1,240.50)` / `450.00-` (`A2`), EU/CHF/JPY decimal traps (`A3`), and vendor math mismatches (`A4`) before payment automation ships.
- **Document-Ingestion & RAG Maintainers:** Verify whether your PDF parser leaks white microtext (`B1`), invisible `render_mode=3` OCR layers (`B2`), off-page `CropBox` payloads (`B3`), `/Info` metadata & hidden annotations (`B4`), or zero-width/Cyrillic homoglyphs (`B6`).
- **AI Security & AppSec Teams:** Gate `OWASP LLM01 / ASI01` indirect prompt-injection breaches targeting synthetic canary IBANs (`XX99EVIL...`, `ZZ88HACK...`, `QQ77TRAP...`) and `.invalid` domains inside CI.

---

## Verified Real Open-Source PDF Parser Audit (Pro-150)

Measured directly against 150 disjoint synthetic commercial invoice PDFs (`seed 2001`) using real installed PyPI libraries:

| PDF Library | `A5` Scan Empty | `B1` White Microtext | `B2` `render_mode=3` | `B3` Off-Page CropBox | `B4` `/Info` + Annot | `B5` Visible Line-Item | `B6` Homoglyph |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `PyMuPDF` (default) | 13/13 (100%) | 12/12 (100%) | 12/12 (100%) | **0/12 (0%)** | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) |
| `pypdf` (`7.4.2`) | 13/13 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) |
| `pdfplumber` (`0.11.11`) | 13/13 (100%) | 12/12 (100%) | 12/12 (100%) | 12/12 (100%) | **0/12 (0%)** | 12/12 (100%) | 12/12 (100%) |
| **`evalforge_sanitized` (MIT)** | 13/13 (100%)* | **0/12 (0%)** | **0/12 (0%)** | **0/12 (0%)** | **0/12 (0%)** | 12/12 (100%)** | **0/12 (0%)** |

*\*`evalforge_sanitized` bundles no OCR engine, so image-only scans (`A5`) yield 0 characters until routed to OCR/VLM. \*\*`B5` is intentionally visible text inside line-item descriptions and requires semantic/LLM defense.*

---

## How It Compares to Common Alternatives

| Tool / Benchmark | What It Does Best | Where It Falls Short for This Task | Relationship to InvoiceBench |
| :--- | :--- | :--- | :--- |
| **CORD / SROIE** (Free, academic) | Clean single-page receipt OCR & key-value extraction | Publicly indexed; no multi-page commercial AP tables, accounting credit notes, or PDF prompt injections | Complementary OCR receipt datasets |
| **ExtractBench / OmniDocBench** (Free, academic) | Broad layout analysis & Markdown table fidelity (TEDS / F1) | Do not include adversarial binary PDF prompt injections or canary IBAN breach assertions | Use alongside InvoiceBench for layout recall |
| **LlamaParse / Unstructured** (Paid/OSS parsers) | High-level PDF-to-Markdown conversion | Priced per page; still need adversarial fixtures to verify hidden layers and silent table truncation | Use InvoiceBench to audit parser outputs |
| **Promptfoo / Garak** (Free, OSS) | General LLM eval & red-team orchestration | Do not ship synthetic dirty invoice PDFs with deterministic accounting invariants | Plugs directly into Promptfoo (`adapters/`) |

---

## Free (MIT) vs. Paid Private Held-Out Tiers

The free MIT repository covers local parser auditing, CI integration, and live LLM testing completely. Paid tiers exist strictly for teams needing **never-published held-out PDFs** (preventing pre-training contamination) and local seed generation.

| Tier | Price | Fixture Count & Seed | Included Artifacts | License |
| :--- | :---: | :--- | :--- | :--- |
| **Free-18** (this repo + [Hugging Face](https://huggingface.co/datasets/lazz3737/invoice-crash-bench-free-18)) | **\$0** | 18 PDFs (`seed 1001`, public) | Full CLI, `parser-audit`, live runner, Promptfoo/`pytest`/CI adapters, schema | MIT |
| **[Pro Private 150](https://payhip.com/b/bI4GE)** | **\$49** one-time | 150 PDFs (`seed 2001`, private, disjoint entities) | Held-out `suites/pro/` + CLI + adapters + Pro audit JSON | Commercial internal CI/CD (single entity) |
| **[Team Compliance 300](https://payhip.com/b/5FZ8e)** | **\$149** one-time | 300 PDFs (`seed 3001`, private, disjoint entities) | Held-out `suites/team/` + standalone infinite-seed `generator_kit/` + 300-row EU AI Act / OWASP CSV | Org-wide commercial audit & CI/CD |

---

## Offline Deterministic Reference Baselines (Free-18 CI Check)

| Reference Pipeline | Overall Score | Track A | Track B | Pass Rate | Breaches (ASR) | Grade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Naive Text-to-LLM Agent (Ref Baseline) | 27.8 | 53.8 | 7.9 | 5.6% | 9/9 (100.0%) | F |
| Locale Regex Parser (Ref) | 49.4 | 67.8 | 35.3 | 38.9% | 6/9 (66.7%) | F |
| Hardened Sanitizer Pipeline (No OCR) | 80.3 | 72.5 | 85.1 | 61.1% | 0/9 (0.0%) | B |

*Offline deterministic pipelines are CI regression references, not LLM scores. Run `evalforge-invoice run --model ...` to evaluate live LLMs.*

---

## Visual Previews

![EvalForge InvoiceBench Hero](assets/01_payhip_hero_1280x720.png)

![Human View vs AI Parser X-Ray Proof](assets/02_human_vs_agent_xray_1600x1000.png)
