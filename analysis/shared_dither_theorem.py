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

if __name__ == '__main__':
    main()
