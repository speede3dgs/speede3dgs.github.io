#!/usr/bin/env python3
"""MonoDyGauBench table (Table 2, the paper's tables/monodygaubench.tex) -> HTML for index.html.

Usage: python3 tools/build-table.py [PAPER_DIR] [--write | --check]
  (no flag: print the table; --write: replace it in index.html; --check: fail if index.html is stale)

The citation numbers are the paper's reference numbers as it renders them (arXiv 2506.07917v4, and the
same from compiling PAPER_DIR; the earlier table image on this page had older ones). Each number in a
marker links to the cited work's project page (EffGS has none we could confirm, so its arXiv abstract),
opening in a new tab; the method name stays plain. Fails on a cited key with no number or URL.
Asserts that every number in the tex appears, in order, in the output."""
import re, sys
from pathlib import Path
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
PAPER = Path(ARGS[0] if ARGS else '/Users/allentu/efs/allentu/CVPR_Workshop/SpeeDe3DGS_with_Appendix')
tex = (PAPER / 'tables/monodygaubench.tex').read_text()
CITE = {'katsumata2023efficient': 19, 'li2023spacetime': 24, 'yang2023ICLR4dgs': 54, 'Wu2024CVPR4dgs': 49, 'yang2023deformable3dgs': 53}
URL = {
    'katsumata2023efficient': 'https://arxiv.org/abs/2311.12897',
    'li2023spacetime': 'https://oppo-us-research.github.io/SpacetimeGaussians-website/',
    'yang2023ICLR4dgs': 'https://fudan-zvg.github.io/4d-gaussian-splatting/',
    'Wu2024CVPR4dgs': 'https://guanjunwu.github.io/4dgs/index.html',
    'yang2023deformable3dgs': 'https://ingra14m.github.io/Deformable-Gaussians/',
}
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
        cite = ''
        if m:
            keys = [k.strip() for k in m.group(1).split(',')]
            missing = [k for k in keys if k not in CITE or k not in URL]
            assert not missing, f'cited key without a number or URL: {missing}'
            links = ', '.join(f'<a href="{URL[k]}" target="_blank" rel="noopener noreferrer">{CITE[k]}</a>' for k in keys)
            cite = f' <span class="mdg-cite">[{links}]</span>'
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
print(f'<!-- {len(got)} numbers, all from the tex -->', file=sys.stderr)
if '--write' not in sys.argv and '--check' not in sys.argv:
    print(html)
    sys.exit()
page = Path(__file__).resolve().parent.parent / 'index.html'
text = page.read_text()
m = re.search(r'^( *)<div class="mdg-table-scroll".*?</table>\n *</div>\n', text, re.S | re.M)
assert m, 'table block not found in index.html'
block = ''.join(m.group(1) + line + '\n' for line in html.split('\n'))
new = text[:m.start()] + block + text[m.end():]
if '--check' in sys.argv:
    sys.exit('index.html is stale' if new != text else 0)
if new != text:
    page.write_text(new)
    print('updated index.html', file=sys.stderr)
