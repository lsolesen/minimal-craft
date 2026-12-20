# Changelog

## 1.0.0 (2026-12-20)

Initial release of **Minimal Craft**, built on Minimal Mistakes (MIT License).

### Highlights
- **Zero-jQuery Vanilla JS (~4 KB):** Replaced jQuery, FitVids, SmoothScroll, Gumshoe, and Magnific Popup with modern browser APIs (`ResizeObserver`, `IntersectionObserver`, native `<dialog>` lightbox, YouTube facade, `Cmd/Ctrl+K` search overlay, copy link, copy code).
- **Dart Sass Design System (`@use`/`@forward`):** Removed Susy, Breakpoint, and Magnific Popup SCSS; introduced CSS Custom Properties (`--mc-*`), `color-mix(in oklch, ...)`, CSS Grid/Flexbox, `@container` queries, fluid typography (`clamp()`), and built-in Light/Dark Mode.
- **Backward Compatibility:** Preserved all Minimal Mistakes layout names, front matter keys, utility classes, override hooks, plus Sass import shims for existing sites.
- **Editorial & Performance Additions:** Added `single-modern`, `collection-categories`, `collection-tags`, `collection-tag`, unified `img-url.html` CDN/LCP helper, `icon.html` inline SVG library, `author-card.html`, `faq.html`, `callout.html`, `after-article-content.html` hook, Pagefind search provider, and validated JSON-LD `@graph` in `schema.html`.
