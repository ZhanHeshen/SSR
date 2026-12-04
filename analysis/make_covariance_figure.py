"""Generate assets/covariance.svg: the two covariance functions of Theorem 1."""
import numpy as np

W, H = 640, 232
L, R, T, B = 52, 14, 18, 46
PW, PH = (W - L - R) / 2 - 26, H - T - B
INK, MUTED, LINE, TEAL, WARM = '#252525', '#686e6b', '#dfe5e2', '#236b60', '#b4603a'

def panel(x0, title, series, ylabel, ymin, ymax, xlabel):
    sx = lambda v: x0 + v * PW
    sy = lambda v: T + PH - (v - ymin) / (ymax - ymin) * PH
    o = [f'<text x="{x0}" y="{T - 6}" font-size="12" font-weight="600" fill="{INK}">{title}</text>']
    o.append(f'<rect x="{x0}" y="{T}" width="{PW}" height="{PH}" fill="none" stroke="{LINE}"/>')
    for v in np.arange(ymin, ymax + 1e-9, (ymax - ymin) / 4):
        y = sy(v)
        o.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x0 + PW}" y2="{y:.1f}" stroke="{LINE}" stroke-dasharray="2 3"/>')
        if ylabel:
            o.append(f'<text x="{x0 - 7}" y="{y + 3.5:.1f}" font-size="10" fill="{MUTED}" text-anchor="end">{v:+.2f}</text>')
    y0 = sy(0)
    o.append(f'<line x1="{x0}" y1="{y0:.1f}" x2="{x0 + PW}" y2="{y0:.1f}" stroke="{MUTED}"/>')
    for v, lab in [(0, '0'), (0.5, '½'), (1, '1')]:
        o.append(f'<text x="{sx(v):.1f}" y="{T + PH + 15}" font-size="10" fill="{MUTED}" text-anchor="middle">{lab}</text>')
    o.append(f'<text x="{x0 + PW / 2:.1f}" y="{T + PH + 33}" font-size="11" fill="{MUTED}" text-anchor="middle">{xlabel}</text>')
    for xs, ys, color, dash in series:
        pts = ' '.join(f'{sx(a):.1f},{sy(b):.1f}' for a, b in zip(xs, ys))
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"{d}/>')
    o.append(f'<text x="{x0 - 40}" y="{T + PH / 2:.1f}" font-size="11" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 {x0 - 40} {T + PH / 2:.1f})">{ylabel}</text>')
    return o

d = np.linspace(0, 1, 201)
kappa = 1 / 12 - (d * (1 - d)) / 2
out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Inter, -apple-system, sans-serif" role="img" aria-label="Left: the SSR covariance kappa is positive for nearby positions, negative near half a cell, and averages to zero. Right: the shared-SR covariance is never negative.">']
YMIN, YMAX = -0.06, 0.26
out += panel(L, 'SSR, shared dither', [(d, kappa, TEAL, '')], 'Cov / Δ²', YMIN, YMAX, 'position difference  rᵢ − rⱼ')
x2 = L + PW + 78
grid = np.linspace(0, 1, 101)
series = []
for rj, dash in [(0.5, ''), (0.25, '4 3'), (0.1, '1 3')]:
    series.append((grid, np.minimum(grid, rj) - grid * rj, WARM, dash))
out += panel(x2, 'SR, shared dither', series, '', YMIN, YMAX, 'position  rᵢ')
out.append(f'<text x="{x2 + PW - 4:.1f}" y="{T + PH - 8:.1f}" font-size="10" fill="{WARM}" text-anchor="end">rⱼ = ½, ¼, 0.1</text>')
out.append(f'<text x="{L + 8}" y="{T + 14}" font-size="10" fill="{TEAL}">averages to zero</text>')
out.append(f'<text x="{x2 + 8}" y="{T + 14}" font-size="10" fill="{WARM}">never negative</text>')
out.append('</svg>')
open('assets/covariance.svg', 'w').write('\n'.join(out))
print('wrote assets/covariance.svg')
