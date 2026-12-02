const chart = document.getElementById('training-chart');
const chartButtons = document.querySelectorAll('[data-metric]');
chartButtons.forEach(button => button.addEventListener('click', () => {
  const metric = button.dataset.metric;
  chart.src = `assets/${metric}.svg`;
  chart.alt = `Validation ${metric === 'loss' ? 'loss' : 'perplexity'}: nearest rounding plateaus late in training; SR and block-shared SSR continue improving, with SSR generally closer to BF16.`;
  chartButtons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
}));
