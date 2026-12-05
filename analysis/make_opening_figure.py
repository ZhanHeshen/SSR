"""Generate assets/opening.svg: one value, three ways to round it.

A worked draw on the number line: x = 0.35 lies between grid points 0 and 1,
and the dither drawn this time is u = +0.40. The numbers are chosen so that no
two quantities in the figure share a value.
"""
X, U = 0.35, 0.40
SHIFT = round(X + U, 2)            # 0.75
CODE = 1
BACK = round(CODE - U, 2)          # 0.60

W, H = 646, 452
INK, MUTED, FAINT, LINE = '#252525', '#686e6b', '#8e9893', '#dfe5e2'
GREY, WARM, TEAL, BLUE = '#8a9490', '#b4603a', '#236b60', '#3f6ea8'
L, R = 190, 492
TOP, ROW = 96, 112
o = []
sx = lambda v: L + v * (R - L)

def text(x, y, s, size=11, fill=MUTED, anchor='start', weight=None):
    a = f' font-weight="{weight}"' if weight else ''
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"{a}>{s}</text>')

for c in (GREY, WARM, TEAL):
    o.append(f'<marker id="h{c[1:]}" viewBox="0 0 8 8" refX="6.5" refY="4" markerWidth="5" '
             f'markerHeight="5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{c}"/></marker>')

def arc(x1, x2, y, colour, label, depth=56):
    """Rounding: a solid arc above the line."""
    o.append(f'<path d="M {sx(x1):.1f} {y - 7} Q {(sx(x1) + sx(x2)) / 2:.1f} {y - depth:.1f} '
             f'{sx(x2):.1f} {y - 9}" fill="none" stroke="{colour}" stroke-width="1.6" marker-end="url(#h{colour[1:]})"/>')
    text((sx(x1) + sx(x2)) / 2, y - depth + 8, label, 10.5, colour, 'middle', 600)

def shift(x1, x2, y, colour, label, depth=48):
    """Dither: a dashed arc below the line."""
    o.append(f'<path d="M {sx(x1):.1f} {y + 8} Q {(sx(x1) + sx(x2)) / 2:.1f} {y + depth:.1f} '
             f'{sx(x2):.1f} {y + 10}" fill="none" stroke="{colour}" stroke-width="1.5" '
             f'stroke-dasharray="4 3" marker-end="url(#h{colour[1:]})"/>')
    text((sx(x1) + sx(x2)) / 2, y + depth + 10, label, 10.5, colour, 'middle')

text(L - 16, 36, 'The draw', 12, INK, 'end', 600)
text(L - 8, 36, f'x = {X} sits between the grid points 0 and 1.', 11.5, MUTED)
text(L - 8, 54, f'SR and SSR add a random dither before rounding; its value here is u = +{U}.', 11.5, MUTED)

rows = [
    ('Nearest', GREY, 'no dither', False, 0.0, 'same answer every time'),
    ('Stochastic (SR)', WARM, 'dither, then round', True, float(CODE), 'unbiased, but far off'),
    ('Subtractive (SSR)', TEAL, 'dither, round, subtract', 'both', BACK, 'unbiased, and close'),
]
for i, (name, colour, note, mode, read, tag) in enumerate(rows):
    y = TOP + i * ROW
    o.append(f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{LINE}" stroke-width="1.5"/>')
    for v in (0, 1):
        o.append(f'<line x1="{sx(v):.1f}" y1="{y - 6}" x2="{sx(v):.1f}" y2="{y + 6}" stroke="{FAINT}"/>')
        text(sx(v), y + 20, str(v), 10, FAINT, 'middle')
    text(L - 16, y - 6, name, 12.5, INK, 'end', 600)
    text(L - 16, y + 10, note, 10.5, MUTED, 'end')

    o.append(f'<circle cx="{sx(X):.1f}" cy="{y}" r="4" fill="{BLUE}"/>')
    text(sx(X), y - 14, f'x = {X}', 10.5, BLUE, 'middle', 600)
    if mode:
        shift(X, SHIFT, y, WARM, f'+ u = +{U}')
        o.append(f'<rect x="{sx(SHIFT) - 4:.1f}" y="{y - 4}" width="8" height="8" fill="{WARM}"/>')
        text(sx(SHIFT), y - 14, f'{SHIFT}', 10.5, WARM, 'middle')
        arc(SHIFT, CODE, y, colour if mode != 'both' else WARM, 'round')
    else:
        arc(X, 0, y, colour, 'round', 34)
    if mode == 'both':
        o.append(f'<circle cx="{sx(CODE):.1f}" cy="{y}" r="4" fill="white" stroke="{WARM}" stroke-width="1.5"/>')
        shift(CODE, BACK, y, TEAL, f'− u = −{U}', 68)
        o.append(f'<circle cx="{sx(BACK):.1f}" cy="{y}" r="5.5" fill="{TEAL}"/>')
    else:
        o.append(f'<circle cx="{sx(read):.1f}" cy="{y}" r="5.5" fill="{colour}"/>')

    text(R + 22, y - 5, f'reconstructs {read:.2f}', 12, colour, 'start', 600)
    text(R + 22, y + 11, tag, 10.5, MUTED)

y = TOP + 2 * ROW + 96
text(L - 16, y, 'On this draw', 12, INK, 'end', 600)
text(L - 8, y, 'nearest happens to land closest. Over many draws it loses anyway, because', 11, MUTED)
text(L - 8, y + 16, 'its error never changes sign, while SR and SSR average theirs away.', 11, MUTED)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
       'font-family="Inter, -apple-system, sans-serif" role="img" aria-label="A value x = 0.35 lies between grid '
       'points 0 and 1. Nearest rounding takes it to 0. Stochastic rounding first adds a dither of value 0.40 to reach '
       '0.75, rounds that to 1, and reconstructs 1. Subtractive stochastic rounding does the same, then subtracts '
       'the same dither again and reconstructs 0.60.">\n' + '\n'.join(o) + '\n</svg>\n')
open('assets/opening.svg', 'w').write(svg)
print('wrote assets/opening.svg')
