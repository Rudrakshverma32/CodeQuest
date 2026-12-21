// Runs before first paint (external file to satisfy strict CSP script-src 'self').
(function () {
  var mode = 'system';
  try {
    var saved = localStorage.getItem('cq-theme-mode');
    var legacy = localStorage.getItem('cq-theme');
    if (saved === 'light' || saved === 'dark' || saved === 'system') mode = saved;
    else if (legacy === 'light' || legacy === 'dark') mode = legacy;
  } catch (_) {}
  var isLight = mode === 'light' || (mode === 'system' && window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches);
  document.documentElement.classList.toggle('light', !!isLight);
  document.documentElement.dataset.cqMode = mode;
  try {
    if (localStorage.getItem('cq-sidebar-collapsed') === '1') {
      document.documentElement.classList.add('sidebar-collapsed');
    }
  } catch (_) {}
})();
