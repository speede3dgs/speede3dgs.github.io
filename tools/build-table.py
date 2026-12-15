#!/usr/bin/env python3
"""MonoDyGauBench table (Table 2, the paper's tables/monodygaubench.tex) -> HTML for index.html.

Usage: python3 tools/build-table.py [PAPER_DIR] > table.html

The citation numbers are the ones the paper's table printed (its earlier image on this page).
Asserts that every number in the tex appears, in order, in the output."""
import re, sys
from pathlib import Path
PAPER = Path(sys.argv[1] if len(sys.argv) > 1 else '/Users/allentu/efs/allentu/CVPR_Workshop/SpeeDe3DGS_with_Appendix')
tex = (PAPER / 'tables/monodygaubench.tex').read_text()
CITE = {'katsumata2023efficient': 20, 'li2023spacetime': 24, 'yang2023ICLR4dgs': 52, 'Wu2024CVPR4dgs': 47, 'yang2023deformable3dgs': 51}
body = tex.split(r'\midrule', 1)[1].split(r'\bottomrule')[0]
groups = [g for g in body.split(r'\midrule')]
def cell(c):
    c = c.strip(); cls = []
    for macro, k in (('metrictablebest', 'is-best'), ('metrictablesecond', 'is-second'), ('metrictableslow', 'is-slow'), ('metrictableneural', None)):
        m = re.fullmatch(r'\\' + macro + r'\{(.*)\}', c)
        if m:
            c = m.group(1).strip()
            if k: cls.append(k)
    bold = False
    m = re.fullmatch(r'\\textbf\{(.*)\}', c)
    if m: c, bold = m.group(1), True
    c = c.replace(r'$\times$', '×')
    assert '\\' not in c and '$' not in c, c
    html = f'<strong>{c}</strong>' if bold else c
    return f'<td class="{" ".join(cls)}">{html}</td>' if cls else f'<td>{html}</td>', c
out = ['<div class="mdg-table-scroll" role="region" aria-label="Table 2: results on MonoDyGauBench" tabindex="0">',
       '<table class="mdg-table">',
       '<thead><tr><th scope="col">Method</th><th scope="col">PSNR&nbsp;<span class="mdg-arrow">↑</span></th><th scope="col">SSIM&nbsp;<span class="mdg-arrow">↑</span></th>'
       '<th scope="col">MS-SSIM&nbsp;<span class="mdg-arrow">↑</span></th><th scope="col">LPIPS&nbsp;<span class="mdg-arrow">↓</span></th>'
       '<th scope="col">FPS&nbsp;<span class="mdg-arrow">↑</span></th><th scope="col">Train Time (s)&nbsp;<span class="mdg-arrow">↓</span></th></tr></thead>']
texnums, gi = [], 0
for g in groups:
    rows = [r for r in g.split(r'\\') if r.strip()]
    out.append('<tbody>')
    for r in rows:
        parts = r.split('&')
        name = parts[0].strip()
        m = re.search(r'~\\cite\{([^}]*)\}', name)
        cite = f' <span class="mdg-cite">[{CITE[m.group(1)]}]</span>' if m else ''
        name = re.sub(r'~\\cite\{[^}]*\}', '', name).strip()
        tds = []
        for c in parts[1:]:
            h, plain = cell(c); tds.append(h); texnums += re.findall(r'\d+\.\d+\*?', plain)
        out.append(f'<tr><th scope="row">{name}{cite}</th>{"".join(tds)}</tr>')
    out.append('</tbody>')
out.append('</table>\n</div>')
html = '\n'.join(out)
got = re.findall(r'\d+\.\d+\*?', re.sub(r'<[^>]+>', ' ', html))
assert got == texnums, (len(got), len(texnums))
print(html)
print(f'<!-- {len(got)} numbers, all from the tex -->', file=sys.stderr)
