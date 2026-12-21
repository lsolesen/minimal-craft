---
layout: none
permalink: /sw.js
sitemap: false
search: false
---
{%- if site.pwa.enabled == true -%}
{%- assign locale = site.locale | default: "da" -%}
{%- assign cache_ver = site.pwa.cache_version | default: "v1" -%}
{%- assign site_slug = site.title | default: "site" | slugify -%}
{%- assign default_cache_name = site_slug | append: "-cache-" | append: cache_ver -%}
{%- assign offline_title = site.pwa.offline_title | default: site.data.ui-text[locale].pwa_offline_title | default: "Du er offline" -%}
{%- assign offline_text = site.pwa.offline_text | default: site.data.ui-text[locale].pwa_offline_text | default: "Denne side ligger ikke i cachen endnu. Tidligere besøgte sider og værktøjer kan fortsat åbnes offline." -%}
{%- assign retry_label = site.data.ui-text[locale].pwa_retry_label | default: "Prøv igen" -%}
{%- assign home_label = site.data.ui-text[locale].pwa_home_label | default: "Gå til forsiden" -%}
const CACHE_NAME = {{ site.pwa.cache_name | default: default_cache_name | jsonify }};
const MAX_CACHE_ITEMS = {{ site.pwa.max_items | default: 100 }};
const ROOT_URL = {{ "/" | relative_url | jsonify }};
const PRECACHE_URLS = [
  {%- if site.pwa.precache_urls -%}
    {%- for u in site.pwa.precache_urls -%}{{ u | relative_url | jsonify }}{% unless forloop.last %}, {% endunless %}{%- endfor -%}
  {%- else -%}
    ROOT_URL
  {%- endif -%}
];

const SKIP_PATH_PREFIXES = {{ site.pwa.skip_paths | default: empty | jsonify }};
const STATIC_ASSET_PREFIXES = ["/assets/css/", "/assets/js/"];

const OFFLINE_HTML = `<!doctype html>
<html lang="{{ locale | slice: 0, 2 }}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{ offline_title | escape }} – {{ site.title | escape }}</title>
  <style>
    :root { color-scheme: light dark; }
    body { font-family: system-ui, -apple-system, sans-serif; display: grid; place-items: center; min-height: 100vh; margin: 0; padding: 1.5rem; background: #f8fafc; color: #0f172a; text-align: center; }
    .card { max-width: 420px; padding: 2rem; border-radius: 12px; background: #ffffff; border: 1px solid #e2e8f0; }
    @media (prefers-color-scheme: dark) {
      body { background: #0f172a; color: #f1f5f9; }
      .card { background: #1e293b; border-color: #334155; }
    }
    h1 { font-size: 1.25rem; margin: 0 0 0.75rem; }
    p { line-height: 1.5; opacity: 0.85; margin: 0 0 1.25rem; }
    .actions { display: flex; gap: 0.75rem; justify-content: center; flex-wrap: wrap; }
    button, a { padding: 0.6rem 1.1rem; border-radius: 8px; font-weight: 600; font-size: 0.95rem; cursor: pointer; text-decoration: none; border: 1px solid transparent; }
    button { background: #0f766e; color: #fff; }
    a { border-color: currentColor; color: inherit; }
  </style>
</head>
<body>
  <main class="card">
    <h1>{{ offline_title | escape }}</h1>
    <p>{{ offline_text | escape }}</p>
    <div class="actions">
      <button type="button" onclick="location.reload()">{{ retry_label | escape }}</button>
      <a href="${ROOT_URL}">{{ home_label | escape }}</a>
    </div>
  </main>
</body>
</html>`;

async function putInCache(key, response) {
  const cache = await caches.open(CACHE_NAME);
  await cache.put(key, response);
  const keys = await cache.keys();
  if (keys.length > MAX_CACHE_ITEMS) {
    await Promise.all(keys.slice(0, keys.length - MAX_CACHE_ITEMS).map((k) => cache.delete(k)));
  }
}

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(PRECACHE_URLS)));
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const { request } = event;
  if (request.method !== "GET" || request.headers.has("range")) return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (Array.isArray(SKIP_PATH_PREFIXES) && SKIP_PATH_PREFIXES.some((prefix) => url.pathname.startsWith(prefix))) return;

  if (request.mode === "navigate") {
    event.respondWith(
      fetch(request)
        .then((response) => {
          if (response.status === 200 && response.type === "basic" && !response.redirected) {
            const copy = response.clone();
            event.waitUntil(putInCache(url.pathname, copy));
          }
          return response;
        })
        .catch(async () => {
          const cached = (await caches.match(url.pathname)) || (await caches.match(request));
          if (cached) return cached;
          return new Response(OFFLINE_HTML, {
            status: 503,
            headers: { "Content-Type": "text/html; charset=utf-8" }
          });
        })
    );
    return;
  }

  const isCoreAsset =
    STATIC_ASSET_PREFIXES.some((prefix) => url.pathname.startsWith(prefix)) ||
    /^\/(manifest\.(webmanifest|json)|favicon.*|android-chrome-.*|apple-touch-icon.*)$/.test(url.pathname);

  if (!isCoreAsset) return;

  event.respondWith(
    caches.match(request).then((cached) => {
      const networkFetch = fetch(request)
        .then((response) => {
          if (response.status === 200 && response.type === "basic" && !response.redirected) {
            const copy = response.clone();
            event.waitUntil(putInCache(request, copy));
          }
          return response;
        })
        .catch(() => cached || new Response("", { status: 503, statusText: "Offline" }));

      return cached || networkFetch;
    })
  );
});
{%- else -%}
// Minimal Craft PWA disabled — self-unregistering worker if previously installed
self.addEventListener("install", () => { self.skipWaiting(); });
self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.map((k) => caches.delete(k))))
      .then(() => self.registration.unregister())
  );
});
{%- endif -%}
