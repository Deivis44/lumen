(() => {
  const root = document.documentElement;
  const system = matchMedia('(prefers-color-scheme: dark)');
  const key = 'lumen-share-theme';
  const choices = new Set(['system', 'light', 'dark']);
  let preference = 'system';
  try {
    const stored = localStorage.getItem(key);
    if (choices.has(stored)) preference = stored;
  } catch {
    // The theme still works when the browser blocks persistent storage.
  }

  function applyTheme() {
    const theme = preference === 'system' ? (system.matches ? 'dark' : 'light') : preference;
    root.dataset.lumenTheme = theme;
    document.dispatchEvent(new Event('lumen:themechange'));
  }

  applyTheme();
  system.addEventListener('change', applyTheme);
  document.addEventListener('DOMContentLoaded', () => {
    const select = document.getElementById('lumen-theme');
    if (!select) return;
    select.value = preference;
    select.addEventListener('change', () => {
      preference = select.value;
      try {
        localStorage.setItem(key, preference);
      } catch {
        // Keep the choice for this page when storage is unavailable.
      }
      applyTheme();
    });
  });
})();

document.addEventListener('DOMContentLoaded', () => {
  const nav = document.querySelector('.lumen-modes');
  const indicator = nav?.querySelector('.lumen-mode-indicator');
  if (indicator) {
    let frame;
    const placeIndicator = () => {
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const active = nav.querySelector('[aria-current="page"]');
        if (!active) return;
        indicator.style.width = active.offsetWidth + 'px';
        indicator.style.transform = 'translateX(' + active.offsetLeft + 'px)';
        nav.dataset.glassIndicator = 'ready';
      });
    };
    new MutationObserver(placeIndicator).observe(nav, {
      attributes: true, attributeFilter: ['aria-current'], subtree: true,
    });
    if ('ResizeObserver' in window) new ResizeObserver(placeIndicator).observe(nav);
    else window.addEventListener('resize', placeIndicator);
    placeIndicator();
  }

  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const opaque = matchMedia('(prefers-reduced-transparency: reduce), (prefers-contrast: more)');
  for (const surface of document.querySelectorAll('[data-glass="clear"]')) {
    let bounds;
    let frame;
    surface.addEventListener('pointerenter', () => { bounds = surface.getBoundingClientRect(); });
    surface.addEventListener('pointermove', (event) => {
      if (event.pointerType !== 'mouse' || reduceMotion.matches || opaque.matches || !bounds) return;
      cancelAnimationFrame(frame);
      const x = 100 * (event.clientX - bounds.left) / bounds.width;
      const y = 100 * (event.clientY - bounds.top) / bounds.height;
      frame = requestAnimationFrame(() => {
        surface.style.setProperty('--glass-x', x + '%');
        surface.style.setProperty('--glass-y', y + '%');
        surface.dataset.glassLit = 'true';
      });
    }, { passive: true });
    surface.addEventListener('pointerleave', () => {
      cancelAnimationFrame(frame);
      delete surface.dataset.glassLit;
    });
  }
});
