"""Dot-product error of INT4 rounding variants (numpy mirror of quant_backward.decode).

Blocks of 32 along the reduction axis, FP32 absmax/7 scale, codes in [-7, 7],
128 midpoint dither levels, exact zeros preserved. A and B get independent dither.
Reports bias and error variance of a.b relative to elementwise SR, on synthetic data.
Note: SR error = SSR error + scale * u, so shared dither leaves a common offset in SR
that adds coherently over correlated blocks; SSR subtracts it.
"""
import json, sys
import numpy as np

BLOCK, LEVELS = 32, 128

def quantize(x, mode, rng):
    t, k = x.shape
    blocks = x.reshape(t, k // BLOCK, BLOCK)
    scale = np.abs(blocks).max(-1, keepdims=True) / 7.0
    safe = np.where(scale > 0, scale, 1.0)
    z = blocks / safe
    if mode == 'nearest':
        noise = np.zeros_like(z)
    else:
        shape = z.shape if mode.endswith('elem') else z.shape[:-1] + (1,)
        u = rng.random(shape)
        noise = np.broadcast_to((np.floor(u * LEVELS) + 0.5) / LEVELS - 0.5, z.shape)
    code = np.clip(np.rint(z + noise), -7, 7)
    if mode.startswith('ssr'):
        code = code - noise
    y = (code * scale).reshape(t, k)
    return np.where(x == 0, 0.0, y)

def data(kind, t, k, rng):
    if kind == 'gaussian':
        return rng.standard_normal((t, k))
    if kind == 'heavy-tailed (t, 3 dof)':
        return rng.standard_t(3, (t, k))
    if kind.startswith('correlated within block'):
        # Shared per-block component plus independent noise.
        spread = float(kind.split('spread ')[1].rstrip(')'))
        base = rng.standard_normal((t, k // BLOCK, 1))
        return (base + spread * rng.standard_normal((t, k // BLOCK, BLOCK))).reshape(t, k)
    raise ValueError(kind)

KINDS = ['gaussian', 'heavy-tailed (t, 3 dof)',
         'correlated within block (spread 0.3)',
         'correlated within block (spread 0.02)']

def run(trials, k, seed):
    rng = np.random.default_rng(seed)
    modes = ['nearest', 'sr-elem', 'sr-shared', 'ssr-elem', 'ssr-shared']
    out = {}
    for kind in KINDS:
        a, b = data(kind, trials, k, rng), data(kind, trials, k, rng)
        exact = (a * b).sum(1)
        stats = {}
        for m in modes:
            err = (quantize(a, m, rng) * quantize(b, m, rng)).sum(1) - exact
            stats[m] = {'mse': float(np.mean(err ** 2)),
                        'bias_over_rms': float(np.mean(err) / np.sqrt(np.mean(err ** 2)))}
        ref = stats['sr-elem']['mse']
        for m in modes:
            stats[m]['mse_vs_sr_elem'] = stats[m]['mse'] / ref
        out[kind] = stats
    return out

def main(trials=20000, k=512, seeds=(0, 1, 2)):
    results = {str(s): run(trials, k, s) for s in seeds}
    json.dump({'trials': trials, 'k': k, 'block': BLOCK, 'dither_levels': LEVELS,
               'note': 'Synthetic data; MSE of the dot product relative to elementwise SR.',
               'results_by_seed': results}, sys.stdout, indent=1)

if __name__ == '__main__':
    main()
