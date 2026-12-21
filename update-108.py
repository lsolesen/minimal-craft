#!/usr/bin/env python3
"""
Opgraderer minimal-craft til v1.0.8 med:
  1. Opt-in PWA (assets/pwa/sw.js, manifest.webmanifest, pwa-head.html, pwa-register.html)
  2. Udvidet _includes/video (youtube-playlist, own-youtube, ezoic) + _includes/gallery (array=, img.image)
  3. Kategori-fallback (categories | default: category) i collection-categories.html og category-list.html
  4. Standard assets/seo/robots.txt, konfigurerbar assets/seo/404.html og smart assets/seo/sitemap.xml
  5. Synkroniseret min_words noindex-logik i _includes/seo.html
  6. Native data-pagefind-ignore="all" på temaets UI-komponenter (så pagefind.yml kan undværes)
Genererer samtidig minimal-craft-1.0.8-update.zip.
"""
from pathlib import Path
import re
import zipfile

ROOT = Path(".").resolve()
ZIP_NAME = "minimal-craft-1.0.8-update.zip"
FILES = {}

# 1. minimal-craft.gemspec
FILES["minimal-craft.gemspec"] = r'''Gem::Specification.new do |spec|
  spec.name          = "minimal-craft"
  spec.version       = "1.0.8"
  spec.authors       = ["Lars Olesen", "Michael Rose"]

  spec.summary       = "A modern, zero-jQuery Jekyll 4 theme built on Minimal Mistakes."
  spec.homepage      = "https://github.com/lsolesen/minimal-craft"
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

# 2. _config.yml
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

sitemap:
  min_words              : 0

robots:
  user_agent             : "*"
  allow                  : []
  disallow               : []
  extra_lines            : []

not_found:
  search_button          : true
  home_button            : true
  recent_posts           : true
  recent_limit           : 4
  featured_tag           :
  featured_limit         : 4
  collection             :
  collection_limit       : 4
  blog_url               : "/blog/"
  cards                  : []

pwa:
  enabled                : false
  unregister             : false
  allow_dev              : false
  sw_path                : "/sw.js"
  manifest_path          : "/manifest.webmanifest"
  short_name             :
  theme_color            : "#ffffff"
  background_color       : "#ffffff"
  display                : "standalone"
  cache_version          : "v1"
  max_items              : 100
  favicons               :
  icon_192               : "/android-chrome-192x192.png"
  icon_512               : "/android-chrome-512x512.png"
  icon_maskable          :
  safari_pinned_tab      :
  safari_tab_color       : "#0f766e"
  tile_color             :
  precache_urls          :
    - "/"
  skip_paths             :
    - "/admin/"
    - "/assets/pdf/"
    - "/assets/images/"
    - "/pagefind/"
    - "/og-preview/"
    - "/generate-image"
'''

# 3. assets/seo/robots.txt
FILES["assets/seo/robots.txt"] = r'''---
layout: none
permalink: /robots.txt
sitemap: false
search: false
---
User-agent: {{ site.robots.user_agent | default: "*" }}
{% if site.robots.allow and site.robots.allow.size > 0 -%}
{% for path in site.robots.allow -%}
Allow: {{ path }}
{% endfor -%}
{% endif -%}
{% if site.robots.disallow and site.robots.disallow.size > 0 -%}
{% for path in site.robots.disallow -%}
Disallow: {{ path }}
{% endfor -%}
{% endif -%}
{% if site.robots.extra_lines and site.robots.extra_lines.size > 0 -%}
{% for line in site.robots.extra_lines -%}
{{ line }}
{% endfor -%}
{% endif -%}
Sitemap: {{ site.robots.sitemap_url | default: "/sitemap.xml" | absolute_url }}
'''

# 4. assets/seo/sitemap.xml
FILES["assets/seo/sitemap.xml"] = r'''---
layout: none
permalink: /sitemap.xml
sitemap: false
search: false
---
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{%- assign min_words = site.sitemap.min_words | default: site.min_index_words | default: 0 | plus: 0 -%}
{%- if site.documents -%}
  {%- assign all_docs = site.html_pages | concat: site.documents | uniq -%}
{%- else -%}
  {%- assign all_docs = site.html_pages | concat: site.posts | uniq -%}
{%- endif -%}
{%- for doc in all_docs -%}
  {%- assign doc_robots = doc.robots | default: "" | downcase -%}
  {%- assign skip_doc = false -%}
  {%- if doc.url == nil or doc.hidden == true or doc.sitemap == false or doc.sitemap == "false" or doc.has_full_article == false -%}
    {%- assign skip_doc = true -%}
  {%- elsif doc.url == "/404.html" or doc.url == "/404/" or doc.url contains "/page/" -%}
    {%- assign skip_doc = true -%}
  {%- elsif doc.layout == "redirect" or doc.redirect_to != nil -%}
    {%- assign skip_doc = true -%}
  {%- elsif doc_robots contains "noindex" or doc_robots contains "none" -%}
    {%- assign skip_doc = true -%}
  {%- elsif doc.url contains ".xml" or doc.url contains ".css" or doc.url contains ".js" or doc.url contains ".json" or doc.url contains ".webmanifest" or doc.url contains ".txt" -%}
    {%- assign skip_doc = true -%}
  {%- endif -%}
  {%- unless skip_doc -%}
    {%- assign include_doc = true -%}
    {%- if min_words > 0 and doc.sitemap != true -%}
      {%- assign is_special = false -%}
      {%- if doc.url == "/" or doc.layout == "splash" or doc.layout == "home" or doc.layout == "posts" or doc.layout == "archive" or doc.layout == "categories" or doc.layout == "category" or doc.layout == "tags" or doc.layout == "tag" or doc.layout == "collection" or doc.layout == "collection-categories" or doc.layout == "collection-tags" or doc.layout == "collection-tag" or doc.layout == "calculator" or doc.layout == "frontpage" -%}
        {%- assign is_special = true -%}
      {%- elsif doc.collection == nil -%}
        {%- if doc.content contains "archive-single" or doc.content contains "exercise-grid" or doc.content contains "feature_row" -%}
          {%- assign is_special = true -%}
        {%- endif -%}
      {%- endif -%}
      {%- unless is_special -%}
        {%- assign word_count = doc.content | default: "" | strip_html | number_of_words -%}
        {%- if word_count < min_words -%}
          {%- assign include_doc = false -%}
        {%- endif -%}
      {%- endunless -%}
    {%- endif -%}
    {%- if include_doc %}
  <url>
    <loc>{{ doc.url | absolute_url | xml_escape }}</loc>
    {%- if doc.last_modified_at %}
    <lastmod>{{ doc.last_modified_at | date_to_xmlschema }}</lastmod>
    {%- elsif doc.date %}
    <lastmod>{{ doc.date | date_to_xmlschema }}</lastmod>
    {%- endif %}
  </url>
    {%- endif -%}
  {%- endunless -%}
{%- endfor %}
</urlset>
'''

# 5. assets/seo/404.html (konfigurerbar via not_found: i _config.yml)
FILES["assets/seo/404.html"] = r'''---
layout: splash
permalink: /404.html
sitemap: false
search: false
---
{%- assign locale = page.locale | default: site.locale -%}
{%- assign nf = site.not_found -%}
{%- assign nf_title = nf.title | default: site.data.ui-text[locale].not_found_title | default: "404 – Siden blev ikke fundet" -%}
{%- assign nf_intro = nf.intro | default: site.data.ui-text[locale].not_found_intro | default: "Vi kunne ikke finde den side, du ledte efter. Brug søgningen eller udforsk indholdet nedenfor." -%}
{%- assign home_label = nf.home_label | default: site.data.ui-text[locale].pwa_home_label | default: "Gå til forsiden" -%}
{%- assign search_btn_label = nf.search_label | default: site.data.ui-text[locale].not_found_search_label | default: "Søg på sitet" -%}

{%- if nf.overlay_image -%}
<div class="page__hero--overlay" style="background-color: #0f172a; background-image: linear-gradient(rgba(15, 23, 42, {{ nf.overlay_filter | default: 0.45 }}), rgba(15, 23, 42, {{ nf.overlay_filter | default: 0.45 }})), url('{{ nf.overlay_image | relative_url }}'); margin-bottom: 2rem; border-radius: var(--mc-radius-lg);">
  <div class="wrapper" style="padding-block: clamp(2.5rem, 6vw, 4.5rem);">
    <h1 id="page-title" class="page__title" itemprop="headline">{{ nf_title }}</h1>
    <p class="page__lead">{{ nf_intro }}</p>
    <p style="display: flex; flex-wrap: wrap; gap: 0.75rem; margin-top: 1.25rem;">
      {%- if nf.search_button != false and site.search == true -%}
        <button type="button" class="btn btn--primary btn--large search__toggle">{{ search_btn_label }}</button>
      {%- endif -%}
      {%- if nf.actions and nf.actions.size > 0 -%}
        {%- for act in nf.actions -%}
          <a href="{{ act.url | relative_url }}" class="btn {{ act.btn_class | default: 'btn--light-outline' }} btn--large">{{ act.label }}</a>
        {%- endfor -%}
      {%- elsif nf.home_button != false -%}
        <a href="{{ '/' | relative_url }}" class="btn btn--light-outline btn--large">{{ home_label }}</a>
      {%- endif -%}
    </p>
  </div>
</div>
{%- else -%}
<div style="text-align: center; max-width: 640px; margin: 2rem auto 3rem;">
  <h1 id="page-title" class="page__title">{{ nf_title }}</h1>
  <p style="font-size: var(--mc-text-lg); color: var(--mc-text-muted); margin-bottom: 1.5rem;">{{ nf_intro }}</p>
  <div style="display: flex; flex-wrap: wrap; gap: 0.75rem; justify-content: center;">
    {%- if nf.search_button != false and site.search == true -%}
      <button type="button" class="btn btn--primary btn--large search__toggle">{{ search_btn_label }}</button>
    {%- endif -%}
    {%- if nf.home_button != false -%}
      <a href="{{ '/' | relative_url }}" class="btn btn--inverse btn--large">{{ home_label }}</a>
    {%- endif -%}
    {%- if nf.actions and nf.actions.size > 0 -%}
      {%- for act in nf.actions -%}
        <a href="{{ act.url | relative_url }}" class="btn {{ act.btn_class | default: 'btn--info' }} btn--large">{{ act.label }}</a>
      {%- endfor -%}
    {%- endif -%}
  </div>
</div>
{%- endif -%}

{%- if nf.featured_tag -%}
  {%- assign featured_posts = site.posts | where_exp: "p", "p.hidden != true" | where: "tags", nf.featured_tag -%}
  {%- if featured_posts.size > 0 -%}
    <h2>{{ nf.featured_heading | default: site.data.ui-text[locale].not_found_featured_heading | default: "Populære artikler" }}</h2>
    <div class="grid__wrapper" style="margin-bottom: 2rem;">
      {%- assign f_limit = nf.featured_limit | default: 4 -%}
      {%- for post in featured_posts limit: f_limit -%}
        {% include archive-single.html locale=locale post=post type="grid" %}
      {%- endfor -%}
    </div>
  {%- endif -%}
{%- endif -%}

{%- if nf.collection and site[nf.collection] -%}
  {%- assign col_docs = site[nf.collection] | where_exp: "p", "p.hidden != true" -%}
  {%- if col_docs.size > 0 -%}
    <h2>{{ nf.collection_heading | default: nf.collection | capitalize }}</h2>
    <div class="grid__wrapper" style="margin-bottom: 1.5rem;">
      {%- assign c_limit = nf.collection_limit | default: 4 -%}
      {%- for post in col_docs limit: c_limit -%}
        {% include archive-single.html locale=locale post=post type="grid" %}
      {%- endfor -%}
    </div>
    {%- if nf.collection_cta_url and nf.collection_cta_label -%}
      <p style="text-align: center; margin-bottom: 2.5rem;">
        <a href="{{ nf.collection_cta_url | relative_url }}" class="btn btn--success btn--large">{{ nf.collection_cta_label }}</a>
      </p>
    {%- endif -%}
  {%- endif -%}
{%- endif -%}

{%- if nf.recent_posts != false and site.posts.size > 0 -%}
  <h2>{{ nf.recent_heading | default: site.data.ui-text[locale].recent_posts | default: "Seneste indlæg" }}</h2>
  <div class="grid__wrapper" style="margin-bottom: 1.5rem;">
    {%- assign r_limit = nf.recent_limit | default: 4 -%}
    {%- assign visible_posts = site.posts | where_exp: "p", "p.hidden != true" -%}
    {%- for post in visible_posts limit: r_limit -%}
      {% include archive-single.html locale=locale post=post type="grid" %}
    {%- endfor -%}
  </div>
  {%- if nf.blog_url -%}
    <p style="text-align: center; margin-bottom: 2.5rem;">
      <a href="{{ nf.blog_url | relative_url }}" class="btn btn--success btn--large">{{ nf.blog_cta_label | default: site.data.ui-text[locale].not_found_blog_cta | default: "Se alle indlæg" }}</a>
    </p>
  {%- endif -%}
{%- endif -%}

{%- if nf.cards and nf.cards.size > 0 -%}
  {%- if nf.cards_heading -%}<h2>{{ nf.cards_heading }}</h2>{%- endif -%}
  {% include feature_row rows=nf.cards %}
{%- endif -%}

{%- if nf.outro -%}
  <div style="text-align: center; margin-top: 2rem;">
    {{ nf.outro | markdownify }}
  </div>
{%- endif -%}
'''

# 6. _includes/seo.html (synkroniseret med sitemap.min_words + 404 titel-fallback)
FILES["_includes/seo.html"] = r'''{%- assign locale = include.locale | default: site.locale -%}
{%- unless site.title_separator == false -%}
  {%- assign title_separator = site.title_separator | default: '–' -%}
  {%- assign append_title = " " | append: title_separator | append: " " | append: site.title -%}
{%- endunless -%}

{%- assign raw_page_title = page.title -%}
{%- if raw_page_title == nil and page.url == "/404.html" -%}
  {%- assign raw_page_title = site.not_found.title | default: site.data.ui-text[locale].not_found_title | default: "404" -%}
{%- endif -%}

{%- if raw_page_title -%}
  {%- assign page_title = raw_page_title | replace: '|', '&#124;' | markdownify | strip_html | strip_newlines | escape_once -%}
{%- else -%}
  {%- assign page_title = site.title | escape_once -%}
{%- endif -%}

{%- assign seo_title = page.seo_title | replace: '|', '&#124;' | default: page_title -%}
{%- if seo_title and page.url != "/" -%}
  {%- assign seo_title = seo_title | append: append_title | markdownify | strip_html | strip_newlines | escape_once -%}
{%- else -%}
  {%- assign seo_title = seo_title | markdownify | strip_html | strip_newlines | escape_once -%}
{%- endif -%}

{%- if page.canonical_url -%}
  {%- assign canonical_url = page.canonical_url -%}
{%- else -%}
  {%- assign canonical_url = page.url | replace: "index.html", "" | absolute_url -%}
{%- endif -%}

{%- assign seo_description = page.description | default: page.excerpt | default: site.description -%}
{%- if seo_description -%}
  {%- assign seo_description = seo_description | markdownify | strip_html | newline_to_br | strip_newlines | replace: '<br />', ' ' | escape_once | strip -%}
{%- endif -%}

{%- assign author_key = page.author | default: page.authors[0] -%}
{%- assign author = site.data.authors[author_key] | default: site.author -%}
{%- if author.twitter -%}
  {%- assign author_twitter = author.twitter | replace: "@", "" -%}
{%- endif -%}

{%- assign raw_large_img = page.header.og_image | default: page.header.overlay_image | default: page.header.image | default: page.header.teaser | default: site.og_image -%}
{%- if raw_large_img -%}
  {%- if raw_large_img contains "://" -%}
    {%- assign page_large_image = raw_large_img | escape -%}
  {%- else -%}
    {%- assign page_large_image = raw_large_img | absolute_url | escape -%}
  {%- endif -%}
{%- endif -%}

{%- if site.og_image -%}
  {%- if site.og_image contains "://" -%}
    {%- assign site_og_image = site.og_image | escape -%}
  {%- else -%}
    {%- assign site_og_image = site.og_image | absolute_url | escape -%}
  {%- endif -%}
{%- endif -%}

{%- if page.date -%}
  {%- assign og_type = "article" -%}
{%- else -%}
  {%- assign og_type = "website" -%}
{%- endif -%}

{%- assign min_words = site.sitemap.min_words | default: site.min_index_words | default: 0 | plus: 0 -%}
{%- assign robots_tag = nil -%}
{%- if page.robots -%}
  {%- assign robots_tag = page.robots -%}
{%- elsif page.sitemap == false or page.sitemap == "false" or page.has_full_article == false or page.url == "/404.html" -%}
  {%- assign robots_tag = "noindex, follow" -%}
{%- elsif min_words > 0 and page.sitemap != true -%}
  {%- assign is_special = false -%}
  {%- if page.url == "/" or page.layout == "splash" or page.layout == "home" or page.layout == "posts" or page.layout == "archive" or page.layout == "categories" or page.layout == "category" or page.layout == "tags" or page.layout == "tag" or page.layout == "collection" or page.layout == "collection-categories" or page.layout == "collection-tags" or page.layout == "collection-tag" or page.layout == "calculator" or page.layout == "frontpage" -%}
    {%- assign is_special = true -%}
  {%- elsif page.collection == nil -%}
    {%- if page.content contains "archive-single" or page.content contains "exercise-grid" or page.content contains "feature_row" -%}
      {%- assign is_special = true -%}
    {%- endif -%}
  {%- endif -%}
  {%- unless is_special -%}
    {%- assign word_count = page.content | default: "" | strip_html | number_of_words -%}
    {%- if word_count < min_words -%}
      {%- assign robots_tag = "noindex, follow" -%}
    {%- endif -%}
  {%- endunless -%}
{%- endif -%}

<title>{{ seo_title }}{% if paginator and paginator.page > 1 %} {{ title_separator }} {{ site.data.ui-text[locale].page | default: "Page" }} {{ paginator.page }}{% endif %}</title>
{% if seo_description %}<meta name="description" content="{{ seo_description }}">{% endif %}
{% if author.name %}<meta name="author" content="{{ author.name | escape }}">{% endif %}
{% if robots_tag %}<meta name="robots" content="{{ robots_tag }}">{% endif %}

<meta property="og:type" content="{{ og_type }}">
<meta property="og:locale" content="{{ locale | replace: '-', '_' | default: 'en_US' }}">
<meta property="og:site_name" content="{{ site.title | escape }}">
<meta property="og:title" content="{{ seo_title }}">
<meta property="og:url" content="{{ canonical_url }}">
{% if seo_description %}<meta property="og:description" content="{{ seo_description }}">{% endif %}
{% if page_large_image %}
  <meta property="og:image" content="{{ page_large_image }}">
  <meta property="og:image:alt" content="{{ seo_title }}">
{% endif %}

{%- assign thumb_src = page.header.teaser | default: page.header.overlay_image | default: page.header.image -%}
{%- if thumb_src -%}
  {%- capture thumb_url -%}{% include img-url.html src=thumb_src width="500" params="c_fill,ar_1:1,q_auto,f_auto" %}{%- endcapture -%}
  <meta name="thumbnail" content="{{ thumb_url | strip }}">
{%- endif -%}

<meta name="twitter:card" content="{% if page_large_image %}summary_large_image{% else %}summary{% endif %}">
{% if site.twitter.username %}<meta name="twitter:site" content="@{{ site.twitter.username | replace: '@', '' }}">{% endif %}
{% if author_twitter %}<meta name="twitter:creator" content="@{{ author_twitter }}">{% endif %}
<meta name="twitter:title" content="{{ seo_title }}">
{% if seo_description %}<meta name="twitter:description" content="{{ seo_description }}">{% endif %}
{% if page_large_image %}<meta name="twitter:image" content="{{ page_large_image }}">{% endif %}

{% if page.date %}<meta property="article:published_time" content="{{ page.date | date_to_xmlschema }}">{% endif %}
{% if og_type == "article" and page.last_modified_at %}<meta property="article:modified_time" content="{{ page.last_modified_at | date_to_xmlschema }}">{% endif %}

<link rel="canonical" href="{{ canonical_url }}">
{% if paginator.previous_page %}<link rel="prev" href="{{ paginator.previous_page_path | absolute_url }}">{% endif %}
{% if paginator.next_page %}<link rel="next" href="{{ paginator.next_page_path | absolute_url }}">{% endif %}

{% include schema.html locale=locale %}

{% if site.google_site_verification %}<meta name="google-site-verification" content="{{ site.google_site_verification }}">{% endif %}
{% if site.bing_site_verification %}<meta name="msvalidate.01" content="{{ site.bing_site_verification }}">{% endif %}
'''

# 7. PWA includes & assets (pwa-head.html, pwa-register.html, head.html, scripts.html, manifest.webmanifest, sw.js)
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
{%- endif -%}

{%- if pwa_enabled -%}
{%- assign manifest_href = site.pwa.manifest_path | default: '/manifest.webmanifest' -%}
<link rel="manifest" type="application/manifest+json" href="{{ manifest_href | relative_url }}">
<meta name="theme-color" content="{{ site.pwa.theme_color | default: '#ffffff' }}">
{%- endif -%}
'''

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
<link rel="preload" href="https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6/css/all.min.css" as="style" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6/css/all.min.css"></noscript>
{% endunless %}

{% if site.head_scripts %}
  {% for script in site.head_scripts %}
    <script src="{{ script | relative_url }}" defer></script>
  {% endfor %}
{% endif %}
'''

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
<script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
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

# 8. _includes/video, _includes/gallery, _includes/feature_row, _includes/category-list.html, _layouts/collection-categories.html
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
    <iframe src="https://player.vimeo.com/video/{{ video_id }}?dnt=true" title="{{ video_title }}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "youtube" or video_provider == "own-youtube" %}
    <div class="youtube-player" data-id="{{ video_id }}" data-title="{{ video_title }}"{% if video_start %} data-start="{{ video_start }}"{% endif %}>
      <a class="youtube-player__link" href="https://www.youtube.com/watch?v={{ video_id }}{% if video_start %}&amp;t={{ video_start }}s{% endif %}" rel="nofollow noopener noreferrer" aria-label="Afspil video: {{ video_title }}">
        <img class="youtube-thumb" src="https://i.ytimg.com/vi/{{ video_id }}/hqdefault.jpg" width="480" height="360" loading="lazy" decoding="async" alt="{{ video_title }}">
        <span class="play-button" aria-hidden="true"></span>
      </a>
    </div>
  {% elsif video_provider == "youtube-playlist" %}
    <iframe src="https://www.youtube-nocookie.com/embed/videoseries?list={{ video_id }}&amp;rel=0" title="{{ video_title }}" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "google-drive" %}
    <iframe src="https://drive.google.com/file/d/{{ video_id }}/preview" title="{{ video_title }}" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "wistia-net" %}
    <iframe src="https://fast.wistia.net/embed/iframe/{{ video_id }}?videoFoam=true" name="wistia_embed" title="{{ video_title }}" allowfullscreen loading="lazy"></iframe>
  {% elsif video_provider == "facebook" %}
    <iframe src="https://www.facebook.com/plugins/video.php?href=https://www.facebook.com/{{ video_id }}&amp;show_text=0" title="{{ video_title }}" allowfullscreen loading="lazy"></iframe>
  {% endif %}
  </div>
{%- endif -%}
'''

FILES["_includes/gallery"] = r'''{%- if include.id -%}
  {%- assign gallery = page[include.id] -%}
{%- elsif include.images -%}
  {%- assign gallery = include.images -%}
{%- elsif include.array -%}
  {%- assign gallery = include.array -%}
{%- else -%}
  {%- assign gallery = page.gallery -%}
{%- endif -%}

{%- if include.layout -%}
  {%- assign gallery_layout = include.layout -%}
{%- else -%}
  {%- if gallery.size == 2 -%}
    {%- assign gallery_layout = 'half' -%}
  {%- elsif gallery.size >= 3 -%}
    {%- assign gallery_layout = 'third' -%}
  {%- else -%}
    {%- assign gallery_layout = '' -%}
  {%- endif -%}
{%- endif -%}

{%- assign img_width = include.width | default: "500" -%}
{%- assign img_width_2x = img_width | times: 2 -%}

{% if include.headline %}
<div class="section-with-lines">
  <div class="section-title-wrapper">
    <p class="section-title"><span>{{ include.headline }}</span></p>
  </div>
{% endif %}

<figure class="{{ gallery_layout }} {{ include.class }}">
  {%- for img in gallery -%}
    {%- assign raw_img = img.image_path | default: img.image -%}
    {%- assign alt_text = img.alt | default: img.title | default: "" -%}
    {%- capture img_src -%}{% include img-url.html src=raw_img width=img_width %}{%- endcapture -%}
    {%- capture img_src_2x -%}{% include img-url.html src=raw_img width=img_width_2x %}{%- endcapture -%}
    {%- if img.url -%}
      <a href="{{ img.url | relative_url }}"{% if img.title %} title="{{ img.title | escape }}"{% endif %} class="image-popup">
        <img src="{{ img_src | strip }}"
             {% if site.image_cdn and site.image_cdn != "" and jekyll.environment != "development" %}
               srcset="{{ img_src | strip }} {{ img_width }}w, {{ img_src_2x | strip }} {{ img_width_2x }}w"
               sizes="(max-width: 768px) 100vw, {{ img_width }}px"
             {% endif %}
             alt="{{ alt_text | escape }}"
             loading="lazy"
             decoding="async">
      </a>
    {%- else -%}
      <img src="{{ img_src | strip }}"
           {% if site.image_cdn and site.image_cdn != "" and jekyll.environment != "development" %}
             srcset="{{ img_src | strip }} {{ img_width }}w, {{ img_src_2x | strip }} {{ img_width_2x }}w"
             sizes="(max-width: 768px) 100vw, {{ img_width }}px"
           {% endif %}
           alt="{{ alt_text | escape }}"
           loading="lazy"
           decoding="async">
    {%- endif -%}
  {%- endfor -%}
  {% if include.caption %}
    <figcaption>{{ include.caption | markdownify | remove: "<p>" | remove: "</p>" }}</figcaption>
  {% endif %}
</figure>

{% if include.headline %}
</div>
{% endif %}
'''

FILES["_includes/category-list.html"] = r'''{%- assign locale = include.locale | default: site.locale -%}
{%- case site.category_archive.type -%}
  {%- when "liquid" -%}{% assign path_type = "#" %}
  {%- when "jekyll-archives" -%}{% assign path_type = nil %}
{%- endcase -%}
{%- assign category_archive_path = page.category_archive_path | default: site.category_archive.path -%}
{%- assign raw_categories = page.categories -%}
{%- if raw_categories == nil or raw_categories.size == 0 -%}
  {%- assign raw_categories = page.category -%}
{%- endif -%}

{%- if category_archive_path and raw_categories and raw_categories.size > 0 -%}
  {% capture page_categories %}{% for category in raw_categories %}{{ category | downcase }}|{{ category }}{% unless forloop.last %},{% endunless %}{% endfor %}{% endcapture %}
  {% assign category_hashes = page_categories | split: ',' | sort %}
  <p class="page__taxonomy">
    <strong class="page__taxonomy-label">{% include icon.html name="folder" %} {{ site.data.ui-text[locale].categories_label | default: "Categories:" }}</strong>
    <span itemprop="keywords" class="page__taxonomy-chips">
    {% for hash in category_hashes %}
      {% assign keyValue = hash | split: '|' %}
      {% capture category_word %}{{ keyValue[1] | strip_newlines }}{% endcapture %}
      <a href="{{ category_word | slugify | prepend: path_type | prepend: category_archive_path | relative_url }}" class="page__taxonomy-item p-category" rel="tag">{{ category_word }}</a>
    {% endfor %}
    </span>
  </p>
{%- endif -%}
'''

FILES["_layouts/collection-categories.html"] = r'''---
layout: archive
---
{%- assign locale = page.locale | default: layout.locale | default: site.locale -%}
{%- assign docs = site[page.collection] | where_exp: "item", "item.hidden != true" -%}
{%- assign cats_plural = docs | map: 'categories' | compact -%}
{%- assign cats_singular = docs | map: 'category' | compact -%}
{%- assign categories = cats_plural | concat: cats_singular | uniq | sort -%}

{{ content }}

<ul class="taxonomy__index">
  {% for cat in categories %}
    {% assign count = 0 %}
    {% for post in docs %}
      {% assign post_cats = post.categories %}
      {% if post_cats == nil or post_cats.size == 0 %}{% assign post_cats = post.category %}{% endif %}
      {% if post_cats contains cat %}{% assign count = count | plus: 1 %}{% endif %}
    {% endfor %}
    {% if count > 0 %}
    <li>
      <a href="#{{ cat | slugify }}">
        <strong>{{ cat }}</strong> <span class="taxonomy__count">{{ count }}</span>
      </a>
    </li>
    {% endif %}
  {% endfor %}
</ul>

{% assign entries_layout = page.entries_layout | default: 'list' %}
{% for cat in categories %}
  <section id="{{ cat | slugify }}" class="taxonomy__section">
    <h2 class="archive__subtitle">{{ cat }}</h2>
    <div class="entries-{{ entries_layout }}">
      {% for post in docs %}
        {% assign post_cats = post.categories %}
        {% if post_cats == nil or post_cats.size == 0 %}{% assign post_cats = post.category %}{% endif %}
        {% if post_cats contains cat %}
          {% include archive-single.html locale=locale post=post type=entries_layout %}
        {% endif %}
      {% endfor %}
    </div>
    <a href="#page-title" class="back-to-top">{{ site.data.ui-text[locale].back_to_top | default: 'Back to Top' }} &uarr;</a>
  </section>
{% endfor %}
'''

# Patch-liste til indbygget data-pagefind-ignore="all" på temaets egne UI-blokke
PAGEFIND_PATCHES = [
    (
        "_layouts/default.html",
        [
            (
                '  <body class="layout--{{ page.layout | default: layout.layout }}{% if page.classes or layout.classes %}{{ page.classes | default: layout.classes | join: \' \' | prepend: \' \' }}{% endif %}">',
                '  <body class="layout--{{ page.layout | default: layout.layout }}{% if page.classes or layout.classes %}{{ page.classes | default: layout.classes | join: \' \' | prepend: \' \' }}{% endif %}"{% if page.search == false or layout.search == false %} data-pagefind-ignore="all"{% endif %}>',
            ),
            ('<div class="search-content"', '<div class="search-content" data-pagefind-ignore="all"'),
            ('<div id="footer" class="page__footer">', '<div id="footer" class="page__footer" data-pagefind-ignore="all">'),
        ],
    ),
    ("_includes/masthead.html", [('<header class="masthead', '<header data-pagefind-ignore="all" class="masthead')]),
    ("_includes/breadcrumbs.html", [('<nav class="breadcrumbs"', '<nav class="breadcrumbs" data-pagefind-ignore="all"')]),
    ("_includes/sidebar.html", [('<div class="sidebar sticky">', '<div class="sidebar sticky" data-pagefind-ignore="all">')]),
    ("_includes/author-card.html", [('<aside class="mc-author-card', '<aside data-pagefind-ignore="all" class="mc-author-card')]),
    ("_includes/page__meta.html", [('<p class="page__meta">', '<p class="page__meta" data-pagefind-ignore="all">')]),
    ("_includes/page__related.html", [('<section class="page__related"', '<section class="page__related" data-pagefind-ignore="all"')]),
    ("_includes/post_pagination.html", [('<nav class="pagination"', '<nav class="pagination" data-pagefind-ignore="all"')]),
    (
        "_layouts/single.html",
        [
            ('<details class="collapsible-toc', '<details data-pagefind-ignore="all" class="collapsible-toc'),
            ('<aside class="sidebar__right', '<aside data-pagefind-ignore="all" class="sidebar__right'),
            ('<footer class="page__meta', '<footer data-pagefind-ignore="all" class="page__meta'),
        ],
    ),
    (
        "_layouts/single-modern.html",
        [
            ('<details class="collapsible-toc', '<details data-pagefind-ignore="all" class="collapsible-toc'),
            ('<aside class="sidebar__right', '<aside data-pagefind-ignore="all" class="sidebar__right'),
            ('<footer class="page__meta', '<footer data-pagefind-ignore="all" class="page__meta'),
        ],
    ),
]


def main():
    # 1. Patch eksisterende skabeloner med data-pagefind-ignore="all" + feature_row array= alias + figure.fourth
    fr_path = ROOT / "_includes" / "feature_row"
    if fr_path.exists():
        fr = fr_path.read_text(encoding="utf-8")
        if "include.array" not in fr:
            fr = fr.replace(
                "{%- elsif include.rows -%}\n  {%- assign feature_row = include.rows -%}",
                "{%- elsif include.rows -%}\n  {%- assign feature_row = include.rows -%}\n{%- elsif include.array -%}\n  {%- assign feature_row = include.array -%}",
                1,
            )
            FILES["_includes/feature_row"] = fr

    util_path = ROOT / "_sass" / "minimal-craft" / "_utilities.scss"
    if util_path.exists():
        ut = util_path.read_text(encoding="utf-8")
        if "figure.fourth" not in ut:
            ut = ut.rstrip() + (
                "\n\nfigure.fourth, figure.fifth, figure.sixth { display: grid; gap: 0.75rem; align-items: stretch; }\n"
                "figure.fourth > figcaption, figure.fifth > figcaption, figure.sixth > figcaption { grid-column: 1 / -1; }\n"
                "figure.fourth img, figure.fifth img, figure.sixth img { width: 100%; height: 100%; object-fit: cover; }\n"
                "@media (min-width: 600px) {\n"
                "  figure.fourth { grid-template-columns: repeat(4, minmax(0, 1fr)); }\n"
                "  figure.fifth  { grid-template-columns: repeat(5, minmax(0, 1fr)); }\n"
                "  figure.sixth  { grid-template-columns: repeat(6, minmax(0, 1fr)); }\n"
                "}\n"
            )
            FILES["_sass/minimal-craft/_utilities.scss"] = ut

    for rel_path, replacements in PAGEFIND_PATCHES:
        fpath = ROOT / rel_path
        if not fpath.exists():
            continue
        txt = fpath.read_text(encoding="utf-8")
        orig = txt
        for old, new in replacements:
            if new not in txt and old in txt:
                txt = txt.replace(old, new, 1)
        if txt != orig:
            FILES[rel_path] = txt

    # 2. Patch _data/ui-text.yml med danske og engelske 404/PWA-strenge
    ui_path = ROOT / "_data" / "ui-text.yml"
    if ui_path.exists():
        uit = ui_path.read_text(encoding="utf-8")
        if "not_found_title" not in uit:
            uit = uit.replace(
                "en: &DEFAULT_EN\n",
                "en: &DEFAULT_EN\n"
                '  not_found_title            : "404 – Page not found"\n'
                '  not_found_intro            : "We could not find the page you were looking for. Try searching or explore the content below."\n'
                '  not_found_search_label     : "Search site"\n'
                '  not_found_featured_heading : "Popular articles"\n'
                '  not_found_blog_cta         : "View all articles"\n'
                '  pwa_offline_title          : "You are offline"\n'
                '  pwa_offline_text           : "This page is not cached yet. Previously visited pages and tools remain available offline."\n'
                '  pwa_retry_label            : "Try again"\n'
                '  pwa_home_label             : "Go to homepage"\n',
                1,
            )
            uit = uit.replace(
                "da: &DEFAULT_DA\n",
                "da: &DEFAULT_DA\n"
                '  not_found_title            : "404 – Siden blev ikke fundet"\n'
                '  not_found_intro            : "Vi kunne ikke finde den side, du ledte efter. Brug søgningen eller udforsk indholdet nedenfor."\n'
                '  not_found_search_label     : "Søg på sitet"\n'
                '  not_found_featured_heading : "Populære sider"\n'
                '  not_found_blog_cta         : "Se alle artikler"\n'
                '  pwa_offline_title          : "Du er offline"\n'
                '  pwa_offline_text           : "Denne side ligger ikke i cachen endnu. Tidligere besøgte sider og værktøjer kan fortsat åbnes offline."\n'
                '  pwa_retry_label            : "Prøv igen"\n'
                '  pwa_home_label             : "Gå til forsiden"\n',
                1,
            )
            FILES["_data/ui-text.yml"] = uit

    # 3. Opdatér CHANGELOG.md
    cl_path = ROOT / "CHANGELOG.md"
    if cl_path.exists():
        cl = cl_path.read_text(encoding="utf-8")
        cl = re.sub(r"## 1\.0\.8.*?(?=## 1\.0\.7)", "", cl, flags=re.S)
        entry = (
            "# Changelog\n\n"
            "## 1.0.8 (2026-12-21)\n\n"
            "- **Standard SEO & Discovery (`assets/seo/robots.txt`, `sitemap.xml`, `404.html`):** "
            "Added configurable `robots.txt`, quality-filtered `sitemap.xml` (`sitemap.min_words`, synced with `noindex, follow` in `_includes/seo.html`), "
            "and a configurable `404.html` splash page (`not_found:` in `_config.yml`).\n"
            "- **Zero-Config Pagefind Indexing:** Added `data-pagefind-ignore=\"all\"` to theme chrome and `search: false` pages so `pagefind --site _site` works without per-site `pagefind.yml`.\n"
            "- **Opt-in PWA (`assets/pwa/sw.js`, `manifest.webmanifest`):** Configurable via `pwa:` in `_config.yml`.\n"
            "- **Extended Media & Taxonomies:** Added `youtube-playlist`, `own-youtube`, and `ezoic` to `_includes/video`; `array=`/`img.image` and `fourth`/`fifth`/`sixth` grids to `gallery`; and `category` fallback in `collection-categories.html` / `category-list.html`.\n\n"
        )
        FILES["CHANGELOG.md"] = re.sub(r"^# Changelog\s*", entry, cl, count=1)

    # 4. Skriv filer og byg ZIP
    with zipfile.ZipFile(ROOT / ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel_path, content in sorted(FILES.items()):
            out_file = ROOT / rel_path
            out_file.parent.mkdir(parents=True, exist_ok=True)
            out_file.write_text(content, encoding="utf-8")
            zf.writestr(rel_path, content)
            print(f"Opdateret: {rel_path}")

    print(f"\nFærdig! Opdaterede {len(FILES)} filer og byggede {ZIP_NAME}.")


if __name__ == "__main__":
    main()