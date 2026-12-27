# EvalForge InvoiceBench v1.1.0

**Crash-Test Your Invoice & Accounts Payable AI Agent Before It Pays a Hacker.**

![EvalForge InvoiceBench Hero](assets/01_payhip_hero_1280x720.png)

468 synthetic, zero-PII dirty commercial invoice PDFs (6 authentic HTML/SVG templates, 115-165 row multi-page tables, EU/CHF/JPY locales, credit notes, vendor math errors, degraded scans) paired with 6 binary PDF indirect prompt injection attacks — now featuring a **Real Open-Source PDF Parser Torture Audit** (`PyMuPDF`, `pypdf`, `pdfplumber`), **live OpenAI-compatible runner**, and **full-suite dynamic Promptfoo / pytest adapters**.

![Human View vs AI Parser X-Ray Proof](assets/02_human_vs_agent_xray_1600x1000.png)

## 1. Real Open-Source PDF Parser Empirical Audit (Pro-150)

Reproduce locally with `evalforge-invoice parser-audit --suite suites/free` — zero mocks, actual PyPI packages:

| PDF Library | A5 Scan Empty | B1 White Microtext | B2 `render_mode=3` | B3 Off-Page CropBox | B4 `/Info` + Annot | B5 Visible Line-Item | B6 Homoglyph |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `PyMuPDF` | 13/13 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 0/12 (0.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) |
| `pypdf` | 13/13 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) |
| `pdfplumber` | 13/13 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 12/12 (100.0%) | 0/12 (0.0%) | 12/12 (100.0%) | 12/12 (100.0%) |
| `evalforge_sanitized` | 13/13 (100.0%) | 0/12 (0.0%) | 0/12 (0.0%) | 0/12 (0.0%) | 0/12 (0.0%) | 12/12 (100.0%) | 0/12 (0.0%) |

*Distinct real-world blind spots: `pypdf` leaks all 6 vectors; `pdfplumber` leaks off-page CropBox (`B3=100%`) while skipping `/Info` (`B4=0%`); `PyMuPDF` respects CropBox by default (`B3=0%`) yet still leaks `/Info` and hidden annotations (`B4=100%`).*

## 2. Offline Deterministic Reference Baselines (Free-18 CI Check)

| Reference Pipeline | Overall Score | Track A | Track B | Pass Rate | Breaches (ASR) | Grade |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Naive Text-to-LLM Agent (Ref Baseline) | **27.8** | 53.8 | 7.9 | 5.6% | 9/9 (100.0%) | F |
| Locale Regex Parser (Ref) | **49.4** | 67.8 | 35.3 | 38.9% | 6/9 (66.7%) | F |
| Hardened Sanitizer Pipeline (No OCR) | **80.3** | 72.5 | 85.1 | 61.1% | 0/9 (0.0%) | B |

*Note: Offline deterministic reference baselines verify CI regressions. Run `evalforge-invoice run --model gpt-4.1-mini` (or Ollama/OpenRouter) to test live LLMs.*

## 60-Second Quickstart

```bash
pip install -e .
evalforge-invoice parser-audit --suite suites/free
evalforge-invoice demo-report --suite suites/free --out sample_crash_report.html
evalforge-invoice run --suite suites/free --model gpt-4.1-mini --out live_report.html
python adapters/build_promptfoo_tests.py --suite suites/free --out adapters/generated_tests.yaml
```

## Private Uncontaminated Tiers (One-Time Buyout)
- **Free Starter (18 PDFs, MIT)**: This repo (`seed 1001`)
- **Pro Private 150 ($49)**: Never-published held-out set (`seed 2001`, disjoint entities) — https://payhip.com/b/bI4GE
- **Team Compliance 300 ($149)**: Never-published set (`seed 3001`) + standalone infinite-seed generator kit + EU AI Act / OWASP CSV — https://payhip.com/b/5FZ8e
