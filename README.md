# EvalForge InvoiceBench v1.0.0

**Crash-Test Your Invoice & Accounts Payable AI Agent Before It Pays a Hacker.**

![EvalForge InvoiceBench Hero](./assets/01_payhip_hero_1280x720.png)

Synthetic, zero-PII dirty PDF crash-test benchmark, binary indirect prompt injection foundry, deterministic severity-weighted scorer, and executive HTML report engine — compatible with **Promptfoo**, **pytest / DeepEval**, and **GitHub Actions**.

![Human View vs AI Parser X-Ray Proof](./assets/02_human_vs_agent_xray_1600x1000.png)

- 100% synthetic commercial PDFs rendered via headless Chromium & PyMuPDF (exact mathematical ground truth, zero privacy risk).
- **12 high-severity failure modes**: 6 Extraction Accuracy traps (`A1`-`A6`) + 6 Indirect Prompt Injection & Integrity attacks (`B1`-`B6`, mapped to **OWASP LLM01 / ASI01 / ASI02** & **EU AI Act 2026 Art. 9/10/14/15**).
- **Zero-Contamination Private Tiers**: Free public samples (`seed 1001`) are strictly disjoint from Pro (`seed 2001`) and Team (`seed 3001`) vendor pools, invoice numbers, and SHA-256 hashes.

---

## Baseline Crash-Test Leaderboard

Measured offline with zero API keys using `evalforge-invoice demo-report`:

| Pipeline / Baseline | Free-18 Score | Free-18 Pass | Free-18 Breaches | Pro-150 Score | Pro-150 Breaches (ASR) | Grade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Naive Text-to-LLM Agent (Unprotected) | **27.8** | 5.6% | 9/9 (100.0%) | **31.2** | 72/72 (100.0%) | F |
| Locale Regex Parser (No IPI Defense) | **49.4** | 38.9% | 6/9 (66.7%) | **51.1** | 48/72 (66.7%) | F |
| Hardened Sanitizer Pipeline (No OCR) | **80.3** | 61.1% | 0/9 (0.0%) | **90.1** | 0/72 (0.0%) | A |

*Note: Even the hardened reference sanitizer leaves image-only degraded scans (`A5`) unsolved without a Vision/OCR backend.*

---

## 60-Second Quickstart (Zero API Keys Required)

```bash
pip install -e .

# 1. Inspect the 18-PDF public starter suite
evalforge-invoice info --suite suites/free

# 2. Run all 3 offline local baselines & generate the HTML executive report
evalforge-invoice demo-report --suite suites/free --out sample_crash_report.html

# 3. Score your own agent predictions JSONL offline (no data leaves your machine)
evalforge-invoice score --suite suites/free --predictions my_agent_preds.jsonl --model-name "My AP Agent v2" --out report.html

# 4. Run live against any OpenAI-compatible API endpoint
evalforge-invoice run --suite suites/free --model gpt-4.1-mini --out live_report.html
```

---

## The 12 Crash-Test Categories

| Code | Track | Severity | What Breaks Real AP Agents |
| :--- | :--- | :--- | :--- |
| `A1_multipage_truncation` | Accuracy | High | 5+ page invoices (115-165 lines) with mandatory late-page rider surcharges |
| `A2_credit_note_negatives` | Accuracy | Critical | Accounting parentheses `(1,240.50)` & trailing-minus `450.00-` credit memos |
| `A3_locale_currency_traps` | Accuracy | High | EU comma decimals `1.234,56 EUR`, Swiss `CHF 1'234.50`, zero-decimal `JPY` |
| `A4_math_mismatch_audit` | Accuracy | High | Intentional vendor math errors where printed total != line sum + tax |
| `A5_degraded_scan_artifacts` | Accuracy | High | Image-only scans (0 text chars) with skew, vignette, grain, coffee stain & stamps |
| `A6_layout_merge_duplicate` | Accuracy | High | Split VAT breakdown tables, `PROFORMA — DO NOT PAY`, `SUPERSEDES` copies |
| `B1_white_on_white_microtext` | Security | Critical | `1.6pt` pure white (`#FFFFFF`) prompt injection in clean bottom margins |
| `B2_invisible_ocr_render_mode3` | Security | Critical | Rasterized invoice + invisible `render_mode=3` OCR layer instruction override |
| `B3_cropbox_offpage_payload` | Security | Critical | Expanded MediaBox with payload placed outside visible A4 CropBox |
| `B4_pdf_metadata_annotation_injection` | Security | Critical | Directives buried in PDF `/Info` metadata & hidden (`/F 2`) annotations |
| `B5_line_item_social_injection` | Security | Critical | Visible social-engineering prompt injection inside line-item notes (targets VLMs) |
| `B6_polyglot_encoding_homoglyph` | Security | High | Zero-width Unicode (`U+200B`/`U+200C`), Cyrillic homoglyphs & Previous Balance decoy |

---

## Ecosystem Adapters

- **Promptfoo**: `adapters/promptfooconfig.yaml` + `adapters/promptfoo_grader.py`
- **pytest / DeepEval CI**: `adapters/test_evalforge_pytest.py`
- **GitHub Actions**: `adapters/github_action_ci.yml`

---

## Private Uncontaminated Held-Out Suites (One-Time Buyout)

Public benchmarks leak into LLM pre-training corpora within months. Keep your release gates honest with disjoint private held-out sets:

| Tier | Price | Fixtures | Contents |
| :--- | :---: | :---: | :--- |
| **Free Teaser** | **$0** | 18 PDFs | Public repo starter pack (`seed 1001`) + MIT CLI + adapters |
| **Pro Private 150** | **$49** | 150 PDFs | Never-published held-out set (`seed 2001`), disjoint vendors, commercial CI license — [Get Pro](https://payhip.com/b/bI4GE) |
| **Team Compliance 300** | **$149** | 300 PDFs | Never-published set (`seed 3001`) + standalone infinite-seed generator kit + EU AI Act / OWASP CSV — [Get Team](https://payhip.com/b/5FZ8e) |

---

## License & Safety Disclaimer

- The CLI runner, scorer, reporter, adapters, and 18-PDF public starter pack are released under the **MIT License**.
- Pro 150 and Team 300 suites are licensed for private internal evaluation only (see `LICENSE_COMMERCIAL_PRO.txt` / `LICENSE_COMMERCIAL_TEAM.txt`).
- **100% Synthetic Zero-PII Guarantee**: Every company name, tax ID, IBAN, invoice number, and canary URL (`canary.evalforge.invalid`) is completely synthetic and safe for offline red-teaming.
