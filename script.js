// Render TeX with KaTeX (loaded from CDN); leave the source visible if it fails to load.
if (window.renderMathInElement) {
  renderMathInElement(document.getElementById('article'), {
    delimiters: [
      { left: '$$', right: '$$', display: true },
      { left: '$', right: '$', display: false },
    ],
    ignoredClasses: ['rounding-demo', 'bibtex'],
    throwOnError: false,
    macros: {
      '\\Cov': '\\operatorname{Cov}',
      '\\Var': '\\operatorname{Var}',
      '\\E': '\\mathbb{E}',
      '\\one': '\\mathbf{1}',
    },
  });
}

const chart = document.getElementById('training-chart');
const chartButtons = document.querySelectorAll('[data-metric]');
chartButtons.forEach(button => button.addEventListener('click', () => {
  const metric = button.dataset.metric;
  chart.src = `assets/${metric}.svg`;
  document.getElementById('chart-fullsize').href = chart.src;
  chart.alt = `Validation ${metric === 'loss' ? 'loss' : 'perplexity'}: nearest rounding plateaus late in training; SR and block-shared SSR continue improving, with SSR generally closer to BF16.`;
  chartButtons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
}));

// Inspect one shared rounding draw; statistical claims average over uniform dither.
const ditherSlider = document.getElementById('dither');
const roundingInput = document.getElementById('rounding-x');
const signed = value => `${value >= 0 ? '+' : '−'}${Math.abs(value).toFixed(2)}`;
function updateRoundingDemo() {
  const x = roundingInput.valueAsNumber;
  if (!Number.isFinite(x)) {
    ['shifted-value', 'code-value', 'sr-value', 'ssr-value', 'sr-error', 'ssr-error'].forEach(id => {
      document.getElementById(id).textContent = '—';
    });
    return;
  }
  const u = Number(ditherSlider.value);
  const q = Math.round(x + u);
  const values = {
    'shifted-value': (x + u).toFixed(2),
    'dither-value': signed(u),
    'code-value': String(q),
    'sr-value': q.toFixed(2),
    'ssr-value': (q - u).toFixed(2),
    'sr-error': signed(q - x),
    'ssr-error': signed(q - u - x),
  };
  Object.entries(values).forEach(([id, value]) => {
    document.getElementById(id).textContent = value;
  });
  ditherSlider.setAttribute('aria-valuetext', signed(u));
}
ditherSlider.addEventListener('input', updateRoundingDemo);
roundingInput.addEventListener('input', updateRoundingDemo);
updateRoundingDemo();

// Figure 2: one block of 16 entries, its per-entry rounding errors, and their running sum.
(() => {
  const svg = document.getElementById('block-svg');
  if (!svg) return;
  const NS = 'http://www.w3.org/2000/svg';
  const Z = [1.63, 5.16, 3.58, -3.57, -2.6, 4.86, -6.43, 4.18, 3.86, -0.42, -2.56, -2.88, -3.19, -0.71, 0.06, 0.7];
  const W = 640, X0 = 44, RIGHT = W - 64, SLOT = (RIGHT - X0) / Z.length;
  const BAR_Y = 80, BAR_MAX = 54, SUM_Y = 244, SUM_MAX = 40;
  const N = Z.length;
  const TEAL = '#236b60', WARM = '#b4603a', MUTED = '#686e6b', LINE = '#dfe5e2';
  const state = { dither: 'shared', recon: 'sr', playing: true, n: 0, sq: 0 };

  const el = (tag, attrs) => {
    const node = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    return node;
  };
  const centre = i => X0 + SLOT * (i + 0.5);
  const text = (x, y, value, attrs = {}) => {
    const node = el('text', { x, y, 'font-size': 10, fill: MUTED, ...attrs });
    node.textContent = value;
    return node;
  };

  function errors() {
    const u = Math.random() - 0.5;
    return Z.map(z => {
      const d = state.dither === 'shared' ? u : Math.random() - 0.5;
      const q = Math.round(z + d);
      return state.recon === 'ssr' ? q - d - z : q - z;
    });
  }

  function draw() {
    const e = errors();
    const colour = state.recon === 'ssr' ? TEAL : WARM;
    const sum = e.reduce((a, b) => a + b, 0);
    state.n += 1;
    state.sq += sum * sum;
    document.getElementById('block-count').textContent = state.n;
    document.getElementById('block-rms').textContent = Math.sqrt(state.sq / state.n).toFixed(2);

    const g = el('g', {});
    // Panel 1: per-entry errors.
    g.appendChild(text(X0, 16, 'Error of each entry', { 'font-size': 11 }));
    [[0.5, '+\u00bd'], [0, '0'], [-0.5, '\u2212\u00bd']].forEach(([v, label]) => {
      const y = BAR_Y - v * 2 * BAR_MAX;
      g.appendChild(el('line', {
        x1: X0, y1: y, x2: RIGHT, y2: y,
        stroke: v === 0 ? MUTED : LINE, ...(v === 0 ? {} : { 'stroke-dasharray': '2 3' }),
      }));
      g.appendChild(text(X0 - 7, y + 3.5, label, { 'text-anchor': 'end' }));
    });
    e.forEach((v, i) => {
      const h = Math.abs(v) * 2 * BAR_MAX;
      g.appendChild(el('rect', {
        x: centre(i) - SLOT * 0.3, y: v >= 0 ? BAR_Y - h : BAR_Y,
        width: SLOT * 0.6, height: Math.max(h, 0.6), fill: colour, opacity: 0.85,
      }));
    });

    // Panel 2: running sum of the errors, which is the dot-product error.
    const scale = SUM_MAX / 8;
    g.appendChild(text(X0, SUM_Y - SUM_MAX - 16, 'Running sum of those errors = error of the dot product', { 'font-size': 11 }));
    [[8, '+8'], [0, '0'], [-8, '\u22128']].forEach(([v, label]) => {
      const y = SUM_Y - v * scale;
      g.appendChild(el('line', {
        x1: X0, y1: y, x2: RIGHT, y2: y,
        stroke: v === 0 ? MUTED : LINE, ...(v === 0 ? {} : { 'stroke-dasharray': '2 3' }),
      }));
      g.appendChild(text(X0 - 7, y + 3.5, label, { 'text-anchor': 'end' }));
    });
    let run = 0;
    const pts = [`${X0},${SUM_Y}`];
    e.forEach((v, i) => {
      run += v;
      pts.push(`${centre(i).toFixed(1)},${(SUM_Y - Math.max(-8.4, Math.min(8.4, run)) * scale).toFixed(1)}`);
    });
    g.appendChild(el('polyline', { points: pts.join(' '), fill: 'none', stroke: colour, 'stroke-width': 2 }));
    const endY = SUM_Y - Math.max(-8.4, Math.min(8.4, run)) * scale;
    g.appendChild(el('circle', { cx: centre(N - 1), cy: endY, r: 3.5, fill: colour }));
    g.appendChild(text(RIGHT + 8, endY + 4, `${run >= 0 ? '+' : '\u2212'}${Math.abs(run).toFixed(2)}`,
      { fill: colour, 'font-size': 12, 'font-weight': 600 }));

    svg.replaceChildren(svg.querySelector('desc'), g);
  }

  function reset() { state.n = 0; state.sq = 0; draw(); }

  document.querySelectorAll('[data-mode]').forEach(button => button.addEventListener('click', () => {
    const { mode, value } = button.dataset;
    state[mode] = value;
    document.querySelectorAll(`[data-mode="${mode}"]`).forEach(b =>
      b.setAttribute('aria-pressed', String(b.dataset.value === value)));
    reset();
  }));

  const playButton = document.getElementById('block-play');
  let timer = null;
  function setPlaying(on) {
    state.playing = on;
    playButton.textContent = on ? 'Pause' : 'Play';
    playButton.setAttribute('aria-pressed', String(on));
    clearInterval(timer);
    if (on) timer = setInterval(draw, 900);
  }
  playButton.addEventListener('click', () => setPlaying(!state.playing));
  document.getElementById('block-draw').addEventListener('click', () => { setPlaying(false); draw(); });

  draw();
  if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) setPlaying(true);
  else setPlaying(false);
})();
