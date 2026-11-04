// 一度ひらけば オフラインでも あそべるように ファイルを ためておく
const CACHE = 'speed-compare-v1';
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './images/bear_run.webp','./images/bicycle.webp','./images/cheetah.webp','./images/f1.webp','./images/falcon.webp','./images/ferry.webp','./images/fighter.webp','./images/freed.webp','./images/h3.webp','./images/horse.webp','./images/jumbo.webp','./images/maglev.webp','./images/run.webp','./images/shiba.webp','./images/shinkansen.webp','./images/train.webp','./images/tricycle.webp','./images/walk.webp'];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))));
self.addEventListener('fetch', e => {
  // 新しい版があれば それを使い、つながらないときは ためた ファイルを使う
  e.respondWith(fetch(e.request).then(r => {
    if (r.ok && e.request.method === 'GET') { const copy = r.clone(); caches.open(CACHE).then(c => c.put(e.request, copy)); }
    return r;
  }).catch(() => caches.match(e.request)));
});
