/* Sổ tay KTV — service worker
   Chiến lược:
   - SHELL (index.html, manifest, icons): precache lúc cài. Chữ của cả 11 SOP nằm
     trong index.html nên KTV luôn đọc được quy trình, kể cả mất sóng hoàn toàn.
   - ẢNH (img/*): cache-first, lưu dần khi mở. Hoặc tải trước hàng loạt bằng nút
     "Tải toàn bộ ảnh" trong app (trang tự ghi vào cache IMG, không qua SW).
   Đổi VERSION mỗi lần deploy để buộc trình duyệt lấy bản mới.
*/
const VERSION = '2026-07-09-1';
const SHELL = `ktv-shell-${VERSION}`;
const IMG   = 'ktv-img-v1';           // giữ nguyên tên: ảnh ít đổi, không nên xoá theo bản

const PRECACHE = [
  './',
  './index.html',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/maskable-512.png',
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(SHELL)
      .then(c => c.addAll(PRECACHE))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(k => k.startsWith('ktv-shell-') && k !== SHELL)
            .map(k => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;   // Drive, link ngoài: kệ trình duyệt

  // Ảnh: cache trước, mạng sau. Ảnh không bao giờ đổi nội dung dưới cùng tên file.
  if (url.pathname.includes('/img/')) {
    e.respondWith(
      caches.match(req).then(hit => hit || fetch(req).then(res => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(IMG).then(c => c.put(req, copy));
        }
        return res;
      }).catch(() => new Response('', { status: 504, statusText: 'offline' })))
    );
    return;
  }

  // Shell: mạng trước (để lấy bản mới), rớt về cache khi offline.
  e.respondWith(
    fetch(req)
      .then(res => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(SHELL).then(c => c.put(req, copy));
        }
        return res;
      })
      .catch(() => caches.match(req).then(hit => hit || caches.match('./index.html')))
  );
});
