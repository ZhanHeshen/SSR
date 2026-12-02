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
