# Changelog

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
