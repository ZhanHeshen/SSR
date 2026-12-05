"""Generate assets/opening.svg: where the error of each rounding rule lands.

One value x sits a fraction r = 0.3 of a step above a grid point. The figure
shows the reconstruction error of the three rules as a distribution over the
dither, in units of the step Delta.
"""
R = 0.3
W, H = 660, 276
INK, MUTED, FAINT, LINE = '#252525', '#686e6b', '#8e9893', '#dfe5e2'
GREY, WARM, TEAL = '#8a9490', '#b4603a', '#236b60'
X0, PW, TOP, ROW = 190, 396, 76, 64          # plot geometry
o = []

def text(x, y, s, size=11, fill=MUTED, anchor='start', weight=None, style=None):
    a = f' font-weight="{weight}"' if weight else ''
    a += f' font-style="{style}"' if style else ''
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{a}>{s}</text>')

sx = lambda v: X0 + (v + 1) / 2 * PW          # error axis runs from -1 to +1

# Shared axis ticks at the top.
for v in [-1, -0.5, 0, 0.5, 1]:
    lab = {0: '0', 1: '+Δ', -1: '−Δ', 0.5: '+Δ/2', -0.5: '−Δ/2'}[v]
    text(sx(v), TOP - 22, lab, 10, FAINT, 'middle')
text(X0 + PW / 2, TOP - 44, 'where the reconstruction error lands', 11.5, INK, 'middle', 600)

rows = [
    ('Nearest', GREY, 'always the same error', '0.30 Δ',
     [(-R, 1.0)], None),
    ('Stochastic (SR)', WARM, 'can be most of a step off', '0.46 Δ',
     [(-R, 1 - R), (1 - R, R)], None),
    ('Subtractive (SSR)', TEAL, 'never more than half a step', '0.29 Δ',
     [], (-0.5, 0.5)),
]
for i, (name, colour, note, rms, spikes, band) in enumerate(rows):
    y = TOP + i * ROW
    o.append(f'<line x1="{X0}" y1="{y}" x2="{X0 + PW}" y2="{y}" stroke="{LINE}"/>')
    o.append(f'<line x1="{sx(0):.1f}" y1="{y - 36}" x2="{sx(0):.1f}" y2="{y + 5}" '
             f'stroke="{FAINT}" stroke-dasharray="2 3"/>')
    text(X0 - 16, y - 13, name, 12.5, INK, 'end', 600)
    text(X0 - 16, y + 3, note, 10.5, MUTED, 'end')
    if band:
        x1, x2 = sx(band[0]), sx(band[1])
        o.append(f'<rect x="{x1:.1f}" y="{y - 20}" width="{x2 - x1:.1f}" height="20" '
                 f'fill="{colour}" opacity=".3"/>')
        o.append(f'<rect x="{x1:.1f}" y="{y - 20}" width="{x2 - x1:.1f}" height="20" '
                 f'fill="none" stroke="{colour}" stroke-width="1.5"/>')
        text((x1 + x2) / 2, y - 26, 'any value in this range, equally likely', 9.5, colour, 'middle')
    for v, p in spikes:
        h = 9 + 23 * p
        o.append(f'<rect x="{sx(v) - 5:.1f}" y="{y - h:.1f}" width="10" height="{h:.1f}" fill="{colour}"/>')
        text(sx(v) + 9, y - 3, f'{int(round(p * 100))}%', 9.5, colour, 'start', 600)
    text(X0 + PW + 14, y - 6, rms, 12, colour, 'start', 600)
text(X0 + PW + 14, TOP - 22, 'typical error', 10, FAINT)

y = TOP + 2 * ROW + 34
text(X0 - 16, y, 'x', 12, INK, 'end', 600, 'italic')
text(X0 - 8, y, 'sits 0.3 of a step above a grid point; Δ is one step of the grid.', 11, MUTED)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
       'font-family="Inter, -apple-system, sans-serif" role="img" '
       'aria-label="Nearest rounding always makes the same error of 0.3 of a step. Stochastic rounding is right '
       'on average but lands 0.7 of a step away 30% of the time, for a typical error of 0.46 steps. Subtractive '
       'stochastic rounding is right on average and its error is spread evenly over half a step either way, for '
       'a typical error of 0.29 steps.">\n' + '\n'.join(o) + '\n</svg>\n')
open('assets/opening.svg', 'w').write(svg)
print('wrote assets/opening.svg')
