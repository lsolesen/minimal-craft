# Changelog

## 1.0.8 (2026-12-21)

- **Standard SEO & Discovery (`assets/seo/robots.txt`, `sitemap.xml`, `404.html`):** Added configurable `robots.txt`, quality-filtered `sitemap.xml` (`sitemap.min_words`, synced with `noindex, follow` in `_includes/seo.html`), and a configurable `404.html` splash page (`not_found:` in `_config.yml`).
- **Zero-Config Pagefind Indexing:** Added `data-pagefind-ignore="all"` to theme chrome and `search: false` pages so `pagefind --site _site` works without per-site `pagefind.yml`.
- **Opt-in PWA (`assets/pwa/sw.js`, `manifest.webmanifest`):** Configurable via `pwa:` in `_config.yml`.
- **Extended Media & Taxonomies:** Added `youtube-playlist`, `own-youtube`, and `ezoic` to `_includes/video`; `array=`/`img.image` and `fourth`/`fifth`/`sixth` grids to `gallery`; and `category` fallback in `collection-categories.html` / `category-list.html`.

## 1.0.7 (2026-12-20)

- **Exact Hero Left-Rail Alignment:** Moved `padding-inline: var(--mc-gutter)` from `.page__hero--overlay` onto `.page__hero--overlay .wrapper` so hero headlines align to the exact same left pixel as the masthead logo, breadcrumbs, sidebar, and footer across all viewport widths.
- **Seamless `.profile-card` Compatibility:** Extended `.mc-author-card` styling in `_components.scss` to cover legacy `.profile-card` / `.profile-image` / `.profile-text` markup as well, preventing oversized avatars when migrating from custom author includes.

## 1.0.6 (2026-12-20)

- **Zero Overlap on Sticky Sidebars:** Moved `.page__related` outside `#main` (into `.page__related-wrap`) in `single.html` and `single-modern.html`, and capped `.sidebar.sticky` and `.sidebar__right.sticky` to `max-height: calc(100dvh - var(--mc-masthead-height) - 2.5rem)` with internal scrolling (`overflow-y: auto; overscroll-behavior: contain`) so neither sidebar can ever bleed over related posts or the footer.
- **Compact & Scannable Left Sidebar Menu (`.nav__list`):** Reset excess `<li>` vertical margins, added clean section dividers, subtle active accent bar, and automatic mobile accordion toggle (`< 1024px`).
- **Refined TOC Styling & Scroll Spy:** Added clear visual hierarchy between H2 (semibold) and H3/H4 (indented muted) items with flush active highlight bar, sticky TOC header, exact `--mc-toc-gap` footer alignment, and top-down scroll tracking so the active item never misfires on page load.

## 1.0.5 (2026-12-20)

- **Liquid / `liquid-c` Strict Syntax Fix:** Removed unsupported boolean parentheses in `_layouts/default.html` (reading progress check) and `_includes/page__meta.html` (separator check), eliminating `Expected dotdot but found comparison` Liquid warnings.

## 1.0.4 (2026-12-20)

- **Rock-Solid Zero-Shift YouTube Facade:** Removed thumbnail scale-zoom on hover, locked `.youtube-container`, `.youtube-player`, links, and thumbnails to exact `position: absolute; inset: 0; object-fit: cover` inside the 16:9 container so images never jump or shift on mouseover. Added lazy `preconnect` on first hover/focus, `stopImmediatePropagation()` guard against duplicate legacy handlers, optional `start` timestamp support, and clean iframe replacement of `.youtube-container`.

## 1.0.3 (2026-12-20)

- **Callout / Notice Padding & Headings:** Reset top/bottom margins on `:first-child`, `:last-child`, and all heading levels (`h1`–`h6`) inside `.notice*` and `.mc-callout` with balanced `1.25rem 1.5rem` padding.
- **Collapsible TOC & FAQ Affordance:** Added FAQ-style hover state and an automatic CSS chevron indicator (`::after`) on `.collapsible-toc > summary` and legacy `details.faq` that rotates smoothly on `[open]`.
- **Unified Left-Rail Article Alignment:** Aligned articles to the same left vertical axis as Logo, Hero, and Breadcrumbs (left-aligned `820px` reading column when no right TOC; full content column + sticky right TOC when TOC is active).
- **Cohesive Content Column Footer:** Matched `footer.page__meta`, `.page__share`, and `.pagination` to the article column width (keeping `.page__related` full-width), scoped inline flex strictly to `p.page__meta` so footer taxonomy/date rows stack cleanly, and hid stray legacy `, ` separators between taxonomy pill chips.

## 1.0.2 (2026-12-20)

- **Exact Greedy Navigation (zero word clipping + smooth re-expand):** Rebuilt greedy nav measurement in `assets/js/main.js` and `_sass/minimal-craft/_masthead.scss` so `.visible-links` occupies the exact flex space between brand and action icons, measures every `<li>` with its real computed width/margins/gap (including after webfont load), immediately moves overflowing items into `.hidden-links`, and smoothly restores them one by one when the browser is widened again.

## 1.0.1 (2026-12-20)

- **Dart Sass Compatibility Bridge:** Added legacy Minimal Mistakes variables, `clearfix`, `breakpoint()`, `em()`, and `yiq-contrasted` mixins to `_sass/minimal-mistakes.scss` so existing sites compile cleanly under Dart Sass.
- **Hero Overlay Typography:** Widened `.page__hero--overlay .page__title` (`34ch`) and refined vertical padding so longer headlines breathe better.
- **Greedy Navigation Fix:** Updated `assets/js/main.js` to account for all sibling buttons (`.search__toggle`, `.greedy-nav__toggle`, etc.) even when a site uses a custom/legacy `masthead.html`.
- **Search Overlay UX:** Kept the sticky masthead visible above the search overlay, made clicking the search icon toggle open/close, added a prominent `× Esc` close button (with JS fallback), and cleaned up Google CSE result borders.
- **Smart Cards & Balanced Grids:** Added CSS `:has()` smart column counts (`2x3` for 6 items, `1x4` for 4 items, `1x2` for 2 items) on `.entries-grid`, `.grid__wrapper`, and `.feature__wrapper`, equal-height cards with bottom-aligned CTA buttons, and padding support for legacy `archive-single.html` markup.
- **Balanced Single Layout & Right TOC:** Centered content cleanly when no left sidebar is present, and added CSS support for placing `<aside class="sidebar__right">` in the right column both in Minimal Craft's grid layout and in legacy `single.html` templates where TOC sits inside `.page__content`.
- **Theme `_config.yml` Cleanup:** Trimmed theme `_config.yml` to safe theme defaults only.

## 1.0.0 (2026-12-20)

Initial release of **Minimal Craft**, built on Minimal Mistakes (MIT License).
