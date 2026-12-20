/*!
 * Minimal Craft 1.0.6 — Zero-jQuery Vanilla JS Core
 * Built on Minimal Mistakes (MIT License)
 */
(() => {
  'use strict';

  // 1. Light / Dark Theme Toggle
  const root = document.documentElement;
  const themeBtn = document.querySelector('.theme__toggle');
  if (themeBtn) {
    const syncPressed = () =>
      themeBtn.setAttribute('aria-pressed', String(root.getAttribute('data-theme') === 'dark'));
    syncPressed();
    themeBtn.addEventListener('click', () => {
      const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      try { localStorage.setItem('mc-theme', next); } catch {}
      syncPressed();
    });
  }

  // 2. Greedy Navigation — exact measurement, never clips words, expands back cleanly
  const nav = document.getElementById('site-nav');
  if (nav) {
    const visible = nav.querySelector('.visible-links');
    const hidden = nav.querySelector('.hidden-links');
    const toggle = nav.querySelector('.greedy-nav__toggle');
    const siteTitle = nav.querySelector('.site-title');

    if (visible && hidden && toggle) {
      // Guarantee .visible-links gets the exact remaining flex width even if local CSS overrides margins
      if (siteTitle) {
        siteTitle.style.marginInlineEnd = '0';
        siteTitle.style.marginRight = '0';
      }
      visible.style.flex = '1 1 0%';
      visible.style.minWidth = '0';
      visible.style.justifyContent = 'flex-end';
      visible.style.overflow = 'hidden';

      const getGap = (el) => {
        const cs = getComputedStyle(el);
        return parseFloat(cs.columnGap || cs.gap || 0) || 0;
      };

      const getItemOuterWidth = (item) => {
        const cs = getComputedStyle(item);
        const w = item.getBoundingClientRect().width;
        const m = (parseFloat(cs.marginLeft) || 0) + (parseFloat(cs.marginRight) || 0);
        return Math.ceil(w + m);
      };

      const measureVisibleItems = () => {
        const gap = getGap(visible);
        const cs = getComputedStyle(visible);
        const pad = (parseFloat(cs.paddingLeft) || 0) + (parseFloat(cs.paddingRight) || 0);
        const items = [...visible.children];
        let total = pad;
        items.forEach((item, idx) => {
          const w = getItemOuterWidth(item);
          if (w > 0) item.dataset.mcWidth = String(w);
          total += w + (idx > 0 ? gap : 0);
        });
        return total;
      };

      const getAvailable = () => {
        // clientWidth of .visible-links IS the exact space between brand and right-side buttons
        return Math.floor(visible.getBoundingClientRect().width);
      };

      let lastToggleWidth = 44;
      let rafId = 0;

      const updateNav = () => {
        const visibleGap = getGap(visible);
        const navGap = getGap(nav);

        if (!toggle.classList.contains('hidden')) {
          const tw = getItemOuterWidth(toggle);
          if (tw > 0) lastToggleWidth = tw;
        }

        // Step A: Collapse items into hamburger menu if they don't fully fit
        let needed = measureVisibleItems();
        let avail = getAvailable() - 8;

        if (needed > avail && visible.children.length > 0) {
          if (toggle.classList.contains('hidden')) {
            toggle.classList.remove('hidden');
            const tw = getItemOuterWidth(toggle);
            if (tw > 0) lastToggleWidth = tw;
            avail = getAvailable() - 8;
          }

          while (visible.children.length > 0 && needed > avail) {
            const last = visible.lastElementChild;
            const w = getItemOuterWidth(last);
            if (w > 0) last.dataset.mcWidth = String(w);
            hidden.prepend(last);
            needed = measureVisibleItems();
            avail = getAvailable() - 8;
          }
        } else if (hidden.children.length > 0) {
          // Step B: Expand items back out into the topbar when browser grows wider
          while (hidden.children.length > 0) {
            const next = hidden.firstElementChild;
            const nextW = parseFloat(next.dataset.mcWidth) || 120;
            const isLastHidden = hidden.children.length === 1;
            const bonus = isLastHidden ? (lastToggleWidth + navGap) : 0;
            const currentNeeded = measureVisibleItems();
            const candidateNeeded = currentNeeded + nextW + (visible.children.length > 0 ? visibleGap : 0);
            const candidateAvail = getAvailable() + bonus - 12;

            if (candidateNeeded <= candidateAvail) {
              visible.append(next);
              if (isLastHidden) {
                toggle.classList.add('hidden');
              }
              // Verify real rendered width after restoring (handles font-size/weight differences)
              const realNeeded = measureVisibleItems();
              const realAvail = getAvailable() - 8;
              if (realNeeded > realAvail) {
                // Didn't quite fit once rendered — put it back cleanly
                toggle.classList.remove('hidden');
                const w = getItemOuterWidth(next);
                if (w > 0) next.dataset.mcWidth = String(w);
                hidden.prepend(next);
                break;
              }
            } else {
              break;
            }
          }
        }

        // Step C: Sync toggle visibility & dropdown state
        const hasHidden = hidden.children.length > 0;
        toggle.classList.toggle('hidden', !hasHidden);
        if (!hasHidden) {
          hidden.classList.add('hidden');
          toggle.classList.remove('close');
          toggle.setAttribute('aria-expanded', 'false');
        }
      };

      const scheduleUpdate = () => {
        cancelAnimationFrame(rafId);
        rafId = requestAnimationFrame(updateNav);
      };

      toggle.addEventListener('click', () => {
        const open = hidden.classList.toggle('hidden') === false;
        toggle.classList.toggle('close', open);
        toggle.setAttribute('aria-expanded', String(open));
      });

      document.addEventListener('click', (e) => {
        if (!nav.contains(e.target) && !hidden.classList.contains('hidden')) {
          hidden.classList.add('hidden');
          toggle.classList.remove('close');
          toggle.setAttribute('aria-expanded', 'false');
        }
      });

      if ('ResizeObserver' in window) {
        new ResizeObserver(scheduleUpdate).observe(nav);
      }
      window.addEventListener('resize', scheduleUpdate);
      window.addEventListener('load', updateNav);
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(updateNav);
      }
      updateNav();
    }
  }

  // 3. Search Overlay + Toggle Open/Close + Cmd/Ctrl+K + Fallback Close Button
  const searchPanel = document.querySelector('.search-content');
  const searchToggles = [...document.querySelectorAll('.search__toggle')];

  const setSearchState = (open) => {
    if (!searchPanel) return;
    searchPanel.classList.toggle('is--visible', open);
    searchPanel.setAttribute('aria-hidden', String(!open));
    searchToggles.forEach((b) => b.setAttribute('aria-expanded', String(open)));
    document.body.style.overflow = open ? 'hidden' : '';
    if (open) {
      document.dispatchEvent(new CustomEvent('mc:search-open'));
      setTimeout(() => searchPanel.querySelector('input')?.focus(), 60);
    }
  };

  const closeSearch = () => setSearchState(false);

  if (searchPanel && !searchPanel.querySelector('.search__close')) {
    const wrap = searchPanel.querySelector('.search-content__inner-wrap') || searchPanel;
    const hdr = document.createElement('div');
    hdr.className = 'search-content__header';
    hdr.innerHTML = '<span class="search-content__title"></span><button type="button" class="search__close" aria-label="Close search"><span>&times;</span> <kbd>Esc</kbd></button>';
    wrap.prepend(hdr);
  }

  searchToggles.forEach((btn) =>
    btn.addEventListener('click', () => {
      const isOpen = searchPanel?.classList.contains('is--visible');
      setSearchState(!isOpen);
    })
  );

  searchPanel?.querySelector('.search__close')?.addEventListener('click', closeSearch);
  searchPanel?.addEventListener('click', (e) => {
    if (e.target === searchPanel) closeSearch();
  });

  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      setSearchState(!searchPanel?.classList.contains('is--visible'));
    } else if (e.key === 'Escape' && searchPanel?.classList.contains('is--visible')) {
      closeSearch();
    }
  });

  // 4. TOC Scroll Spy (accurate top-down scroll tracking, never misfires on page load)
  const tocLinks = [...document.querySelectorAll('.sidebar__right .toc__menu a[href^="#"]')];
  if (tocLinks.length) {
    const pairs = tocLinks
      .map((a) => {
        try {
          const el = document.getElementById(decodeURIComponent(a.hash.slice(1)));
          return el ? { link: a, el } : null;
        } catch {
          return null;
        }
      })
      .filter(Boolean);

    if (pairs.length) {
      let activeLink = null;
      let spyTick = false;

      const updateTocActive = () => {
        spyTick = false;
        const offset = 110;
        let current = pairs[0].link;
        for (let i = 0; i < pairs.length; i++) {
          if (pairs[i].el.getBoundingClientRect().top <= offset) {
            current = pairs[i].link;
          } else {
            break;
          }
        }
        if (current !== activeLink) {
          if (activeLink) activeLink.classList.remove('active');
          current.classList.add('active');
          activeLink = current;
        }
      };

      const onScroll = () => {
        if (!spyTick) {
          spyTick = true;
          requestAnimationFrame(updateTocActive);
        }
      };

      window.addEventListener('scroll', onScroll, { passive: true });
      window.addEventListener('resize', onScroll, { passive: true });
      updateTocActive();
    }
  }

  // 5. YouTube Facade Click-to-Load (zero upfront bloat, warm preconnect on hover/focus, nocookie embed)
  let ytPreconnected = false;
  const preconnectYouTube = () => {
    if (ytPreconnected) return;
    ytPreconnected = true;
    ['https://www.youtube-nocookie.com', 'https://www.google.com'].forEach((origin) => {
      const link = document.createElement('link');
      link.rel = 'preconnect';
      link.href = origin;
      document.head.appendChild(link);
    });
  };

  document.querySelectorAll('.youtube-player').forEach((el) => {
    el.addEventListener('pointerenter', preconnectYouTube, { once: true });
    el.addEventListener('focusin', preconnectYouTube, { once: true });

    el.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopImmediatePropagation();
      if (el.dataset.mcLoaded === 'true') return;
      const id = el.dataset.id;
      if (!id) return;
      el.dataset.mcLoaded = 'true';

      const params = new URLSearchParams({ autoplay: '1', rel: '0' });
      if (el.dataset.start) params.set('start', el.dataset.start);

      const iframe = document.createElement('iframe');
      iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(id)}?${params.toString()}`;
      iframe.title = el.dataset.title || el.querySelector('img')?.alt || 'YouTube video';
      iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      iframe.referrerPolicy = 'strict-origin-when-cross-origin';
      iframe.allowFullscreen = true;

      const wrapper = el.closest('.youtube-container') || el;
      wrapper.replaceWith(iframe);
    }, true);
  });

  // 6. Native <dialog> Lightbox (replaces Magnific Popup)
  const imgLinks = [...document.querySelectorAll('.page__content a[href], figure a[href]')].filter((a) =>
    /\.(jpe?g|png|webp|gif|avif)(\?.*)?$/i.test(a.getAttribute('href') || '') && a.querySelector('img')
  );
  if (imgLinks.length && 'HTMLDialogElement' in window) {
    const dlg = document.createElement('dialog');
    dlg.className = 'mc-lightbox';
    dlg.innerHTML = '<button class="mc-lightbox__close" type="button" aria-label="Close">&times;</button><figure class="mc-lightbox__figure"><img class="mc-lightbox__img" alt=""><figcaption class="mc-lightbox__caption"></figcaption></figure>';
    document.body.appendChild(dlg);
    const dlgImg = dlg.querySelector('.mc-lightbox__img');
    const dlgCap = dlg.querySelector('.mc-lightbox__caption');
    dlg.querySelector('.mc-lightbox__close').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
    imgLinks.forEach((a) => {
      a.addEventListener('click', (e) => {
        e.preventDefault();
        dlgImg.src = a.href;
        dlgImg.alt = a.querySelector('img')?.alt || '';
        dlgCap.textContent = a.title || dlgImg.alt || '';
        dlg.showModal();
      });
    });
  }

  // 7. Copy Link Button
  document.querySelectorAll('.mc-copy-link').forEach((btn) => {
    btn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.url || location.href);
        const span = btn.querySelector('span');
        if (!span) return;
        const orig = span.textContent;
        span.textContent = btn.dataset.copiedLabel || 'Copied!';
        setTimeout(() => { span.textContent = orig; }, 2000);
      } catch {}
    });
  });

  // 8. Copy Code Button (opt-in via enable_copy_code_button: true)
  if (window.enable_copy_code_button) {
    document.querySelectorAll('div.highlighter-rouge, figure.highlight').forEach((block) => {
      const code = block.querySelector('code');
      if (!code) return;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'mc-copy-code';
      btn.textContent = 'Copy';
      btn.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(code.innerText);
          btn.textContent = 'Copied!';
          setTimeout(() => { btn.textContent = 'Copy'; }, 1800);
        } catch {}
      });
      block.appendChild(btn);
    });
  }

  // 9. Classic Author Sidebar Follow Dropdown
  document.querySelector('.author__urls-wrapper button')?.addEventListener('click', (e) => {
    document.querySelector('.author__urls')?.classList.toggle('is--visible');
    e.currentTarget.classList.toggle('open');
  });
})();
