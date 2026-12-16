/* Service worker do CPC: guarda as páginas visitadas para abrir sem internet. */
const VERSAO = 'cpc-v1';
const ESSENCIAIS = ['/', '/offline', '/css/style.css', '/js/script.js', '/js/tema.js', '/images/icones/icone-192.png'];

self.addEventListener('install', (e) => {
    e.waitUntil(caches.open(VERSAO).then((c) => c.addAll(ESSENCIAIS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
    e.waitUntil(caches.keys()
        .then((nomes) => Promise.all(nomes.filter((n) => n !== VERSAO).map((n) => caches.delete(n))))
        .then(() => self.clients.claim()));
});

self.addEventListener('fetch', (e) => {
    const req = e.request;
    const url = new URL(req.url);
    if (req.method !== 'GET' || url.origin !== location.origin || url.pathname.startsWith('/api/')) return;

    // páginas: tenta a internet primeiro (sempre a versão nova); sem internet, usa a guardada
    if (req.mode === 'navigate') {
        e.respondWith(fetch(req).then((r) => {
            const copia = r.clone();
            if (r.ok) caches.open(VERSAO).then((c) => c.put(req, copia));
            return r;
        }).catch(() => caches.match(req).then((r) => r || caches.match('/offline'))));
        return;
    }

    // css, js e imagens: usa a guardada e atualiza em segundo plano
    e.respondWith(caches.match(req).then((guardada) => {
        const rede = fetch(req).then((r) => {
            if (r.ok) { const copia = r.clone(); caches.open(VERSAO).then((c) => c.put(req, copia)); }
            return r;
        }).catch(() => guardada);
        return guardada || rede;
    }));
});
