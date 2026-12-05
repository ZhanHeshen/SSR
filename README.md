# SSR: Rounding Noise You Can Take Back

*Stochastic rounding adds noise to stay unbiased. When that noise is replayable, you can subtract it again — and inside a matrix multiply, the subtraction is a cheap low-rank correction.*

A research note on subtractive rounding, structured GEMM compensation, and preliminary low-bit training results.

**[Read the blog](https://zhanheshen.github.io/SSR/)**

The article is a research note in progress. The reported training experiment simulates low-bit operands followed by BF16 GEMM; it does not establish an end-to-end speedup or memory saving.

## Read locally

Open `index.html` directly in a browser, or run:

```bash
python3 -m http.server 8765
```

Then open `http://localhost:8765`. No packages or build step are required.

## GitHub Pages

In **Settings → Pages**, select **Deploy from a branch**, then **main / (root)**. All asset paths are relative, so the same files work at a project-site URL.

## Files

- `index.html`: article and formulas.
- `analysis/`: scripts that generate the figures and check the analysis numerically.
- `style.css`, `script.js`: responsive styling and loss/PPL chart toggle.
- `assets/`: vector figures and the validation metrics behind them.

The `bred` entries in the data correspond to the block-shared implementation described as **SSR (block-shared, 32)** in this note. Full-validation results and fixed-subset training curves are kept distinct.

Earlier work: [BReD paper](https://arxiv.org/abs/2611.33951) · [BReD code](https://github.com/ZhanHeshen/BReD).
