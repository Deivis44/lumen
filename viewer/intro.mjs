const MIN_ORBIT_MS = 1750;
const MAX_ORBIT_MS = 2400;
const MIN_PHOTO_MS = 850;
const LANDING_MS = 680;

export function startIntro(load, motion) {
  const stage = load.querySelector('.intro-orbit');
  const skipButton = load.querySelector('#skip-intro');
  const cards = [...stage.querySelectorAll('img')];
  const path = location.pathname.replace(/index\.html$/, '');
  const key = 'lumen-intro:' + path + ':' + document.getElementById('breadcrumb').textContent;
  let seen = false;
  try { seen = localStorage.getItem(key) === '1'; } catch { /* Storage is optional. */ }

  const url = new URL(location.href);
  const params = url.searchParams;
  const replay = params.get('intro') === '1';
  if (replay) {
    params.delete('intro');
    history.replaceState(history.state, '', url);
  }
  const directView = ['view', 'color', 'orientation', 'camera', 'from', 'to'].some((name) => params.has(name));
  let playing = (replay || !seen) && !motion.matches && !directView && cards.length > 0;
  let viewport;
  let landing;
  let project;
  let ready = false;
  let loadedAt;
  let animation;
  let handoff = 0;

  function measure() {
    viewport = stage.getBoundingClientRect();
    if (landing) skip();
  }

  function finish() {
    cancelAnimationFrame(animation);
    if (load.contains(document.activeElement)) document.getElementById('dock-filters').focus();
    load.classList.add('fade');
    load.inert = true;
    window.removeEventListener('resize', measure);
    motion.removeEventListener('change', reduceMotion);
    window.removeEventListener('keydown', escape, true);
  }

  function skip() {
    playing = false;
    window.removeEventListener('keydown', escape, true);
    cancelAnimationFrame(animation);
    if (ready) finish();
    else {
      load.dataset.phase = 'waiting';
      if (load.contains(document.activeElement)) document.getElementById('dock-filters').focus();
    }
  }

  function escape(event) {
    if (event.key !== 'Escape') return;
    event.preventDefault();
    event.stopPropagation();
    skip();
  }

  function reduceMotion() {
    if (motion.matches) skip();
  }

  function pose(card, x, y, scaleX, scaleY, tilt = 0) {
    card.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -50%) rotate(${tilt}deg) scale(${scaleX}, ${scaleY})`;
  }

  function orbit(now) {
    const seconds = (now - start) / 1000;
    const positions = cards.map((card, index) => {
      const angle = seconds * 1.34 + index * 2 * Math.PI / cards.length - .25;
      const depth = Math.sin(angle);
      const x = Math.cos(angle) * viewport.width * .43;
      const y = depth * viewport.height * .29;
      const scale = 1 + depth * .18;
      const px = viewport.left + viewport.width * .5 + x * .97 + y * .24;
      const py = viewport.top + viewport.height * .51 - x * .24 + y * .97;
      card.style.zIndex = depth < 0 ? 1 : 4;
      pose(card, px, py, scale, scale, -8 + depth * 7);
      return { x: px, y: py, scale, tilt: -8 + depth * 7 };
    });

    if (loadedAt === undefined && cards.some((card) => card.naturalWidth)) loadedAt = now;
    const elapsed = now - start;
    if (ready && elapsed >= MIN_ORBIT_MS &&
        (elapsed >= MAX_ORBIT_MS || now - loadedAt >= MIN_PHOTO_MS)) {
      const targets = cards.map((card) => {
        const target = project(card.dataset.photo);
        if (!target || !card.offsetWidth || !card.offsetHeight) return null;
        return { x: target.x, y: target.y,
          scaleX: target.width / card.offsetWidth, scaleY: target.height / card.offsetHeight };
      });
      landing = { start: now, positions, targets };
      load.dataset.phase = 'landing';
      for (const card of cards) card.style.zIndex = 4;
    }
  }

  function tick(now) {
    // A compositor transform per card. No per-frame layout reads.
    if (!landing) orbit(now);
    else {
      const progress = Math.min(1, (now - landing.start) / LANDING_MS);
      const eased = 1 - (1 - progress) ** 3;
      handoff = Math.max(0, (progress - .62) / .38);
      for (const [index, card] of cards.entries()) {
        const from = landing.positions[index];
        const target = landing.targets[index];
        if (target) {
          const mix = (from, to) => from + (to - from) * eased;
          pose(card, mix(from.x, target.x), mix(from.y, target.y),
            mix(from.scale, target.scaleX), mix(from.scale, target.scaleY), from.tilt * (1 - eased));
        }
        card.style.opacity = 1 - handoff;
      }
      if (progress === 1) {
        finish();
        return;
      }
    }
    animation = requestAnimationFrame(tick);
  }

  const start = performance.now();
  load.dataset.phase = playing ? 'orbit' : 'waiting';
  if (playing) {
    try { localStorage.setItem(key, '1'); } catch { /* Replay when storage is unavailable. */ }
    for (const card of cards) card.src = card.dataset.src;
    measure();
    skipButton.addEventListener('click', skip);
    window.addEventListener('keydown', escape, true);
    motion.addEventListener('change', reduceMotion);
    window.addEventListener('resize', measure);
    animation = requestAnimationFrame(tick);
  }

  return {
    cards,
    ready(projectPhoto) {
      ready = true;
      project = projectPhoto;
      if (!playing) finish();
    },
    get playing() { return playing && !load.inert; },
    get handoff() { return handoff; },
  };
}
