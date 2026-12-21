'use strict';
// Lightweight cursor-responsive specular sheen for major Liquid Glass surfaces.
// Respects prefers-reduced-motion and skips all work outside hover targets.
(function () {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;
  if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var SEL = '.hero, .card, .stat-grid .panel, .adventure-banner, .lesson-row, .sidebar, .workspace header';
  var active = null;
  var pending = false;
  var lastX = 0;
  var lastY = 0;

  function flush() {
    pending = false;
    if (!active) return;
    var r = active.getBoundingClientRect();
    if (!r.width || !r.height) return;
    var x = ((lastX - r.left) / r.width) * 100;
    var y = ((lastY - r.top) / r.height) * 100;
    active.style.setProperty('--mx', x.toFixed(1) + '%');
    active.style.setProperty('--my', y.toFixed(1) + '%');
  }

  document.addEventListener('pointermove', function (ev) {
    if (ev.pointerType === 'touch') return;
    var target = ev.target && ev.target.closest ? ev.target.closest(SEL) : null;
    if (active && active !== target) {
      active.classList.remove('lg-lit');
      active = null;
    }
    if (!target) return;
    if (active !== target) {
      active = target;
      active.classList.add('lg-lit');
    }
    lastX = ev.clientX;
    lastY = ev.clientY;
    if (!pending) {
      pending = true;
      requestAnimationFrame(flush);
    }
  }, { passive: true });

  document.addEventListener('pointerleave', function () {
    if (active) {
      active.classList.remove('lg-lit');
      active = null;
    }
  }, { passive: true });
})();
