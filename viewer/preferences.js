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
