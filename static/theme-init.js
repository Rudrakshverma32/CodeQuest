// Runs before first paint (external file to satisfy strict CSP script-src 'self').
(function () {
  document.documentElement.classList.remove('light');
  try {
    localStorage.removeItem('cq-theme-mode');
    localStorage.removeItem('cq-theme');
    if (localStorage.getItem('cq-sidebar-collapsed') === '1') {
      document.documentElement.classList.add('sidebar-collapsed');
    }
  } catch (_) {}
})();
