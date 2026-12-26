// Runs before first paint (external file to satisfy strict CSP script-src 'self').
(function () {
  try {
    if (localStorage.getItem('cq-theme') === 'dark') {
      document.documentElement.classList.add('dark');
    }
    if (localStorage.getItem('cq-reduce-effects') === '1') {
      document.documentElement.classList.add('reduce-effects');
    }
    if (localStorage.getItem('cq-sidebar-collapsed') === '1') {
      document.documentElement.classList.add('sidebar-collapsed');
    }
  } catch (_) {}
})();
