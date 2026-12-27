"""Builds the owner's report "Which channel should we learn from?" (HTML, then PDF with Chromium). Numbers of the chart come from data/finalists.csv."""
import csv, html, sys
from pathlib import Path
D = Path(__file__).resolve().parent
R = {r['channel']: r for r in csv.DictReader(open(D / 'data/finalists.csv', encoding='utf8'))}
PICK, US = 'Shaft Alley', 'Great Lakes Files'
show = ['Big Old Boats', 'THE AFTERMATH', 'Atlas One', 'Shaft Alley', 'Top Economy 4K', 'Old Alignment', 'Drift Lapse', 'Seafloor Files', 'Great Lakes Files']
nice = {'THE AFTERMATH': 'The Aftermath'}
top = max(int(R[k]['middle']) for k in show)


def bars():
    o, y = [], 0
    for k in show:
        v = int(R[k]['middle']); w = 214 * v / top; c = 'var(--pick)' if k == PICK else 'var(--us)' if k == US else 'var(--rest)'
        b = 'font-weight:700' if k in (PICK, US) else ''
        o.append(f'<text x="112" y="{y + 13}" text-anchor="end" class="n" style="{b}">{html.escape(nice.get(k, k))}</text>'
                 f'<path d="M118 {y + 2} h{max(w - 4, 1):.1f} a4 4 0 0 1 4 4 v6 a4 4 0 0 1 -4 4 h-{max(w - 4, 1):.1f} z" fill="{c}"/>'
                 f'<text x="{118 + w + 6:.1f}" y="{y + 13}" class="v" style="{b}">{v:,}</text>')
        y += 23
    return f'<svg viewBox="0 0 386 {y}" width="100%" role="img" aria-label="Middle film by channel">{"".join(o)}</svg>'


body = (D / 'report-body.html').read_text(encoding='utf8').replace('{{BARS}}', bars())
css = '''
@page{size:148mm 210mm;margin:11mm 11mm 12mm}
:root{--ink:#191919;--soft:#5b5b5b;--line:#d9d9d9;--pick:#257de0;--us:#f47230;--rest:#b9bdc3;--tint:#eef4fc}
*{box-sizing:border-box}body{font:10.2pt/1.42 Inter,"Helvetica Neue",Arial,sans-serif;color:var(--ink);margin:0}
h1{font-size:20pt;line-height:1.15;margin:0 0 2mm;letter-spacing:-.01em}h2{font-size:12.6pt;margin:5mm 0 1.7mm;break-after:avoid}
p{margin:0 0 2.6mm}ul,ol{margin:0 0 2.8mm;padding-left:5mm}li{margin:0 0 1.1mm;break-inside:avoid}ol.plan{padding-left:8.5mm}a{color:#1a5fb4;text-decoration:none}
.sub{color:var(--soft);margin-bottom:5mm}.big{background:var(--tint);border-radius:3mm;padding:3.6mm 4.4mm;margin:0 0 4mm}.big p:last-child{margin:0}
table{width:100%;border-collapse:collapse;font-size:9pt;margin:0 0 3mm}th{text-align:left;font-weight:600;color:var(--soft);border-bottom:1.2px solid var(--ink);padding:1mm 1.4mm 1mm 0}
td{border-bottom:.6px solid var(--line);padding:1.25mm 1.4mm 1.25mm 0;vertical-align:top}td.r,th.r{text-align:right}tr{break-inside:avoid}
.n{font:9.4px Inter,Arial,sans-serif;fill:var(--ink)}.v{font:9.4px Inter,Arial,sans-serif;fill:var(--soft)}figure{margin:0 0 3mm;break-inside:avoid}figcaption{font-size:9pt;color:var(--soft);margin:0 0 2mm}
.small{font-size:9pt;color:var(--soft)}.keep{break-inside:avoid}
'''
out = Path(sys.argv[1]) if len(sys.argv) > 1 else D / 'report.html'
out.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Which channel should we learn from?</title><style>{css}</style><body>{body}</body></html>', encoding='utf8')
print(out)
