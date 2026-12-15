// Select a palette before loading the stylesheet, including on nested pages.
try {
  document.documentElement.dataset.theme = localStorage.getItem('ewb-theme') ||
    (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
} catch {}
