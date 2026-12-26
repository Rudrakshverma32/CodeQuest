'use strict';
// Versioned network-first static cache.
// Never intercepts or caches /api/*, non-GET, error, or no-store responses.
const CACHE_VERSION = '2';
const CACHE = 'cq-static-v' + CACHE_VERSION;
const SHELL = [
  '/',
  '/styles.css',
  '/favicon.svg',
  '/manifest.json',
  '/theme-init.js',
  '/icons.js',
  '/editor.js',
  '/runs.js',
  '/app.js',
  '/profile.js',
  '/liquid.js',
  '/course-transition.js',
  '/scene3d.js',
  '/vendor/three.module.min.js',
];

self.addEventListener('install', event => {
  self.skipWaiting();
  event.waitUntil(
    caches.open(CACHE).then(cache => cache.addAll(SHELL).catch(() => {}))
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  // Always let API requests and cross-origin requests go straight to the network.
  if (url.origin !== self.location.origin || url.pathname === '/api' || url.pathname.startsWith('/api/')) return;
  if (url.pathname === '/sw.js') return;
  event.respondWith(
    fetch(req)
      .then(res => {
        const cc = (res.headers.get('Cache-Control') || '').toLowerCase();
        if (res.ok && res.type === 'basic' && !cc.includes('no-store')) {
          const copy = res.clone();
          caches.open(CACHE).then(cache => cache.put(req, copy)).catch(() => {});
        }
        return res;
      })
      .catch(async () => {
        const cached = await caches.match(req);
        if (cached) return cached;
        if (req.mode === 'navigate') {
          const shell = await caches.match('/');
          if (shell) return shell;
        }
        return new Response('Offline — local server unavailable.', {
          status: 503,
          headers: { 'Content-Type': 'text/plain; charset=utf-8', 'Cache-Control': 'no-store' },
        });
      })
  );
});
