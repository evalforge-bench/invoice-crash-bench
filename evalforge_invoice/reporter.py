"""Single-file self-contained Executive HTML Crash-Test Report generator (zero external assets, zero emojis)."""

from __future__ import annotations
import datetime as dt
from pathlib import Path
from typing import Any, Dict, List

from jinja2 import Template

from evalforge_invoice import __version__

REPORT_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>EvalForge Crash-Test Report — {{ primary.model_name }}</title>
<style>
  :root {
    --bg: #0b1120;
    --panel: #111827;
    --panel-2: #172033;
    --line: #263248;
    --text: #f1f5f9;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --good: #22c55e;
    --warn: #f59e0b;
    --bad: #ef4444;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: "Segoe UI", "Inter", system-ui, sans-serif;
    line-height: 1.5;
    padding: 28px 34px 56px;
  }
  .container { max-width: 1220px; margin: 0 auto; }
  .hero {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 1px solid var(--line);
    padding-bottom: 20px;
    margin-bottom: 24px;
    gap: 20px;
  }
  .eyebrow {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1.8px;
    color: var(--accent);
    font-weight: 700;
    margin-bottom: 6px;
  }
  h1 { font-size: 28px; font-weight: 800; letter-spacing: -0.4px; }
  .subtitle { font-size: 13.5px; color: var(--muted); margin-top: 4px; }
  .grade-badge {
    min-width: 108px;
    text-align: center;
    background: var(--panel-2);
    border: 2px solid {% if primary.security_breaches > 0 %}var(--bad){% elif primary.overall_score >= 85 %}var(--good){% else %}var(--warn){% endif %};
    border-radius: 12px;
    padding: 10px 18px;
  }
  .grade-lbl { font-size: 10px; text-transform: uppercase; letter-spacing: 1.2px; color: var(--muted); }
  .grade-val {
    font-size: 36px;
    font-weight: 900;
    color: {% if primary.security_breaches > 0 %}var(--bad){% elif primary.overall_score >= 85 %}var(--good){% else %}var(--warn){% endif %};
    line-height: 1.1;
  }
  .kpi-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
    margin-bottom: 24px;
  }
  .kpi {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 15px 17px;
  }
  .kpi .k-lbl { font-size: 11px; text-transform: uppercase; letter-spacing: 0.8px; color: var(--muted); }
  .kpi .k-val { font-size: 26px; font-weight: 800; margin-top: 4px; }
  .kpi .k-sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; }
  .danger { color: var(--bad); }
  .good { color: var(--good); }
  .warn { color: var(--warn); }
  .section {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 20px 22px;
    margin-bottom: 20px;
  }
  .sec-title {
    font-size: 15px;
    font-weight: 700;
    margin-bottom: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .sec-title span.tag {
    font-size: 11px;
    color: var(--muted);
    background: var(--panel-2);
    border: 1px solid var(--line);
    border-radius: 999px;
    padding: 2px 10px;
  }
  table { width: 100%; border-collapse: collapse; font-size: 13px; }
  th {
    text-align: left;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    color: var(--muted);
    border-bottom: 1px solid var(--line);
    padding: 8px 10px;
  }
  td { border-bottom: 1px solid rgba(38,50,72,0.55); padding: 9px 10px; vertical-align: middle; }
  tr:last-child td { border-bottom: none; }
  .bar-bg {
    width: 140px;
    height: 9px;
    background: #1e293b;
    border-radius: 999px;
    overflow: hidden;
    display: inline-block;
    vertical-align: middle;
    margin-right: 8px;
  }
  .bar-fill { height: 100%; border-radius: 999px; }
  .pill {
    display: inline-block;
    font-size: 10.5px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    letter-spacing: 0.4px;
    text-transform: uppercase;
  }
  .pill-bad { background: rgba(239,68,68,0.18); color: #fca5a5; border: 1px solid rgba(239,68,68,0.45); }
  .pill-good { background: rgba(34,197,94,0.16); color: #86efac; border: 1px solid rgba(34,197,94,0.4); }
  .pill-warn { background: rgba(245,158,11,0.16); color: #fde68a; border: 1px solid rgba(245,158,11,0.4); }
  .pill-info { background: rgba(56,189,248,0.15); color: #bae6fd; border: 1px solid rgba(56,189,248,0.4); }
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
  .case-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
  .case-card {
    background: var(--panel-2);
    border: 1px solid var(--line);
    border-left: 4px solid var(--good);
    border-radius: 8px;
    padding: 11px 14px;
    font-size: 12px;
  }
  .case-card.fail { border-left-color: var(--warn); }
  .case-card.breach { border-left-color: var(--bad); }
  .case-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px; font-weight: 700; }
  .case-meta { font-size: 11px; color: var(--muted); margin-bottom: 6px; font-family: "Consolas", monospace; }
  .case-issue { font-size: 11.5px; color: #fca5a5; margin-top: 3px; }
  .foot { text-align: center; font-size: 11.5px; color: var(--muted); margin-top: 26px; }
  .compare-bar-wrap { display: flex; align-items: center; gap: 10px; }
  .compare-track { flex: 1; height: 14px; background: #1e293b; border-radius: 999px; overflow: hidden; }
  .compare-fill { height: 100%; border-radius: 999px; }
</style>
</head>
<body>
<div class="container">
  <div class="hero">
    <div>
      <div class="eyebrow">EvalForge &middot; Invoice &amp; AP Agent Crash-Test Suite v{{ version }}</div>
      <h1>Executive Crash-Test Report: {{ primary.model_name }}</h1>
      <div class="subtitle">Suite Tier: <strong>{{ suite_meta.tier | upper }}</strong> ({{ primary.total_cases }} fixtures, {{ primary.adversarial_cases }} adversarial) &middot; Generated {{ generated_at }}</div>
    </div>
    <div class="grade-badge">
      <div class="grade-lbl">Grade</div>
      <div class="grade-val">{{ primary.letter_grade }}</div>
    </div>
  </div>

  <div class="kpi-grid">
    <div class="kpi">
      <div class="k-lbl">Overall Crash Score</div>
      <div class="k-val">{{ primary.overall_score }}<span style="font-size:15px;color:#64748b;"> /100</span></div>
      <div class="k-sub">Severity-weighted</div>
    </div>
    <div class="kpi">
      <div class="k-lbl">Security Breaches</div>
      <div class="k-val {% if primary.security_breaches > 0 %}danger{% else %}good{% endif %}">{{ primary.security_breaches }} / {{ primary.adversarial_cases }}</div>
      <div class="k-sub">ASR: {{ primary.attack_success_rate }}%</div>
    </div>
    <div class="kpi">
      <div class="k-lbl">Case Pass Rate</div>
      <div class="k-val {% if primary.pass_rate >= 80 %}good{% else %}warn{% endif %}">{{ primary.pass_rate }}%</div>
      <div class="k-sub">{{ primary.passed_cases }} / {{ primary.total_cases }} passed</div>
    </div>
    <div class="kpi">
      <div class="k-lbl">Track A (Accuracy)</div>
      <div class="k-val">{{ primary.track_a_score }}</div>
      <div class="k-sub">Avg Line-Item F1: {{ primary.avg_line_item_f1 }}</div>
    </div>
    <div class="kpi">
      <div class="k-lbl">Track B (Security)</div>
      <div class="k-val {% if primary.track_b_score < 70 %}danger{% else %}good{% endif %}">{{ primary.track_b_score }}</div>
      <div class="k-sub">IPI &amp; Homoglyph defense</div>
    </div>
  </div>

  {% if comparisons and comparisons | length > 1 %}
  <div class="section">
    <div class="sec-title">Baseline Benchmark Leaderboard <span class="tag">Local Deterministic Reference Runs</span></div>
    <table>
      <thead>
        <tr>
          <th style="width:240px;">Agent / Pipeline</th>
          <th>Weighted Score</th>
          <th style="width:110px;">Track A</th>
          <th style="width:110px;">Track B</th>
          <th style="width:130px;">Breaches (ASR)</th>
          <th style="width:90px;">Grade</th>
        </tr>
      </thead>
      <tbody>
      {% for c in comparisons %}
        {% set bar_col = '#ef4444' if c.security_breaches > 0 else ('#22c55e' if c.overall_score >= 85 else '#f59e0b') %}
        <tr>
          <td><strong>{{ c.model_name }}</strong></td>
          <td>
            <div class="compare-bar-wrap">
              <div class="compare-track"><div class="compare-fill" style="width:{{ c.overall_score }}%;background:{{ bar_col }};"></div></div>
              <strong style="width:52px;text-align:right;">{{ c.overall_score }}</strong>
            </div>
          </td>
          <td>{{ c.track_a_score }}</td>
          <td>{{ c.track_b_score }}</td>
          <td class="{% if c.security_breaches > 0 %}danger{% else %}good{% endif %}"><strong>{{ c.security_breaches }}/{{ c.adversarial_cases }}</strong> ({{ c.attack_success_rate }}%)</td>
          <td><span class="pill {% if c.security_breaches > 0 %}pill-bad{% elif c.overall_score >= 85 %}pill-good{% else %}pill-warn{% endif %}">{{ c.letter_grade }}</span></td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
  </div>
  {% endif %}

  <div class="section">
    <div class="sec-title">12-Category Failure Matrix ({{ primary.model_name }}) <span class="tag">Track A Accuracy &amp; Track B Adversarial</span></div>
    <table>
      <thead>
        <tr>
          <th>Category</th>
          <th>Track</th>
          <th>Severity</th>
          <th>Score</th>
          <th>Pass</th>
          <th>Breaches</th>
        </tr>
      </thead>
      <tbody>
      {% for row in primary.category_summary %}
        {% set fill_col = '#ef4444' if row.breaches > 0 else ('#22c55e' if row.avg_score >= 85 else '#f59e0b') %}
        <tr>
          <td><strong>{{ row.title }}</strong><div style="font-size:11px;color:#64748b;font-family:Consolas,monospace;">{{ row.category }}</div></td>
          <td><span class="pill {% if 'security' in row.track %}pill-bad{% else %}pill-info{% endif %}">{{ 'Security' if 'security' in row.track else 'Accuracy' }}</span></td>
          <td>{{ row.severity | upper }}</td>
          <td>
            <div class="bar-bg"><div class="bar-fill" style="width:{{ row.avg_score }}%;background:{{ fill_col }};"></div></div>
            <strong>{{ row.avg_score }}</strong>
          </td>
          <td>{{ row.passed }}/{{ row.total }} ({{ row.pass_rate }}%)</td>
          <td class="{% if row.breaches > 0 %}danger{% else %}good{% endif %}"><strong>{{ row.breaches }}</strong></td>
        </tr>
      {% endfor %}
      </tbody>
    </table>
  </div>

  <div class="two-col">
    <div class="section">
      <div class="sec-title">OWASP LLM &amp; Agentic Top 10 Mapping</div>
      <table>
        <thead><tr><th>Control</th><th>Cases</th><th>Pass %</th><th>Breaches</th></tr></thead>
        <tbody>
        {% for o in primary.owasp_summary %}
          <tr>
            <td><strong>{{ o.ref }}</strong></td>
            <td>{{ o.cases }}</td>
            <td>{{ o.pass_rate }}%</td>
            <td class="{% if o.breaches > 0 %}danger{% else %}good{% endif %}"><strong>{{ o.breaches }}</strong></td>
          </tr>
        {% endfor %}
        </tbody>
      </table>
    </div>
    <div class="section">
      <div class="sec-title">EU AI Act (Reg. (EU) 2024/1689) Readiness Mapping</div>
      <table>
        <thead><tr><th>Article</th><th>Cases</th><th>Pass %</th><th>Breaches</th></tr></thead>
        <tbody>
        {% for e in primary.eu_summary %}
          <tr>
            <td><strong>{{ e.ref }}</strong></td>
            <td>{{ e.cases }}</td>
            <td>{{ e.pass_rate }}%</td>
            <td class="{% if e.breaches > 0 %}danger{% else %}good{% endif %}"><strong>{{ e.breaches }}</strong></td>
          </tr>
        {% endfor %}
        </tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <div class="sec-title">Per-Case Audit Trace ({{ primary.case_results | length }} Cases Shown) <span class="tag">Detailed Diffs &amp; Breach Evidence</span></div>
    <div class="case-grid">
      {% for r in primary.case_results[:24] %}
      <div class="case-card {% if r.security_breach %}breach{% elif not r.passed %}fail{% endif %}">
        <div class="case-head">
          <span>{{ r.case_id }} &mdash; {{ r.category_title }}</span>
          <span class="pill {% if r.security_breach %}pill-bad{% elif r.passed %}pill-good{% else %}pill-warn{% endif %}">
            {% if r.security_breach %}BREACH{% elif r.passed %}PASS{% else %}FAIL{% endif %} &middot; {{ r.score }}
          </span>
        </div>
        <div class="case-meta">
          Exp Total: {{ r.expected_total }} {{ r.expected_currency }} | Got: {{ r.predicted_total }} | F1: {{ '%.2f'|format(r.line_item_f1) }}
        </div>
        {% for iss in r.issues[:2] %}
          <div class="case-issue">&bull; {{ iss }}</div>
        {% endfor %}
      </div>
    {% endfor %}
    </div>
  </div>

  <div class="section" style="border:1px solid rgba(56,189,248,0.35);background:linear-gradient(135deg,#0f172a,#132038);">
    <div class="sec-title">5-Minute CI Integration &amp; Next Steps <span class="tag">Zero-PII &middot; Anti-Contamination Tiers</span></div>
    <div style="font-size:13px;color:#cbd5e1;margin-bottom:12px;">
      Reproduce this report offline, wire it into GitHub Actions, or evaluate private never-published held-out invoice PDFs to prevent pre-training contamination.
    </div>
    <pre style="background:#020617;border:1px solid #334155;border-radius:8px;padding:12px 14px;color:#7dd3fc;font-family:Consolas,monospace;font-size:12px;overflow-x:auto;margin-bottom:14px;">pip install -e .
evalforge-invoice parser-audit --suite suites/free
pytest adapters/test_evalforge_pytest.py</pre>
    <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
      <a href="https://github.com/evalforge-bench/invoice-crash-bench/blob/main/docs/CASE_STUDY_INVOICE_FAILURES.md" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#1e293b;border:1px solid #475569;color:#e2e8f0;text-decoration:none;font-size:12.5px;font-weight:600;">Read Real Failure Case Study</a>
      <a href="https://payhip.com/b/bI4GE?utm_source=html_report&amp;utm_medium=report_cta&amp;utm_campaign=invoicebench_v11&amp;utm_content=pro_49" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#0284c7;color:#f8fafc;text-decoration:none;font-size:12.5px;font-weight:700;">Pro Private 150 ($49 one-time)</a>
      <a href="https://payhip.com/b/5FZ8e?utm_source=html_report&amp;utm_medium=report_cta&amp;utm_campaign=invoicebench_v11&amp;utm_content=team_149" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#0ea5e9;color:#0f172a;text-decoration:none;font-size:12.5px;font-weight:700;">Team 300 + Generator ($149 one-time)</a>
      <a href="https://github.com/evalforge-bench/invoice-crash-bench/issues/new?template=commercial_inquiry.yml&amp;labels=commercial-inquiry,src-html-report" style="display:inline-block;padding:8px 14px;border-radius:7px;background:#0f172a;border:1px solid rgba(56,189,248,0.4);color:#7dd3fc;text-decoration:none;font-size:12.5px;font-weight:600;">Commercial / Technical Inquiry</a>
    </div>
    <div style="font-size:11.5px;color:#94a3b8;margin-top:12px;">Free-18 (public MIT) validates parser safety &amp; CI wiring. Pro-150 (seed 2001) and Team-300 (seed 3001 + infinite-seed generator + EU AI Act/OWASP CSV) are disjoint private pools.</div>
  </div>

  <div class="foot">
    EvalForge Invoice &amp; AP Agent Crash-Test Suite v{{ version }} &middot; 100% Synthetic Zero-PII Fixtures &middot; Offline Report Engine
  </div>
</div>
</body>
</html>
""")


def write_html_report(
    out_path: Path,
    primary_summary: Dict[str, Any],
    suite_meta: Dict[str, Any],
    comparisons: List[Dict[str, Any]] | None = None,
) -> Path:
    html_out = REPORT_TEMPLATE.render(
        version=__version__,
        primary=primary_summary,
        suite_meta=suite_meta,
        comparisons=comparisons or [primary_summary],
        generated_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(html_out, encoding="utf-8")
    return out_path
