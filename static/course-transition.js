'use strict';
/**
 * LiquidGlassCourseCardTransition
 * Reusable shared-element (FLIP-style) Liquid Glass course-card expansion
 * transition for CodeQuest. Preserves existing routing, course metadata,
 * accessibility, and keyboard/touch behavior while preventing overlaps.
 *
 * Palette: Deep Ocean (#243B4A) · Smoky Slate (#4E4D5C) · Ice Crystal (#87BCDE)
 */
(function (global) {
  if (typeof window === 'undefined' || typeof document === 'undefined') return;

  const COURSE_CARD_SEL = 'a.card[href^="#course/"]';
  const TIMING = {
    press: 120,        // Initial tactile press-down + border ignition (100–150ms)
    borderLead: 150,   // Travelling Ice Crystal border lead-in before expansion (total ~270ms)
    expand: 420,       // Shared-element glass expansion (350–500ms)
    backdropFade: 340, // Surrounding cards/UI fade into blurred backdrop (300–400ms)
    reveal: 280,       // Destination reveal cross-fade (250–350ms)
    safety: 1500,      // Hard cleanup guard
  };
  const EASE_SPRING = 'cubic-bezier(0.22, 1, 0.36, 1)';
  const EASE_PRESS = 'cubic-bezier(0.32, 0.72, 0, 1)';
  const EASE_OUT = 'cubic-bezier(0.16, 1, 0.3, 1)';

  let active = false;
  let boundRoot = null;
  let cleanupFns = [];
  let timers = [];
  let backdropEl = null;
  let stageEl = null;
  let sourceCardEl = null;
  let expectedHash = '';
  let navigating = false;

  function prefersReducedMotion() {
    return Boolean(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function clearTimers() {
    for (const id of timers) clearTimeout(id);
    timers = [];
  }

  function schedule(fn, ms) {
    const id = setTimeout(fn, ms);
    timers.push(id);
    return id;
  }

  function finishCleanup() {
    clearTimers();
    if (sourceCardEl) {
      sourceCardEl.classList.remove('lgct-pressed', 'lgct-source-hidden');
      sourceCardEl = null;
    }
    if (backdropEl && backdropEl.parentNode) backdropEl.parentNode.removeChild(backdropEl);
    if (stageEl && stageEl.parentNode) stageEl.parentNode.removeChild(stageEl);
    backdropEl = null;
    stageEl = null;
    document.documentElement.classList.remove('lgct-active');
    expectedHash = '';
    navigating = false;
    active = false;
  }

  function waitNextFrames(count, cb) {
    let n = Math.max(1, count | 0);
    function step() {
      if (!active) return;
      if (--n <= 0) cb();
      else requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  function extractCardData(cardEl, href) {
    const courseId = cardEl.dataset.courseId || href.replace(/^#course\//, '');
    const iconEl = cardEl.querySelector('.course-icon');
    const titleEl = cardEl.querySelector('h3');
    const descEl = cardEl.querySelector('p');
    const badgeEl = cardEl.querySelector('.card-badge');
    const meterFill = cardEl.querySelector('.meter > span');
    const footerSpans = cardEl.querySelectorAll('.row.small span');
    return {
      courseId,
      href,
      iconText: (iconEl && iconEl.textContent || '').trim(),
      title: (titleEl && titleEl.textContent || '').trim(),
      description: (descEl && descEl.textContent || '').trim(),
      badgeText: (badgeEl && badgeEl.textContent || '').trim(),
      badgeDone: Boolean(badgeEl && badgeEl.classList.contains('done')),
      progressWidth: (meterFill && meterFill.style && meterFill.style.width) || '0%',
      lessonsText: (footerSpans[0] && footerSpans[0].textContent || '').trim(),
      pctText: (footerSpans[1] && footerSpans[1].textContent || '').trim(),
    };
  }

  function computeTargetRect(srcRect) {
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const isMobile = vw <= 720;
    const mainEl = document.getElementById('main');
    const mainRect = mainEl ? mainEl.getBoundingClientRect() : null;
    const padX = isMobile ? 12 : 26;
    const topBase = isMobile ? 84 : 96;
    const availW = mainRect && mainRect.width > 260 ? mainRect.width - padX * 2 : vw - padX * 2;
    const targetW = Math.min(Math.max(availW, Math.min(srcRect.width, vw - 24)), 920);
    const targetLeft = mainRect && mainRect.width > 260
      ? Math.max(padX, Math.min(mainRect.left + padX, vw - targetW - padX))
      : Math.max(padX, (vw - targetW) / 2);
    const targetH = Math.min(Math.max(320, Math.round(vh * 0.56)), 470);
    const targetTop = Math.max(24, Math.min(topBase, vh - targetH - 24));
    return { left: targetLeft, top: targetTop, width: targetW, height: targetH };
  }

  function buildEl(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (typeof text === 'string') el.textContent = text;
    return el;
  }

  function buildTransitionCard(data, rect) {
    const card = buildEl('div', 'lgct-card');
    card.setAttribute('aria-hidden', 'true');
    card.setAttribute('data-transition-course', data.courseId);
    card.style.left = rect.left.toFixed(1) + 'px';
    card.style.top = rect.top.toFixed(1) + 'px';
    card.style.width = rect.width.toFixed(1) + 'px';
    card.style.height = rect.height.toFixed(1) + 'px';

    // Moving Ice Crystal reflective border + specular glaze
    card.appendChild(buildEl('span', 'lgct-border'));
    card.appendChild(buildEl('span', 'lgct-sheen'));

    const inner = buildEl('div', 'lgct-inner');

    // Top row: language icon + status pill
    const head = buildEl('div', 'lgct-head');
    const icon = buildEl('div', 'lgct-icon', data.iconText);
    head.appendChild(icon);
    if (data.badgeText) {
      const badge = buildEl('span', 'lgct-badge' + (data.badgeDone ? ' done' : ''), data.badgeText);
      head.appendChild(badge);
    }
    inner.appendChild(head);

    // Language eyebrow (revealed gently during expansion)
    const eyebrow = buildEl('div', 'lgct-eyebrow', 'LOADING COURSE · ' + (data.title || data.courseId).toUpperCase());
    inner.appendChild(eyebrow);

    // Title + description
    const title = buildEl('div', 'lgct-title', data.title);
    inner.appendChild(title);
    if (data.description) {
      const desc = buildEl('p', 'lgct-desc', data.description);
      inner.appendChild(desc);
    }

    // Progress bar + footer metadata
    const meta = buildEl('div', 'lgct-meta');
    const meter = buildEl('div', 'lgct-meter');
    const fill = buildEl('span');
    fill.style.width = data.progressWidth;
    meter.appendChild(fill);
    meta.appendChild(meter);

    if (data.lessonsText || data.pctText) {
      const row = buildEl('div', 'lgct-meta-row');
      row.appendChild(buildEl('span', '', data.lessonsText));
      row.appendChild(buildEl('span', '', data.pctText));
      meta.appendChild(row);
    }
    inner.appendChild(meta);
    card.appendChild(inner);

    return card;
  }

  function animateTransition(cardEl, href) {
    if (active) return false;
    if (!cardEl || !href || !href.startsWith('#course/')) return false;

    // Respect reduced-motion preference: navigate instantly with no animation
    if (prefersReducedMotion()) {
      location.hash = href;
      return true;
    }

    active = true;
    expectedHash = href;
    sourceCardEl = cardEl;

    const srcRect = cardEl.getBoundingClientRect();
    const targetRect = computeTargetRect(srcRect);
    const data = extractCardData(cardEl, href);

    // Safety net: never leave overlay stuck under any circumstance
    schedule(finishCleanup, TIMING.safety);

    // Stage 0: Tactile press-down + border ignition on clicked card
    cardEl.classList.add('lgct-pressed');
    cardEl.style.setProperty('--lgct-press-ease', EASE_PRESS);

    // Prepare blurred Ice Crystal backdrop & floating shared-element surface
    backdropEl = buildEl('div', 'lgct-backdrop');
    backdropEl.setAttribute('aria-hidden', 'true');
    stageEl = buildTransitionCard(data, srcRect);
    stageEl.style.setProperty('--lgct-expand-ease', EASE_SPRING);

    // Insert overlay after press begins so the physical card response reads first
    schedule(() => {
      if (!active) return;
      document.documentElement.classList.add('lgct-active');
      document.body.appendChild(backdropEl);
      document.body.appendChild(stageEl);

      // Force a single layout commit on the fixed overlay before starting transitions
      void stageEl.offsetWidth;

      // Ignite reflective travelling border + hide original card cleanly
      stageEl.classList.add('lgct-ignited');
      cardEl.classList.add('lgct-source-hidden');
      backdropEl.style.transitionDuration = TIMING.backdropFade + 'ms';
      backdropEl.classList.add('lgct-visible');

      // Stage 1 -> 2: Border reflection lead-in, then FLIP expand to destination
      schedule(() => {
        if (!active || !stageEl) return;
        stageEl.classList.add('lgct-expanding');
        stageEl.style.transition = [
          `left ${TIMING.expand}ms ${EASE_SPRING}`,
          `top ${TIMING.expand}ms ${EASE_SPRING}`,
          `width ${TIMING.expand}ms ${EASE_SPRING}`,
          `height ${TIMING.expand}ms ${EASE_SPRING}`,
          `border-radius ${TIMING.expand}ms ${EASE_SPRING}`,
          `box-shadow ${TIMING.expand}ms ${EASE_SPRING}`,
          `background-color ${TIMING.expand}ms ${EASE_SPRING}`,
          `opacity ${TIMING.reveal}ms ${EASE_OUT}`,
        ].join(', ');
        stageEl.style.left = targetRect.left.toFixed(1) + 'px';
        stageEl.style.top = targetRect.top.toFixed(1) + 'px';
        stageEl.style.width = targetRect.width.toFixed(1) + 'px';
        stageEl.style.height = targetRect.height.toFixed(1) + 'px';

        // Stage 3: Navigate right near expansion peak & cross-fade destination in
        schedule(() => {
          if (!active) return;
          navigating = true;
          if (location.hash !== href) {
            location.hash = href;
          } else {
            window.dispatchEvent(new HashChangeEvent('hashchange'));
          }

          waitNextFrames(2, () => {
            if (!active) return;
            window.scrollTo({ top: 0, behavior: 'auto' });
            const mainEl = document.getElementById('main');
            const first = mainEl && mainEl.firstElementChild;
            if (mainEl) {
              mainEl.classList.add('lgct-dest-reveal');
              schedule(() => mainEl.classList.remove('lgct-dest-reveal'), TIMING.reveal + 80);
            }
            if (first && first.classList) first.classList.remove('view-enter');

            if (stageEl) {
              stageEl.style.transition = `opacity ${TIMING.reveal}ms ${EASE_OUT}, transform ${TIMING.reveal}ms ${EASE_OUT}`;
              stageEl.classList.add('lgct-revealing');
            }
            if (backdropEl) {
              backdropEl.style.transitionDuration = TIMING.reveal + 'ms';
              backdropEl.classList.remove('lgct-visible');
            }

            schedule(finishCleanup, TIMING.reveal + 30);
          });
        }, Math.round(TIMING.expand * 0.78));
      }, TIMING.borderLead);
    }, TIMING.press);

    return true;
  }

  function handleClick(ev) {
    if (ev.defaultPrevented) return;
    // Allow new-tab / modified clicks natively
    if (ev.button && ev.button !== 0) return;
    if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    const target = ev.target && ev.target.closest ? ev.target.closest(COURSE_CARD_SEL) : null;
    if (!target) return;
    const href = target.getAttribute('href') || '';
    if (!href.startsWith('#course/')) return;
    // Never interrupt an active transition with another click
    if (active) {
      ev.preventDefault();
      ev.stopPropagation();
      return;
    }
    if (animateTransition(target, href)) {
      ev.preventDefault();
      ev.stopPropagation();
    }
  }

  function handleHashChange() {
    if (active && !navigating && location.hash !== expectedHash) {
      finishCleanup();
    }
  }

  function attach(root) {
    destroy();
    boundRoot = root || document;
    boundRoot.addEventListener('click', handleClick, true);
    window.addEventListener('hashchange', handleHashChange);
    cleanupFns.push(() => boundRoot && boundRoot.removeEventListener('click', handleClick, true));
    cleanupFns.push(() => window.removeEventListener('hashchange', handleHashChange));
  }

  function destroy() {
    finishCleanup();
    while (cleanupFns.length) {
      const fn = cleanupFns.pop();
      try { fn(); } catch {}
    }
    boundRoot = null;
  }

  global.LiquidGlassCourseCardTransition = {
    start: animateTransition,
    attach,
    destroy,
    isActive: () => active,
    TIMING,
  };

  // Auto-attach on document load without touching app internals
  attach(document);
})(window);
