/* 위니 캔버스 — 홈 화면(독립 실행)에서도 열리도록 하는 서비스워커.
   편집 데이터는 기기 localStorage에 있고, 여기서는 화면 껍데기만 캐시한다.
   캐시 이름은 이 저장소의 다른 앱(insta-archive-v3, check)과 겹치지 않게 둔다. */
var CACHE = "winnie-canvas-v1";
var SHELL = [
  "./",
  "./index.html",
  "./manifest.webmanifest",
  "./icon-192.png",
  "./icon-512.png",
  "./apple-touch-icon.png"
];

self.addEventListener("install", function (e) {
  e.waitUntil(
    caches.open(CACHE).then(function (c) {
      return Promise.all(SHELL.map(function (u) {
        return c.add(new Request(u, { cache: "reload" })).catch(function () {});
      }));
    }).then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener("activate", function (e) {
  e.waitUntil(
    caches.keys().then(function (keys) {
      return Promise.all(keys.map(function (k) {
        if (k !== CACHE) return caches.delete(k);
      }));
    }).then(function () { return self.clients.claim(); })
  );
});

self.addEventListener("fetch", function (e) {
  var req = e.request;
  if (req.method !== "GET") return;

  var url;
  try { url = new URL(req.url); } catch (err) { return; }
  // 웹폰트(CDN)·구글 폰트는 브라우저 캐시에 맡긴다.
  if (url.origin !== location.origin) return;
  if (url.protocol !== "http:" && url.protocol !== "https:") return;

  // 화면(HTML)은 항상 최신을 먼저 시도하고, 오프라인이면 캐시를 연다.
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req, { cache: "no-store" }).then(function (res) {
        var copy = res.clone();
        caches.open(CACHE).then(function (c) { c.put("./index.html", copy); });
        return res;
      }).catch(function () {
        return caches.match("./index.html").then(function (r) {
          return r || caches.match("./");
        });
      })
    );
    return;
  }

  // 아이콘·매니페스트 등은 캐시 우선.
  e.respondWith(
    caches.match(req).then(function (hit) {
      return hit || fetch(req).then(function (res) {
        if (res && res.status === 200 && res.type === "basic") {
          var copy = res.clone();
          caches.open(CACHE).then(function (c) { c.put(req, copy); });
        }
        return res;
      });
    })
  );
});
