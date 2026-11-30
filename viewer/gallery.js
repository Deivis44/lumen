import { colorFamily, loadLocalPeople, orientation, rememberCollectionView, setupCollectionFilters } from './collection.mjs';
import { setupPhotoZoom } from './photo-zoom.mjs';

const detail = document.querySelector('#lumen-detail');

if (detail && typeof detail.showModal === 'function') {
  const cards = [...document.querySelectorAll('.lumen-grid-photo')].map((link) => {
    const thumb = link.querySelector('img');
    return {
      link, thumb, id: link.dataset.id, date: link.dataset.date, camera: link.dataset.camera,
      color: colorFamily(link.dataset.color),
      orientation: orientation({ width: Number(thumb.getAttribute('width')),
        height: Number(thumb.getAttribute('height')) }),
    };
  });
  const image = detail.querySelector('figure img');
  const title = detail.querySelector('h2');
  const metadata = detail.querySelector('.detail-meta');
  const full = detail.querySelector('.detail-full');
  const original = detail.querySelector('.detail-original');
  const previous = detail.querySelector('.detail-previous');
  const next = detail.querySelector('.detail-next');
  const strip = detail.querySelector('.detail-strip');
  const filmstrip = document.querySelector('.gallery-filmstrip');
  const filterDetails = document.querySelector('.gallery-filters');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const grid = document.querySelector('.lumen-grid main');
  const byLink = new Map(cards.map((card) => [card.link, card]));
  let results = cards;
  let selected;
  let active = -1;
  let opener;
  let fade;
  const resetZoom = setupPhotoZoom(detail, (scale) => {
    const large = results[active]?.link.dataset.large;
    if (scale > 1.15 && large) {
      image.removeAttribute('srcset');
      image.src = large;
    }
  });

  function showPhoto(index, scroll = true) {
    if (index < 0 || index >= results.length) return;
    active = index;
    selected?.removeAttribute('aria-current');
    selected = strip.children[index];
    selected.setAttribute('aria-current', 'true');
    if (scroll) {
      strip.scrollTo({
        left: selected.offsetLeft - (strip.clientWidth - selected.offsetWidth) / 2,
        behavior: motion.matches ? 'instant' : 'smooth',
      });
    }

    resetZoom();
    const { link, thumb, id } = results[index];
    rememberCollectionView({ photo: id });
    title.textContent = thumb.alt;
    metadata.textContent = [link.dataset.meta, (index + 1) + ' de ' + results.length].join(' · ');
    image.alt = thumb.alt;
    image.removeAttribute('srcset');
    if (link.dataset.large) {
      image.srcset = link.href + ' ' + link.dataset.previewWidth + 'w, ' +
        link.dataset.large + ' ' + link.dataset.largeWidth + 'w';
    }
    image.src = link.href;
    full.href = link.dataset.full;
    original.hidden = !link.dataset.original;
    if (link.dataset.original) original.href = link.dataset.original;
    else original.removeAttribute('href');
    previous.disabled = index === 0;
    next.disabled = index === results.length - 1;

    fade?.cancel();
    if (!motion.matches) {
      fade = image.animate(
        [{ opacity: .28 }, { opacity: 1 }],
        { duration: 240, easing: 'cubic-bezier(.22,1,.36,1)' },
      );
    }
  }

  function openPhoto(index, trigger) {
    if (index < 0 || index >= results.length) return;
    opener = trigger;
    const controls = document.createDocumentFragment();
    for (const [position, { thumb, date }] of results.entries()) {
      const button = document.createElement('button');
      button.type = 'button';
      button.dataset.index = position;
      button.setAttribute('aria-label', date ? thumb.alt + ', ' + date : thumb.alt);
      const thumbnail = document.createElement('img');
      thumbnail.alt = '';
      thumbnail.loading = 'lazy';
      thumbnail.decoding = 'async';
      thumbnail.src = thumb.getAttribute('src');
      button.append(thumbnail);
      controls.append(button);
    }
    strip.replaceChildren(controls);
    detail.showModal();
    showPhoto(index);
  }

  grid.classList.add('lumen-grid-enhanced');
  document.querySelector('.gallery-tools').hidden = false;
  const people = await loadLocalPeople();
  setupCollectionFilters(filterDetails.querySelector('form'), cards, (matches, count) => {
    results = matches;
    const included = new Set(matches);
    for (const card of cards) card.link.closest('figure').hidden = !included.has(card);
    filmstrip.disabled = !matches.length;
    document.querySelector('.gallery-empty').hidden = Boolean(matches.length);
    filterDetails.querySelector('summary').textContent = count ? 'Filtros (' + count + ')' : 'Filtros';
    const total = document.querySelector('.lumen-grid-title p');
    total.textContent = count ? matches.length + ' de ' + cards.length + ' fotos' :
      cards.length + (cards.length === 1 ? ' fotografía' : ' fotografías');
    if (detail.open) detail.close();
  }, people);

  grid.addEventListener('click', (event) => {
    const link = event.target.closest('.lumen-grid-photo');
    if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    openPhoto(results.indexOf(byLink.get(link)), link);
  });
  filmstrip.addEventListener('click', () => openPhoto(0, filmstrip));
  strip.addEventListener('click', (event) => {
    const button = event.target.closest('[data-index]');
    if (button) showPhoto(Number(button.dataset.index));
  });
  previous.addEventListener('click', () => showPhoto(active - 1));
  next.addEventListener('click', () => showPhoto(active + 1));
  detail.querySelector('.detail-close').addEventListener('click', () => detail.close());
  detail.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    const hadStripFocus = strip.contains(document.activeElement);
    showPhoto(active + (event.key === 'ArrowLeft' ? -1 : 1));
    if (hadStripFocus) selected.focus({ preventScroll: true });
  });
  detail.addEventListener('close', () => {
    fade?.cancel();
    image.removeAttribute('srcset');
    image.removeAttribute('src');
    strip.replaceChildren();
    selected = null;
    opener?.focus({ preventScroll: true });
  });

  const initialPhoto = new URLSearchParams(location.search).get('photo');
  if (initialPhoto) openPhoto(results.findIndex(({ id }) => id === initialPhoto), filmstrip);
}
