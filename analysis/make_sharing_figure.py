"""Generate assets/sharing.svg: why shared dither hurts SR but not SSR.

Top: one draw of a shared dither, showing each entry's error under the two
reconstructions. Bottom: RMS error of the sum, averaged over random positions,
for all four combinations (the values of Corollary 1).
"""
import numpy as np

W, H = 640, 330
INK, MUTED, FAINT, LINE, TEAL, WARM = '#252525', '#686e6b', '#8e9893', '#dfe5e2', '#236b60', '#b4603a'
Z = np.array([1.63, 5.16, 3.58, -3.57, -2.6, 4.86, -6.43, 4.18, 3.86,
              -0.42, -2.56, -2.88, -3.19, -0.71, 0.06, 0.7])
L = len(Z)
U = 0.32                      # one shared draw, chosen to be a typical one
o = []

def text(x, y, s, size=11, fill=MUTED, anchor='start', weight=None):
    w = f' font-weight="{weight}"' if weight else ''
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{w}>{s}</text>')

# ---- Top: per-entry errors for one shared draw -------------------------------
PW, PH, TOP = 268, 92, 44
q = np.round(Z + U)
panels = [('SR keeps the dither', q - Z, WARM, 26), ('SSR subtracts it', q - U - Z, TEAL, 346)]
for title, err, colour, x0 in panels:
    mid = TOP + PH / 2
    text(x0, TOP - 24, title, 12.5, INK, weight=600)
    for v, lab in [(0.5, '+½'), (0, '0'), (-0.5, '−½')]:
        y = mid - v * PH
        stroke = MUTED if v == 0 else LINE
        dash = '' if v == 0 else ' stroke-dasharray="2 3"'
        o.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0 + PW}" y2="{y:.1f}" stroke="{stroke}"{dash}/>')
        text(x0 - 6, y + 3.5, lab, 10, FAINT, 'end')
    slot = PW / L
    for i, v in enumerate(err):
        h = abs(v) * PH
        y = mid - h if v >= 0 else mid
        o.append(f'<rect x="{x0 + slot * i + slot * 0.18:.1f}" y="{y:.1f}" '
                 f'width="{slot * 0.64:.1f}" height="{max(h, 0.8):.1f}" fill="{colour}" opacity=".85"/>')
    avg = err.mean()
    ya = mid - avg * PH
    o.append(f'<line x1="{x0}" y1="{ya:.1f}" x2="{x0 + PW}" y2="{ya:.1f}" stroke="{colour}" stroke-width="1.5" stroke-dasharray="5 3"/>')
    text(x0 + PW, TOP - 24, f'average {avg:+.2f}', 11.5, colour, 'end', 600)
    text(x0, TOP + PH + 17, f'sum of the 16 errors: {err.sum():+.2f}', 11, INK)

# ---- Bottom: RMS of the sum, averaged over random positions ------------------
BY, BH, BX, BW = 202, 19, 150, 404
rms = {'SR, shared dither': np.sqrt(L / 12 + (L * L - L) / 12),
       'SR, elementwise': np.sqrt(L / 6),
       'SSR, elementwise': np.sqrt(L / 12),
       'SSR, shared dither': np.sqrt(L / 12)}
text(26, BY - 14, 'Typical error of the sum (RMS over random positions, all weights +1)', 12, INK, weight=600)
scale = BW / 5.2
for i, (name, v) in enumerate(rms.items()):
    y = BY + i * (BH + 9)
    colour = TEAL if name.startswith('SSR') else WARM
    text(BX - 10, y + BH - 5, name, 11, INK, 'end')
    o.append(f'<rect x="{BX}" y="{y}" width="{v * scale:.1f}" height="{BH}" fill="{colour}" opacity=".85"/>')
    text(BX + v * scale + 7, y + BH - 5, f'{v:.2f}', 11, colour, weight=600)
y_axis = BY + 4 * (BH + 9) - 5
o.append(f'<line x1="{BX}" y1="{BY - 4}" x2="{BX}" y2="{y_axis}" stroke="{MUTED}"/>')
for v in [1, 2, 3, 4]:
    x = BX + v * scale
    o.append(f'<line x1="{x:.1f}" y1="{BY - 4}" x2="{x:.1f}" y2="{y_axis}" stroke="{LINE}" stroke-dasharray="2 3"/>')
    text(x, y_axis + 14, str(v), 10, FAINT, 'middle')
text(BX - 10, y_axis + 14, '0', 10, FAINT, 'end')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
       f'font-family="Inter, -apple-system, sans-serif" role="img" aria-label="Top: for one shared dither draw, '
       f'almost every SR error has the same sign and they sum to +4.33, while SSR errors are mixed and sum to -0.79. '
       f'Bottom: the typical error of the sum is 4.62 for shared SR, 1.63 for elementwise SR, and 1.15 for SSR '
       f'with or without sharing.">\n' + '\n'.join(o) + '\n</svg>\n')
open('assets/sharing.svg', 'w').write(svg)
print('wrote assets/sharing.svg')
