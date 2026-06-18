#!/usr/bin/env python3
"""
Rebuild apple_feature_availability_europe.html from local data files.

Offline workflow (no network, no AI):
  1. Edit apple_feature_availability_europe_verified.csv  (matrix data)
  2. Edit apple_feature_availability_changelog.json     (release notes)
  3. Optionally edit CONFIG below (banner date, subtitle, exceptions)
  4. Run:  python3 build_html.py

Symbols in CSV: ✅ available  |  🔶 English required  |  ❌ not available
Convention: use ✅ (not 🔶) for United Kingdom and Ireland when English is supported.
"""

from __future__ import annotations

import csv
import html
import json
import sys
from datetime import date
from pathlib import Path

# --- edit these when publishing a new release ---
CONFIG = {
    "last_updated": "Monday 15 June 2026",
    "subtitle_platforms": "iOS/iPadOS 26 · macOS Tahoe · watchOS 26 · AirPods · AppleCare",
}

DIR = Path(__file__).resolve().parent
CSV_PATH = DIR / "apple_feature_availability_europe_verified.csv"
CHANGELOG_PATH = DIR / "apple_feature_availability_changelog.json"
HTML_PATH = DIR / "apple_feature_availability_europe.html"
PAGES_INDEX_PATH = DIR / "docs" / "index.html"

COUNTRIES = [
    "Germany", "Spain", "Italy", "France", "United Kingdom", "Denmark", "Norway",
    "Finland", "Netherlands", "Sweden", "Portugal", "Austria", "Switzerland",
    "Belgium", "Ireland",
]
COUNTRY_SHORT = {
    "Germany": "DE", "Spain": "ES", "Italy": "IT", "France": "FR",
    "United Kingdom": "UK", "Denmark": "DK", "Norway": "NO", "Finland": "FI",
    "Netherlands": "NL", "Sweden": "SE", "Portugal": "PT", "Austria": "AT",
    "Switzerland": "CH", "Belgium": "BE", "Ireland": "IE",
}
ENGLISH_NATIVE = {"United Kingdom", "Ireland"}
VALID_SYMBOLS = {"\u2705", "\U0001f536", "\u274c"}  # ✅ 🔶 ❌
YES, EN, NO = "\u2705", "\U0001f536", "\u274c"

EXCEPTIONS = [
    "<strong>\U0001f536</strong> means the feature works in English (or a supported English variant) but not in the country's primary local language. <strong>United Kingdom and Ireland</strong> show \u2705 instead, as English is the native language.",
    "<strong>Consumer law (EU):</strong> A statutory 2-year warranty applies in EU markets in addition to Apple's limited warranty and AppleCare+.",
    "<strong>AppleCare+ vs warranty:</strong> AppleCare+ covers accidental damage; the included limited warranty covers defects present at delivery. See the note under AppleCare for detail.",
    "<strong>UK territories:</strong> Channel Islands and Isle of Man are excluded from some AppleCare coverage.",
    "<strong>Vision Pro</strong> is only sold in <strong>Germany, France, and the United Kingdom</strong> among managed European markets (see Hardware).",
    "<strong>Apple Intelligence (iOS/iPadOS &amp; macOS):</strong> Most features follow Apple's per-language availability lists. <strong>\U0001f536</strong> means the feature works in English but not the local language (e.g. Finland for many features where Finnish is not yet supported). <strong>Photos: Clean Up</strong> is available worldwide (China mainland excepted). <strong>ChatGPT Integration</strong> follows the same language availability as Writing Tools.",
    "<strong>EU Digital Markets Act — scope varies by feature:</strong> <strong>Siri AI</strong> and <strong>iPhone Mirroring</strong> are delayed in the <strong>27 EU member states</strong> only; the <strong>United Kingdom, Norway, and Switzerland</strong> are unaffected. <strong>Tap to Share</strong> and <strong>NameDrop/AirDrop restrictions</strong> apply to the wider <strong>EEA</strong> (EU + Norway, Iceland, Liechtenstein); Switzerland and the UK are outside the EEA. <strong>Alternative app marketplaces</strong> and <strong>default app choice</strong> menus are EU-only requirements — not available in the UK, Norway, or Switzerland.",
    "<strong>AirPods Hearing Health</strong> (regulated): Hearing Test and Hearing Aid require local regulatory approval — see <a href='https://www.apple.com/airpods-pro/feature-availability/'>Apple Hearing Health availability</a>. Hearing Test is unavailable in Belgium; Hearing Aid is unavailable in Spain, France, and Belgium. Hearing Protection on AirPods Pro 2 is US-only; Pro 3 protection is available in all managed markets.",
    "<strong>Communication Safety</strong> (iOS Messages &amp; watchOS) is available in Germany, Spain, Italy, France, United Kingdom, Netherlands, Sweden, and Belgium — not in Denmark, Norway, Finland, Portugal, Austria, Switzerland, or Ireland.",
    "<strong>Apple Gift Card</strong> is available in all managed markets (digital and physical via apple.com). Cards are <strong>region-locked</strong> — they can only be redeemed on an Apple Account registered in the same country where the card was purchased.",
    "<strong>AppleCare+ Theft &amp; Loss</strong> is not available in Portugal or Belgium.",
    "<strong>Apple One Premier</strong> and <strong>Apple News+</strong> are UK-only among managed markets.",
    "<strong>Fitness+</strong> is not available in Denmark.",
    "<strong>Messages via satellite</strong> is not available in any managed European market (US, Canada, Japan, and Mexico only).",
]

APPLECARE_CALLOUT = """
<div class='section-callout'>
<p><strong>AppleCare &amp; consumer law</strong></p>
<ul>
<li>EU consumers have a <strong>statutory 2-year warranty</strong> on many goods. This is a legal right separate from Apple's limited warranty and AppleCare+.</li>
<li><strong>AppleCare+</strong> covers accidental damage (subject to fees). The <strong>included limited warranty</strong> covers manufacturing defects present at delivery.</li>
<li><strong>Channel Islands &amp; Isle of Man</strong> are excluded from some UK AppleCare coverage.</li>
</ul>
</div>"""

FILTER_JS = r"""
(function(){
  const CODES = ["DE","ES","IT","FR","UK","DK","NO","FI","NL","SE","PT","AT","CH","BE","IE"];
  const boxRoot = document.getElementById('country-checkboxes');
  const gapsOnly = document.getElementById('gaps-only');
  const stat = document.getElementById('filter-stat');
  const note = document.getElementById('filter-note');
  const selectAllBtn = document.getElementById('country-select-all');
  const clearBtn = document.getElementById('country-clear');
  const inputs = [...boxRoot.querySelectorAll('input[type=checkbox]')];

  function selectedCodes(){
    return inputs.filter(i => i.checked).map(i => i.value);
  }

  function setSelected(codes){
    const set = new Set(codes);
    inputs.forEach(i => { i.checked = set.has(i.value); });
  }

  function tagTables(){
    document.querySelectorAll('table').forEach(table => {
      const headers = [...table.querySelectorAll('thead th')];
      headers.forEach((th, i) => {
        if (i === 0) return;
        const code = th.textContent.trim();
        th.classList.add('country-col', 'col-' + code);
        table.querySelectorAll('tbody tr').forEach(tr => {
          const td = tr.children[i];
          if (td) td.classList.add('country-col', 'col-' + code);
        });
      });
    });
  }

  function cellGap(td){
    const val = (td.getAttribute('title') || td.textContent || '').trim();
    return {
      val,
      isGap: val === '\u274c' || val === '\U0001f536',
      unavailable: val === '\u274c',
    };
  }

  function applyFilter(){
    const codes = selectedCodes();
    document.body.classList.remove('country-filter-active', ...CODES.map(c => 'filter-' + c));
    document.querySelectorAll('tbody tr').forEach(tr => tr.classList.remove('row-hidden'));

    if (!codes.length) {
      stat.textContent = '';
      note.textContent = '';
      return;
    }

    codes.forEach(c => document.body.classList.add('country-filter-active', 'filter-' + c));

    let visible = 0, gapRows = 0, unavailable = 0, english = 0;
    document.querySelectorAll('tbody tr').forEach(tr => {
      let rowGap = false, rowUnavailable = 0, rowEnglish = 0;
      codes.forEach(code => {
        const td = tr.querySelector('.col-' + code);
        if (!td) return;
        const { isGap, unavailable: u } = cellGap(td);
        if (isGap) {
          rowGap = true;
          if (u) rowUnavailable++;
          else rowEnglish++;
        }
      });
      if (rowGap) {
        gapRows++;
        unavailable += rowUnavailable;
        english += rowEnglish;
      }
      if (gapsOnly.checked && !rowGap) {
        tr.classList.add('row-hidden');
      } else {
        visible++;
      }
    });

    const label = codes.length === 1 ? codes[0] : `${codes.length} countries (${codes.join(', ')})`;
    stat.textContent = gapsOnly.checked
      ? `${visible} features with gaps for ${label}`
      : `${visible} features shown for ${label}`;
    note.textContent = gapsOnly.checked
      ? `(${unavailable} unavailable, ${english} English required across selection)`
      : `(${gapRows} features with gaps across selection)`;
  }

  function persist(){
    sessionStorage.setItem('apple-matrix-countries', JSON.stringify(selectedCodes()));
  }

  const style = document.createElement('style');
  style.textContent = CODES.map(c => `body.country-filter-active.filter-${c} table .col-${c}{display:table-cell}`).join('');
  style.textContent += 'tr.row-hidden{display:none}';
  document.head.appendChild(style);

  tagTables();

  let saved = [];
  try {
    const raw = sessionStorage.getItem('apple-matrix-countries');
    if (raw) saved = JSON.parse(raw).filter(c => CODES.includes(c));
  } catch (_) {}
  if (!saved.length) {
    const legacy = sessionStorage.getItem('apple-matrix-country');
    if (legacy && CODES.includes(legacy)) saved = [legacy];
  }
  if (saved.length) setSelected(saved);
  if (sessionStorage.getItem('apple-matrix-gaps') === '1') gapsOnly.checked = true;

  inputs.forEach(i => i.addEventListener('change', () => { persist(); applyFilter(); }));
  gapsOnly.addEventListener('change', () => {
    sessionStorage.setItem('apple-matrix-gaps', gapsOnly.checked ? '1' : '0');
    applyFilter();
  });
  selectAllBtn.addEventListener('click', () => { setSelected(CODES); persist(); applyFilter(); });
  clearBtn.addEventListener('click', () => { setSelected([]); persist(); applyFilter(); });
  applyFilter();
})();
"""


def load_rows() -> list[dict]:
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise SystemExit(f"No rows in {CSV_PATH}")

    required = ["Platform", "Category", "Feature", *COUNTRIES]
    for key in required:
        if key not in rows[0]:
            raise SystemExit(f"CSV missing column: {key}")

    fixes = 0
    for r in rows:
        for country in COUNTRIES:
            val = (r.get(country) or "").strip()
            if country in ENGLISH_NATIVE and val == EN:
                r[country] = YES
                fixes += 1
            elif val and val not in VALID_SYMBOLS:
                raise SystemExit(
                    f"Invalid symbol '{val}' in row '{r['Feature']}' / {country}. "
                    "Use \u2705, \U0001f536, or \u274c only."
                )
    if fixes:
        print(f"Note: auto-corrected {fixes} UK/IE \U0001f536 cells to \u2705")

    return rows


def cell_class(symbol: str) -> str:
    if symbol == YES:
        return "yes"
    if symbol == EN:
        return "en"
    return "no"


def build_sections(rows: list[dict]) -> str:
    order: list[tuple[str, str]] = []
    for r in rows:
        key = (r["Platform"], r["Category"])
        if key not in order:
            order.append(key)

    parts: list[str] = []
    for platform, category in order:
        items = [r for r in rows if r["Platform"] == platform and r["Category"] == category]
        body = []
        for r in items:
            cells = "".join(
                f'<td class="{cell_class(r[c])}" title="{html.escape(r[c])}">{html.escape(r[c])}</td>'
                for c in COUNTRIES
            )
            body.append(f"<tr><td class='feature'>{html.escape(r['Feature'])}</td>{cells}</tr>")

        hdr = "".join(f"<th>{COUNTRY_SHORT[c]}</th>" for c in COUNTRIES)
        block = (
            f"<details class='category' open><summary>"
            f"<span class='platform'>{html.escape(platform)}</span> "
            f"{html.escape(category)} <span class='count'>({len(items)})</span></summary>"
            f"<div class='table-wrap'><table><thead><tr><th>Feature</th>{hdr}</tr></thead>"
            f"<tbody>{''.join(body)}</tbody></table></div>"
        )
        if platform == "Services" and category == "AppleCare":
            block += APPLECARE_CALLOUT
        block += "</details>"
        parts.append(block)

    return "\n".join(parts)


def build_country_checkboxes() -> str:
    chips = []
    for c in COUNTRIES:
        code = COUNTRY_SHORT[c]
        chips.append(
            f"<label class='country-chip' title='{html.escape(c)}'>"
            f"<input type='checkbox' value='{code}'> {code}</label>"
        )
    return "".join(chips)


def build_changelog() -> str:
    with CHANGELOG_PATH.open(encoding="utf-8") as f:
        data = json.load(f)
    entries = data.get("entries", [])
    if not entries:
        return ""

    parts = []
    for i, entry in enumerate(entries):
        items = "".join(f"<li>{html.escape(item)}</li>" for item in entry.get("items", []))
        open_attr = " open" if i == 0 else ""
        parts.append(
            f"<details class='changelog-entry'{open_attr}>"
            f"<summary><span class='changelog-date'>{html.escape(entry['date'])}</span> "
            f"{html.escape(entry['title'])}</summary><ul>{items}</ul></details>"
        )
    return "".join(parts)


def build_exceptions() -> str:
    items = "".join(f"<li>{item}</li>" for item in EXCEPTIONS)
    return f"""
<div class='exceptions'>
<h2>Exceptions &amp; clarifications</h2>
<p>These are ongoing caveats when reading the matrix — not a record of edits.</p>
<ul>{items}</ul>
</div>"""


def build_page(rows: list[dict]) -> str:
    generated = date.today().isoformat()
    sections = build_sections(rows)
    changelog = build_changelog()
    exceptions = build_exceptions()
    country_checkboxes = build_country_checkboxes()

    return f"""<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Apple Feature Availability — Europe</title>
<style>
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#f5f5f7;margin:0;padding:2rem;color:#1d1d1f}}
.container{{max-width:1400px;margin:0 auto}}h1{{margin:0 0 .5rem;font-size:2rem}}.subtitle{{color:#6e6e73;margin-bottom:1rem}}
.update-banner{{background:linear-gradient(90deg,#174ea6 0%,#0071e3 100%);color:#fff;padding:.75rem 1.25rem;border-radius:10px;margin-bottom:1.25rem;font-size:.9375rem;font-weight:500;display:flex;align-items:center;gap:.6rem;box-shadow:0 2px 8px rgba(0,113,227,.18)}}
.update-banner::before{{content:"";width:8px;height:8px;background:#7ec8ff;border-radius:50%;flex-shrink:0}}
.legend{{display:flex;flex-wrap:wrap;gap:1rem;margin-bottom:1rem;font-size:.875rem}}
.legend-note{{color:#6e6e73;font-style:italic}}
button{{margin:0 .5rem 1rem 0;padding:.45rem 1rem;border-radius:999px;border:1px solid #d2d2d7;background:#fff;cursor:pointer}}
details.category{{background:#fff;border:1px solid #d2d2d7;border-radius:12px;margin-bottom:.75rem;overflow:hidden;padding:0 1rem}}
summary{{cursor:pointer;padding:1rem 0;font-weight:600;list-style:none;display:flex;gap:.5rem;align-items:center;flex-wrap:wrap}}
.platform{{background:#eef3ff;color:#174ea6;padding:.15rem .5rem;border-radius:6px;font-size:.75rem}}
.count{{color:#6e6e73;font-weight:400;font-size:.875rem;margin-left:auto}}
.table-wrap{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:13px}}
th,td{{padding:.5rem;border-bottom:1px solid #eee;text-align:center;white-space:nowrap}}
td.feature{{text-align:left;min-width:280px;position:sticky;left:0;background:#fff;white-space:normal}}
.yes{{color:#1a7f37}}.en{{color:#b45309}}.no{{color:#cf2d2d}}
.exceptions,.changelog{{margin-top:2rem;background:#fff;border:1px solid #d2d2d7;border-radius:12px;padding:1.25rem;font-size:.875rem;color:#6e6e73}}
.exceptions h2,.changelog h2{{margin:0 0 .75rem;font-size:1.05rem;color:#1d1d1f}}
.exceptions ul,.changelog ul{{margin:.5rem 0 0 1rem;padding:0}}
.exceptions li,.changelog li{{margin-bottom:.35rem}}
.changelog-entry{{border-top:1px solid #eee;padding-top:.75rem;margin-top:.75rem}}
.changelog-entry:first-of-type{{border-top:none;padding-top:0;margin-top:0}}
.changelog-entry summary{{cursor:pointer;font-weight:600;color:#1d1d1f;list-style:none}}
.changelog-date{{color:#174ea6;margin-right:.35rem}}
.changelog code{{font-size:.8rem;background:#f5f5f7;padding:.1rem .35rem;border-radius:4px}}
.controls{{display:flex;flex-wrap:wrap;align-items:center;gap:.75rem 1.25rem;margin-bottom:1rem;padding:1rem 1.25rem;background:#fff;border:1px solid #d2d2d7;border-radius:12px}}
.controls label{{font-size:.875rem;font-weight:600;color:#1d1d1f}}
.controls .filter-note{{font-size:.8125rem;color:#6e6e73}}
.controls .filter-stat{{font-size:.8125rem;color:#174ea6;font-weight:500}}
.controls label.checkbox{{font-weight:500;display:flex;align-items:center;gap:.4rem}}
.controls input[type=checkbox]{{accent-color:#0071e3}}
.country-filter-group{{flex:1 1 100%;display:flex;flex-direction:column;gap:.5rem}}
.country-filter-header{{display:flex;align-items:center;justify-content:space-between;gap:.75rem;flex-wrap:wrap}}
.country-filter-actions{{display:flex;gap:.35rem}}
.country-filter-actions button{{margin:0;padding:.3rem .65rem;font-size:.75rem;border-radius:6px}}
.country-checkboxes{{display:flex;flex-wrap:wrap;gap:.35rem}}
.country-chip{{display:inline-flex;align-items:center;gap:.25rem;padding:.3rem .55rem;border:1px solid #d2d2d7;border-radius:999px;background:#f5f5f7;font-size:.8125rem;font-weight:500;color:#1d1d1f;cursor:pointer;user-select:none}}
.country-chip:has(input:checked){{background:#eef3ff;border-color:#a8c4f5;color:#174ea6}}
.country-chip input{{margin:0;accent-color:#0071e3}}
body.country-filter-active table .country-col{{display:none}}
.section-callout{{margin:.75rem 0 1rem;padding:.9rem 1rem;background:#f9f9fb;border:1px solid #e8e8ed;border-radius:10px;font-size:.8125rem;color:#6e6e73}}
.section-callout strong{{color:#1d1d1f}}
.section-callout ul{{margin:.4rem 0 0 1rem;padding:0}}
.section-callout li{{margin-bottom:.25rem}}
</style></head><body><div class='container'>
<div class='update-banner'>Last updated: {html.escape(CONFIG['last_updated'])}</div>
<h1>Apple Feature Availability — Europe</h1>
<p class='subtitle'>{html.escape(CONFIG['subtitle_platforms'])} · Generated {generated}</p>
<div class='legend'><span>\u2705 Native / available</span><span>\U0001f536 English required (not local language)</span><span>\u274c Not available</span><span class='legend-note'>UK &amp; IE show \u2705 when English is supported</span></div>
<div class='controls'>
<div class='country-filter-group'>
<div class='country-filter-header'>
<label>Filter by country <span class='filter-note'>(none selected = all)</span></label>
<div class='country-filter-actions'>
<button type='button' id='country-select-all'>Select all</button>
<button type='button' id='country-clear'>Clear</button>
</div>
</div>
<div class='country-checkboxes' id='country-checkboxes'>{country_checkboxes}</div>
</div>
<label class='checkbox'><input type='checkbox' id='gaps-only'> Show gaps only (\u274c / \U0001f536)</label>
<span class='filter-stat' id='filter-stat'></span>
<span class='filter-note' id='filter-note'></span>
</div>
<button onclick="document.querySelectorAll('details.category').forEach(d=>d.open=true)">Expand all</button>
<button onclick="document.querySelectorAll('details.category').forEach(d=>d.open=false)">Collapse all</button>
{sections}
{exceptions}
<div class='changelog'>
<h2>Changes by release</h2>
<p>Update after each Apple software or hardware release. Edit <code>apple_feature_availability_changelog.json</code>, then run <code>python3 build_html.py</code>.</p>
{changelog}
</div></div>
<script>{FILTER_JS}</script>
</body></html>"""


def main() -> int:
    for path in (CSV_PATH, CHANGELOG_PATH):
        if not path.exists():
            print(f"Missing required file: {path}", file=sys.stderr)
            return 1

    rows = load_rows()
    page = build_page(rows)
    HTML_PATH.write_text(page, encoding="utf-8")
    PAGES_INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    PAGES_INDEX_PATH.write_text(page, encoding="utf-8")
    (PAGES_INDEX_PATH.parent / ".nojekyll").touch()
    print(f"Wrote {HTML_PATH.name} ({len(rows)} features, {HTML_PATH.stat().st_size:,} bytes)")
    print(f"Wrote {PAGES_INDEX_PATH} for GitHub Pages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
