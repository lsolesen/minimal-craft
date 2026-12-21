#!/usr/bin/env python3
"""
Opdaterer minimal-craft til v1.0.8 med indbygget opt-in PWA + udvidet _includes/video
og genererer samtidig minimal-craft-1.0.8-update.zip.
Kør fra roden af minimal-craft: python3 update_minimal_craft_108.py
"""
from pathlib import Path
import re
import zipfile

ROOT = Path(".").resolve()
ZIP_NAME = "minimal-craft-1.0.8-update.zip"

FILES = {}

# 1. minimal-craft.gemspec (v1.0.8 + _config.yml med i spec.files)
FILES["minimal-craft.gemspec"] = r'''Gem::Specification.new do |spec|
  spec.name          = "minimal-craft"
  spec.version       = "1.0.8"
  spec.authors       = ["Lars Olesen", "Michael Rose"]

  spec.summary       = "A modern, zero-jQuery Jekyll 4 theme built on Minimal Mistakes."
  spec.homepage      = "[https://github.com/lsolesen/minimal-craft](https://github.com/lsolesen/minimal-craft)"
  spec.license       = "MIT"

  spec.metadata["plugin_type"] = "theme"

  spec.files = `git ls-files -z`.split("\x0").select do |f|
    f.match(%r{^(assets|_(data|includes|layouts|sass)/|_config\.yml$|(LICENSE|README|CHANGELOG)(\.(txt|md|markdown))?$)}i)
  end

  spec.add_runtime_dependency "jekyll", ">= 4.2", "< 5.0"
  spec.add_runtime_dependency "jekyll-paginate", "~> 1.1"
  spec.add_runtime_dependency "jekyll-sitemap", "~> 1.4"
  spec.add_runtime_dependency "jekyll-feed", "~> 0.17"
  spec.add_runtime_dependency "jekyll-include-cache", "~> 0.2"

  spec.add_development_dependency "bundler"
end
'''

# 2. _config.yml (bevarer alle eksisterende defaults + tilføjer pwa-blok)
FILES["_config.yml"] = r'''# Minimal Craft — Theme Defaults (loaded beneath your site's _config.yml in Jekyll 4)
theme_skin               : "default"
theme_toggle             : true
sticky_masthead          : true
reading_progress         : false
view_transitions         : true
font_awesome             : true
enable_copy_code_button  : true
author_card              : false
related_posts_limit      : 4
words_per_minute         : 200
currency                 : "DKK"
default_tool_category    : "UtilityApplication"

pwa:
  enabled          : false
  unregister       : false
  allow_dev        : false
  sw_path          : "/sw.js"
  manifest_path    : "/manifest.webmanifest"
  short_name       :
  theme_color      : "#ffffff"
  background_color : "#ffffff"
  display          : "standalone"
  cache_version    : "v1"
  max_items        : 100
  favicons         :
  icon_192         : "/android-chrome-192x192.png"
  icon_512         : "/android-chrome-512x512.png"
  icon_maskable    :
  safari_pinned_tab:
  safari_tab_color : "#0f766e"
  tile_color       :
  precache_urls    :
    - "/"
  skip_paths       :
    - "/admin/"
    - "/assets/pdf/"
    - "/assets/images/"
    - "/pagefind/"
    - "/og-preview/"
    - "/generate-image"
'''

# 3. _includes/pwa-head.html (kan overrides pr. site)
FILES["_includes/pwa-head.html"] = r'''{%- assign pwa_enabled = site.pwa.enabled | default: false -%}
{%- assign emit_favicons = site.pwa.favicons -%}
{%- if emit_favicons == nil -%}
  {%- assign emit_favicons = pwa_enabled -%}
{%- endif -%}

{%- if emit_favicons -%}
<link rel="apple-touch-icon" sizes="180x180" href="{{ '/apple-touch-icon.png' | relative_url }}">
<link rel="icon" type="image/png" sizes="32x32" href="{{ '/favicon-32x32.png' | relative_url }}">
<link rel="icon" type="image/png" sizes="16x16" href="{{ '/favicon-16x16.png' | relative_url }}">
{%- if site.pwa.safari_pinned_tab -%}
<link rel="mask-icon" href="{{ site.pwa.safari_pinned_tab | relative_url }}" color="{{ site.pwa.safari_tab_color | default: '#0f766e' }}">
{%- endif -%}
{%- if site.pwa.tile_color -%}
<meta name="msapplication-TileColor" content="{{ site.pwa.tile_color }}">
{%- endif -%}
{%- endif -%}

{%- if pwa_enabled -%}
{%- assign manifest_href = site.pwa.manifest_path | default: '/manifest.webmanifest' -%}
<link rel="manifest" type="application/manifest+json" href="{{ manifest_href | relative_url }}">
<meta name="theme-color" content="{{ site.pwa.theme_color | default: '#ffffff' }}">
{%- endif -%}
'''

# 4. _includes/pwa-register.html (kan overrides pr. site)
FILES["_includes/pwa-register.html"] = r'''{%- assign run_pwa = false -%}
{%- if jekyll.environment == "production" or site.pwa.allow_dev == true -%}
  {%- assign run_pwa = true -%}
{%- endif -%}

{%- if run_pwa -%}
  {%- if site.pwa.enabled == true -%}
    {%- assign sw_href = site.pwa.sw_path | default: '/sw.js' | relative_url -%}
    {%- assign sw_scope = '/' | relative_url -%}
<script>
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      var swUrl = new URL({{ sw_href | jsonify }}, location.origin).href;
      var expectedScope = new URL({{ sw_scope | jsonify }}, location.origin).href;
      navigator.serviceWorker.getRegistrations().then(function (regs) {
        regs.forEach(function (reg) {
          var scriptUrl = (reg.active && reg.active.scriptURL) || (reg.installing && reg.installing.scriptURL) || (reg.waiting && reg.waiting.scriptURL);
          if (reg.scope !== expectedScope || (scriptUrl && scriptUrl !== swUrl)) {
            reg.unregister();
          }
        });
        return navigator.serviceWorker.register(swUrl, { scope: {{ sw_scope | jsonify }} });
      }).catch(function () {});
    });
  }
</script>
  {%- elsif site.pwa.unregister == true -%}
<script>
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.getRegistrations().then(function (regs) {
        regs.forEach(function (reg) { reg.unregister(); });
      });
      if ("caches" in window) {
        caches.keys().then(function (keys) {
          keys.forEach(function (k) { caches.delete(k); });
        });
      }
    });
  }
</script>
  {%- endif -%}
{%- endif -%}
'''

# 5. _includes/head.html (inkluderer pwa-head.html)
FILES["_includes/head.html"] = r'''{%- assign locale = include.locale | default: site.locale -%}
<meta charset="utf-8">

{% include seo.html locale=locale %}

{% unless site.atom_feed.hide %}
  <link href="{% if site.atom_feed.path %}{{ site.atom_feed.path | relative_url }}{% else %}{{ '/feed.xml' | relative_url }}{% endif %}" type="application/atom+xml" rel="alternate" title="{{ site.title }} Feed">
{% endunless %}

<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light dark">

<script>
  (function () {
    var root = document.documentElement;
    root.className = root.className.replace(/\bno-js\b/g, '') + ' js';
    {% if site.enable_copy_code_button -%}
    window.enable_copy_code_button = true;
    {%- endif %}
    {% if site.theme_toggle != false -%}
    try {
      var stored = localStorage.getItem('mc-theme');
      if (stored === 'dark' || stored === 'light') {
        root.setAttribute('data-theme', stored);
      } else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        root.setAttribute('data-theme', 'dark');
      }
    } catch (e) {}
    {%- endif %}
  })();
</script>

{% include pwa-head.html %}
<link rel="stylesheet" href="{{ '/assets/css/main.css' | relative_url }}">
{% unless site.font_awesome == false %}
<link rel="preload" href="[https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6/css/all.min.css](https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6/css/all.min.css)" as="style" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="[https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6/css/all.min.css](https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6/css/all.min.css)"></noscript>
{% endunless %}

{% if site.head_scripts %}
  {% for script in site.head_scripts %}
    <script src="{{ script | relative_url }}" defer></script>
  {% endfor %}
{% endif %}
'''

# 6. _includes/scripts.html (inkluderer pwa-register.html)
FILES["_includes/scripts.html"] = r'''{%- assign locale = include.locale | default: site.locale -%}
{% if site.footer_scripts %}
  {% for script in site.footer_scripts %}
    <script src="{{ script | relative_url }}" defer></script>
  {% endfor %}
{% else %}
  <script src="{{ '/assets/js/main.min.js' | relative_url }}" defer></script>
{% endif %}

{% if site.search == true or page.layout == "search" %}
  {%- assign search_provider = site.search_provider | default: "lunr" -%}
  {%- case search_provider -%}
    {%- when "pagefind" -%}
      {% include search/pagefind-search-scripts.html locale=locale %}
    {%- when "lunr" -%}
      {% include search/lunr-search-scripts.html locale=locale %}
    {%- when "google" -%}
      {% include search/google-search-scripts.html %}
    {%- when "algolia" -%}
      {% include search/algolia-search-scripts.html locale=locale %}
  {%- endcase -%}
{% endif %}

{% if page.mathjax or site.mathjax %}
<script>
  window.MathJax = {
    tex: {
      inlineMath: [['$', '$'], ['\\(', '\\)']],
      displayMath: [['$$', '$$'], ['\\[', '\\]']]
    },
    svg: { fontCache: 'global' }
  };
</script>
<script id="MathJax-script" async src="[https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js](https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js)"></script>
{% endif %}

{% include analytics.html %}
{% include comments-providers/scripts.html locale=locale %}

{% if site.after_footer_scripts %}
  {% for script in site.after_footer_scripts %}
    <script src="{{ script | relative_url }}" defer></script>
  {% endfor %}
{% endif %}

{% include pwa-register.html %}
'''

# 7. _includes/video (youtube, own-youtube, youtube-playlist, ezoic m.fl.)
FILES["_includes/video"] = r'''{%- assign ezoic = include.ezoic | default: "" -%}
{%- if jekyll.environment == "production" and site.ads == "ezoic" and ezoic != "" -%}
  <span id="{{ ezoic }}"></span>
{%- else -%}
  {%- assign video_id = include.id -%}
  {%- assign video_provider = include.provider -%}
  {%- assign video_title = include.title | default: page.title | default: "Video" | strip_html | escape -%}
  {%- assign video_start = include.start -%}

  <div class="responsive-video-container">
  {% if video_provider == "vimeo" %}
    <iframe src="[https://player.vimeo.com/video/](https://player.vimeo.com/video/){{ video_id }}?dnt=true" title="{{ video_title }}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "youtube" or video_provider == "own-youtube" %}
    <div class="youtube-player" data-id="{{ video_id }}" data-title="{{ video_title }}"{% if video_start %} data-start="{{ video_start }}"{% endif %}>
      <a class="youtube-player__link" href="[https://www.youtube.com/watch?v=](https://www.youtube.com/watch?v=){{ video_id }}{% if video_start %}&amp;t={{ video_start }}s{% endif %}" rel="nofollow noopener noreferrer" aria-label="Afspil video: {{ video_title }}">
        <img class="youtube-thumb" src="[https://i.ytimg.com/vi/](https://i.ytimg.com/vi/){{ video_id }}/hqdefault.jpg" width="480" height="360" loading="lazy" decoding="async" alt="{{ video_title }}">
        <span class="play-button" aria-hidden="true"></span>
      </a>
    </div>
  {% elsif video_provider == "youtube-playlist" %}
    <iframe src="[https://www.youtube-nocookie.com/embed/videoseries?list=](https://www.youtube-nocookie.com/embed/videoseries?list=){{ video_id }}&amp;rel=0" title="{{ video_title }}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "google-drive" %}
    <iframe src="[https://drive.google.com/file/d/](https://drive.google.com/file/d/){{ video_id }}/preview" title="{{ video_title }}" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "wistia-net" %}
    <iframe src="[https://fast.wistia.net/embed/iframe/](https://fast.wistia.net/embed/iframe/){{ video_id }}?videoFoam=true" name="wistia_embed" title="{{ video_title }}" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "facebook" %}
    <iframe src="[https://www.facebook.com/plugins/video.php?href=https://www.facebook.com/](https://www.facebook.com/plugins/video.php?href=https://www.facebook.com/){{ video_id }}&amp;show_text=0" title="{{ video_title }}" allowfullscreen loading="lazy"></iframe>
  {% endif %}
  </div>
{%- endif -%}
'''

# 8. assets/pwa/manifest.webmanifest (kan overrides via assets/pwa/manifest.webmanifest i sitet)
FILES["assets/pwa/manifest.webmanifest"] = r'''---
layout: none
permalink: /manifest.webmanifest
sitemap: false
search: false
---
{
  "name": {{ site.title | default: site.name | jsonify }},
  "short_name": {{ site.pwa.short_name | default: site.title | jsonify }},
  "description": {{ site.description | default: "" | jsonify }},
  "start_url": {{ "/" | relative_url | jsonify }},
  "scope": {{ "/" | relative_url | jsonify }},
  "theme_color": {{ site.pwa.theme_color | default: "#ffffff" | jsonify }},
  "background_color": {{ site.pwa.background_color | default: "#ffffff" | jsonify }},
  "display": {{ site.pwa.display | default: "standalone" | jsonify }},
  "lang": {{ site.locale | default: "da" | jsonify }},
  "icons": [
    {
      "src": {{ site.pwa.icon_192 | default: "/android-chrome-192x192.png" | relative_url | jsonify }},
      "sizes": "192x192",
      "type": "image/png"
    },
    {
      "src": {{ site.pwa.icon_512 | default: "/android-chrome-512x512.png" | relative_url | jsonify }},
      "sizes": "512x512",
      "type": "image/png"
    }{% if site.pwa.icon_maskable %},
    {
      "src": {{ site.pwa.icon_maskable | relative_url | jsonify }},
      "sizes": "512x512",
      "type": "image/png",
      "purpose": "any maskable"
    }{% endif %}
  ]
}
'''

# 9. assets/pwa/sw.js (Network-First når enabled, selv-afregistrerende når disabled)
FILES["assets/pwa/sw.js"] = r'''---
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
'''

def main():
    # Patch _data/ui-text.yml hvis den findes i repoet
    ui_path = ROOT / "_data" / "ui-text.yml"
    if ui_path.exists():
        uit = ui_path.read_text(encoding="utf-8")
        if "pwa_offline_title" not in uit:
            uit = uit.replace(
                'en: &DEFAULT_EN\n',
                'en: &DEFAULT_EN\n'
                '  pwa_offline_title          : "You are offline"\n'
                '  pwa_offline_text           : "This page is not cached yet. Previously visited pages and tools remain available offline."\n'
                '  pwa_retry_label            : "Try again"\n'
                '  pwa_home_label             : "Go to homepage"\n',
                1,
            )
            uit = uit.replace(
                'da: &DEFAULT_DA\n',
                'da: &DEFAULT_DA\n'
                '  pwa_offline_title          : "Du er offline"\n'
                '  pwa_offline_text           : "Denne side ligger ikke i cachen endnu. Tidligere besøgte sider og værktøjer kan fortsat åbnes offline."\n'
                '  pwa_retry_label            : "Prøv igen"\n'
                '  pwa_home_label             : "Gå til forsiden"\n',
                1,
            )
            FILES["_data/ui-text.yml"] = uit

    # Patch CHANGELOG.md hvis den findes i repoet
    cl_path = ROOT / "CHANGELOG.md"
    if cl_path.exists():
        cl = cl_path.read_text(encoding="utf-8")
        if "## 1.0.8" not in cl:
            entry = (
                "# Changelog\n\n"
                "## 1.0.8 (2026-12-21)\n\n"
                "- **Opt-in PWA & Service Worker (`assets/pwa/sw.js`, `manifest.webmanifest`):** "
                "Configurable via `pwa:` in `_config.yml` (`enabled: false` by default) with Network-First HTML caching, "
                "automatic legacy worker cleanup, kill-switch (`pwa.unregister: true`), and file/hook override support.\n"
                "- **Extended `_includes/video`:** Added `youtube-playlist` (`[youtube-nocookie.com/embed/videoseries](https://youtube-nocookie.com/embed/videoseries)`), "
                "`own-youtube` facade alias, and optional `ezoic` placeholder support.\n"
                "- **Gemspec Fix:** Included `_config.yml` in `spec.files`.\n"
            )
            FILES["CHANGELOG.md"] = re.sub(r"^# Changelog\s*", entry + "\n", cl, count=1)

    # Skriv filerne til minimal-craft og pak samtidig en opdaterings-ZIP
    with zipfile.ZipFile(ROOT / ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel_path, content in sorted(FILES.items()):
            out_file = ROOT / rel_path
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(content, encoding="utf-8")
            zf.writestr(rel_path, content)
            print(f"Opdateret: {rel_path}")

    print(f"\nFærdig! Skrev {len(FILES)} filer og pakkede {ZIP_NAME}.")

if __name__ == "__main__":
    main()