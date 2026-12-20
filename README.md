# Minimal Craft

Et hurtigt, moderne Jekyll 4-tema bygget oven på [**Minimal Mistakes**](https://github.com/mmistakes/minimal-mistakes) af Michael Rose (MIT-licens).

Minimal Craft bevarer bagudkompatibilitet med Minimal Mistakes' front matter, layouts, includes og utility-klasser – men udskifter den ældre frontend-stack (jQuery, Susy, Breakpoint, Magnific Popup, FitVids, Gumshoe) med moderne webstandarder til Jekyll 4 og GitHub Actions.

## Hvad er nyt i forhold til Minimal Mistakes?

- **0 KB jQuery (~4 KB vanilla JS):** `ResizeObserver` til greedy navigation, `IntersectionObserver` til sticky TOC, native `<dialog>` lightbox, privacy-venlig YouTube-facade (`youtube-nocookie.com`), `Cmd/Ctrl+K`-søgeoverlay, "Kopiér link" og "Kopiér kode".
- **Moderne Dart Sass + Design Tokens (`--mc-*`):** Ren `@use`/`@forward`-arkitektur uden deprecated vendor-kode. Bygget med CSS Grid, Flexbox, `@container`, fluid typografi (`clamp()`), `color-mix(in oklch, ...)` og indbygget **Light/Dark Mode**.
- **Bygget til hurtige Core Web Vitals:** Fælles billedhelper (`_includes/img-url.html`) med valgfri `site.image_cdn`, `srcset`, `fetchpriority="high"` på hero/LCP-billeder, `loading="lazy" decoding="async"` på resten samt inline SVG UI-ikoner (`_includes/icon.html`).
- **Ren og valideret SEO/JSON-LD (`schema.html`):** Automatisk `@graph` med `Organization`/`Person`, `WebSite`, `WebPage`, `Article`, `FAQPage` (fra `page.faq`) og `WebApplication` (fra `page.tools`).
- **Nye redaktionelle byggeklodser (opt-in):**
  - Layouts: `single-modern`, `collection-categories`, `collection-tags`, `collection-tag`.
  - Includes: `author-card.html`, `faq.html`, `callout.html`, smart kategori-baseret `page__related.html` og nyt `after-article-content.html`-hook.
  - Søgning: **Pagefind** (anbefalet i GitHub Actions) samt omskrevet vanilla JS **Lunr**.

---

## Installation

### Metode 1: Som GitHub `remote_theme` (hurtigst at teste)

1. Push dette repo til GitHub (fx `https://github.com/DIT-BRUGERNAVN/minimal-craft`) og opret evt. et release-tag (`git tag v1.0.0 && git push --tags`).
2. Tilføj i dit sites `Gemfile`:
   ```ruby
   gem "jekyll", "~> 4.3"
   gem "jekyll-remote-theme"
   gem "jekyll-include-cache"
   gem "jekyll-sitemap"
   gem "jekyll-feed"
   gem "jekyll-paginate"
   ```
3. Tilføj i dit sites `_config.yml`:
   ```yaml
   remote_theme: "DIT-BRUGERNAVN/minimal-craft@v1.0.0"

   plugins:
     - jekyll-remote-theme
     - jekyll-include-cache
     - jekyll-sitemap
     - jekyll-feed
     - jekyll-paginate
   ```
4. Test lokalt:
   ```bash
   bundle install
   bundle exec jekyll serve
   ```

### Metode 2: Som Ruby Gem fra GitHub (anbefalet i GitHub Actions)

I dit sites `Gemfile`:
```ruby
gem "minimal-craft", git: "https://github.com/DIT-BRUGERNAVN/minimal-craft.git", tag: "v1.0.0"
```
Og i `_config.yml`:
```yaml
theme: minimal-craft
```
*(Lokal test uden at pushe til GitHub først: `gem "minimal-craft", path: "../minimal-craft"` i `Gemfile`.)*

---

## Tilpasning af brand pr. site

Minimal Craft bruger CSS Custom Properties. Overskriv blot de tokens, du vil ændre, i `_includes/head/custom.html` eller din egen stylesheet:

```css
:root {
  --mc-accent: #e11d48;
  --mc-radius: 12px;
  --mc-font-heading: "Plus Jakarta Sans", system-ui, sans-serif;
}

:root[data-theme="dark"] {
  --mc-accent: #fb7185;
}
```

### Valgfrie skins (`theme_skin` i `_config.yml`)
`default` (teal), `nordic` (blå), `editorial` (varm serif + rød accent), `ocean`, `forest`, `sunrise`, `plum`, `dark`. Alle skins understøtter automatisk Light/Dark Mode.

### Nye redaktionelle helpers

```liquid
{% include callout.html type="tip" title="Godt tip" content="Brug **Markdown** direkte her." %}
{% include faq.html %}
{% include author-card.html %}
```

### Override-hooks (så du slipper for at overskrive layouts)
- `_includes/head/custom.html`
- `_includes/footer/custom.html`
- `_includes/after-article-content.html` *(nyt: lige efter brødteksten i `single` og `single-modern`)*
- `_includes/after-content.html`
- `_includes/before-related.html`
- `_includes/sidebar-custom.html`
- `_includes/author-profile-custom-links.html`

---

## GitHub Actions & Pagefind

En færdig start-workflow ligger i `.github/workflows/deploy-example.yml`. Hvis du skifter til `search_provider: "pagefind"` i `_config.yml`, fjerner du blot udkommenteringen af Pagefind-trinnet i workflowen.

---

## Kreditering & Licens

Minimal Craft bygger på [**Minimal Mistakes**](https://mademistakes.com/work/jekyll-themes/minimal-mistakes/) af [Michael Rose](https://mademistakes.com/) og bidragydere, udgivet under MIT-licensen. Se [LICENSE](LICENSE).
