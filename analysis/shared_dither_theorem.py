"""Monte Carlo check of the shared-dither covariance theorem.

One block shares a dither u ~ U(-1/2, 1/2); scale fixed (Delta = 1); no saturation.
r_i = frac(z_i). Claims:
  Cov(e_i^SR,  e_j^SR)  = min(r_i, r_j) - r_i r_j          (S3R-EC, Lemma 2)
  Cov(e_i^SSR, e_j^SSR) = kappa(r_i - r_j),  kappa(d) = 1/12 - {d}(1 - {d})/2
and Var(sum_i b_i e_i) = sum_ij b_i b_j Cov(e_i, e_j). Comparison:
  Var_SR - Var_SSR = (sum_j b_j) * sum_i b_i (r_i (1 - r_i) - 1/12)
"""
import numpy as np

def kappa(d):
    d = d - np.floor(d)
    return 1 / 12 - d * (1 - d) / 2

def theory(z, b):
    r = z - np.floor(z)
    ssr = b @ kappa(r[:, None] - r[None, :]) @ b
    sr = b @ (np.minimum(r[:, None], r[None, :]) - np.outer(r, r)) @ b
    return {'ssr-shared': ssr, 'sr-shared': sr,
            'ssr-elem': b @ b / 12, 'sr-elem': b ** 2 @ (r * (1 - r))}

def monte_carlo(z, b, rng, n=400_000):
    u = rng.uniform(-0.5, 0.5, (n, 1))
    q = np.round(z + u)
    ui = rng.uniform(-0.5, 0.5, (n, z.size))
    qi = np.round(z + ui)
    return {'ssr-shared': ((q - u - z) @ b).var(), 'sr-shared': ((q - z) @ b).var(),
            'ssr-elem': ((qi - ui - z) @ b).var(), 'sr-elem': ((qi - z) @ b).var()}

def main(L=32, seed=0):
    rng = np.random.default_rng(seed)
    cases = {
        'spread positions, iid weights': (rng.uniform(-7, 7, L), rng.standard_normal(L)),
        'spread positions, same-sign weights': (rng.uniform(-7, 7, L), 1 + 0.3 * rng.standard_normal(L)),
        'aligned positions, same-sign weights': (3.3 + 1e-3 * rng.standard_normal(L), 1 + 0.3 * rng.standard_normal(L)),
        'near grid points, same-sign weights': (np.arange(L) + 0.05, 1 + 0.1 * rng.standard_normal(L)),
        'mid-cell, same-sign weights': (np.arange(L) + 0.5, 1 + 0.1 * rng.standard_normal(L)),
    }
    for name, (z, b) in cases.items():
        th, mc = theory(z, b), monte_carlo(z, b, rng)
        print(name)
        for k in th:
            print(f'  {k:11s} theory={th[k]:9.4f}  monte-carlo={mc[k]:9.4f}')
        r = z - np.floor(z)
        diff = b.sum() * (b @ (r * (1 - r) - 1 / 12))
        print(f'  SR - SSR    formula={diff:9.4f}  monte-carlo={mc["sr-shared"] - mc["ssr-shared"]:9.4f}')

def statistics(L=32, seed=1, draws=4000):
    """Check E[Var_SR - Var_SSR] = gamma (sum b)^2, the expected-variance ratio
    1/(1 + m^2) for uniform positions, and P(SSR wins) ~ Phi(sqrt(5/4) m)."""
    from math import erf, sqrt
    rng = np.random.default_rng(seed)
    g = lambda r: r * (1 - r) - 1 / 12
    for name, sample in [('uniform', lambda n: rng.random(n)),
                         ('near grid, Beta(0.2, 0.2)', lambda n: rng.beta(0.2, 0.2, n)),
                         ('mid-cell, Beta(4, 4)', lambda n: rng.beta(4, 4, n))]:
        gamma = np.mean(g(sample(10 ** 6)))
        b = 1 + 0.5 * rng.standard_normal(L)
        d = np.mean([b.sum() * (b @ g(sample(L))) for _ in range(20000)])
        print(f'{name:26s} gamma={gamma:+.4f}  E[diff]={d:8.3f}  gamma*(sum b)^2={gamma * b.sum() ** 2:8.3f}')
    for name, b in [('iid Gaussian weights', rng.standard_normal(L)),
                    ('same-sign weights', 1 + 0.3 * rng.standard_normal(L))]:
        m = abs(b.sum()) / np.linalg.norm(b)
        th = [theory(np.arange(L) + rng.random(L), b) for _ in range(draws)]
        ratio = np.mean([t['ssr-shared'] for t in th]) / np.mean([t['sr-shared'] for t in th])
        win = np.mean([b.sum() * (b @ g(rng.random(L))) > 0 for _ in range(20000)])
        phi = 0.5 * (1 + erf(sqrt(5 / 4) * m / sqrt(2)))
        print(f'{name:26s} m={m:.2f}  ratio={ratio:.3f} vs {1 / (1 + m * m):.3f}  P(win)={win:.3f} vs {phi:.3f}')

def gemm(L=32, N=5, seed=2, draws=3000):
    """Expected output-row covariance under spread positions:
    SSR -> B'B/12, elementwise SR -> B'B/6, shared SR -> B'B/12 + s s'/12, s = 1'B."""
    rng = np.random.default_rng(seed)
    B = rng.standard_normal((L, N)) + 0.8
    s = B.sum(0)
    def cov(r, mode):
        d = r[:, None] - r[None, :]
        k = kappa(d)
        if mode == 'ssr':
            return k
        if mode == 'sr-shared':
            return np.minimum(r[:, None], r[None, :]) - np.outer(r, r)
        return np.diag(r * (1 - r))
    pred = {'ssr': B.T @ B / 12, 'sr-elem': B.T @ B / 6, 'sr-shared': B.T @ B / 12 + np.outer(s, s) / 12}
    for mode in pred:
        avg = sum(B.T @ cov(rng.random(L), mode) @ B for _ in range(draws)) / draws
        err = np.linalg.norm(avg - pred[mode]) / np.linalg.norm(pred[mode])
        print(f'GEMM output covariance {mode:9s} relative error vs prediction: {err:.4f}')

if __name__ == '__main__':
    main()
    statistics()
    gemm()
