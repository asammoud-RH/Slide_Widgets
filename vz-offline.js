/* Visualizer Slides: offline copy of the viewer itself.
   Registered by viewer.html (scope: this folder only). It keeps the viewer, its icons, and PowerPoint's
   add-in library, fetching from the network first and answering from the copy when the network fails or
   is slower than a few seconds. The Visualizers live on another site, outside this worker's reach, so a
   live figure still needs the internet; for a room without internet use the native slide library. */
var CACHE = 'vz-slides-v3';
var SLOW_MS = 6000;
var OFFICE = /^https:\/\/appsforoffice\.microsoft\.com\/lib\/1\/hosted\//;

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) {
    return Promise.all(['viewer.html', 'icon-32.png', 'icon-64.png', 'icon-80.png'].map(function (p) {
      return c.add(new URL(p, self.registration.scope).href).catch(function () { /* missing file: skip */ });
    }));
  }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return /^vz-(slides|offline)-/.test(k) && k !== CACHE; }).map(function (k) { return caches['delete'](k); }));
  }).then(function () { return self.clients.claim(); }));
});

function mine(url) {
  if (OFFICE.test(url.href)) return true;
  if (url.origin !== self.location.origin) return false;
  var scope = new URL(self.registration.scope).pathname;
  return url.pathname.indexOf(scope) === 0 && /\.(html|png|js)$/i.test(url.pathname) && !/vz-offline\.js$/.test(url.pathname);
}
self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (!mine(url)) return;
  var key = OFFICE.test(url.href) ? url.href : url.origin + url.pathname;
  var net = fetch(req).then(function (res) {
    if (res && (res.ok || res.type === 'opaque')) {
      var copy = res.clone();
      e.waitUntil(caches.open(CACHE).then(function (c) { return c.put(key, copy); }));
    }
    return res;
  });
  var saved = caches.open(CACHE).then(function (c) { return c.match(key); });
  e.respondWith(new Promise(function (resolve) {
    var done = false;
    function finish(r) { if (!done && r) { done = true; resolve(r); } }
    net.then(finish, function () { saved.then(function (r) { if (r) finish(r); else { done = true; resolve(Response.error()); } }); });
    setTimeout(function () { saved.then(finish); }, SLOW_MS);
  }));
});
