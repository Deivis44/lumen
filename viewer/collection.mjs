export const colors = new Map([
  ['red', ['Rojo', '#c0392b', 15]], ['orange', ['Naranja', '#d98032', 45]],
  ['yellow', ['Amarillo', '#d8c037', 70]], ['green', ['Verde', '#3f9d57', 160]],
  ['cyan', ['Cian', '#3fb0b0', 195]], ['blue', ['Azul', '#3f6fb0', 255]],
  ['purple', ['Violeta', '#7d52b0', 290]], ['magenta', ['Magenta', '#b04897', 345]],
  ['neutral', ['Neutro', '#8a8a8a', 360]],
]);

export const orientations = new Map([
  ['Landscape', 'Horizontal'], ['Portrait', 'Vertical'], ['Square', 'Cuadrada'],
]);

export function colorFamily(hex) {
  const value = parseInt(hex.slice(1), 16);
  const r = ((value >> 16) & 255) / 255;
  const g = ((value >> 8) & 255) / 255;
  const b = (value & 255) / 255;
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const delta = max - min;
  if (!delta || delta / (1 - Math.abs(max + min - 1)) < .18) return 'neutral';
  const sector = max === r ? (g - b) / delta : max === g ? 2 + (b - r) / delta : 4 + (r - g) / delta;
  const hue = (sector * 60 + 360) % 360;
  if (hue >= 345) return 'red';
  for (const [name, [, , limit]] of colors) {
    if (hue < limit) return name;
  }
}

export function orientation(photo) {
  const ratio = photo.width / photo.height;
  return ratio < .9 ? 'Portrait' : ratio > 1.15 ? 'Landscape' : 'Square';
}

const datePattern = /^\d{4}-\d{2}-\d{2}$/;
const filterKeys = ['color', 'orientation', 'camera', 'from', 'to'];
const viewKeys = ['axis', 'sphere', 'photo'];

export function collectionViewUrl(href, source = location.href) {
  const url = new URL(href, location.href);
  const params = new URL(source, location.href).searchParams;
  for (const key of [...filterKeys, ...viewKeys]) {
    url.searchParams.delete(key);
    for (const value of params.getAll(key)) url.searchParams.append(key, value);
  }
  return url;
}

export function syncCollectionLinks() {
  for (const link of document.querySelectorAll('[data-lumen-mode]')) {
    link.href = collectionViewUrl(link.href);
  }
}

export function rememberCollectionView(values) {
  const url = new URL(location.href);
  for (const [key, value] of Object.entries(values)) {
    if (value) url.searchParams.set(key, value);
    else url.searchParams.delete(key);
  }
  if (url.href !== location.href) history.replaceState(history.state, '', url);
  syncCollectionLinks();
}

const peopleKey = 'lumen:people-key';
const peopleSelection = 'lumen:people-filter';
const validPeopleKey = /^[A-Za-z0-9_-]{32,110}$/;

function privateSessionGet(key) {
  try { return sessionStorage.getItem(key); } catch { return null; }
}

function privateSessionSet(key, value) {
  try { sessionStorage.setItem(key, value); } catch { /* Optional across views. */ }
}

export async function loadLocalPeople() {
  if (!['127.0.0.1', 'localhost'].includes(location.hostname)) return null;
  window.addEventListener('hashchange', () => {
    const fragment = new URLSearchParams(location.hash.slice(1));
    if (validPeopleKey.test(fragment.get('people') ?? '')) location.reload();
  });
  const url = new URL(location.href);
  const fragment = new URLSearchParams(url.hash.slice(1));
  const provided = fragment.get('people');
  if (provided !== null) {
    fragment.delete('people');
    url.hash = fragment.toString();
    history.replaceState(history.state, '', url);
  }
  if (provided && validPeopleKey.test(provided)) privateSessionSet(peopleKey, provided);
  const key = provided || privateSessionGet(peopleKey);
  if (!key || !validPeopleKey.test(key)) return null;
  try {
    const response = await fetch('/__lumen/people', {
      headers: { Authorization: 'Bearer ' + key },
      cache: 'no-store',
      redirect: 'error',
    });
    if (response.ok) return await response.json();
  } catch { /* Keep the rest of the collection available. */ }
  return { labels: {}, unavailable: true };
}

export function setupCollectionFilters(form, entries, update, localPeople = null) {
  const dates = entries.map(({ date }) => date).filter((date) => datePattern.test(date)).sort();
  const people = new Map();
  if (localPeople) {
    for (const [id, labels] of Object.entries(localPeople.labels)) {
      for (const label of labels) {
        if (!people.has(label)) people.set(label, new Set());
        people.get(label).add(id);
      }
    }
  }
  const person = form.elements.person;
  for (const label of [...people.keys()].sort((a, b) => a.localeCompare(b, 'es'))) {
    person.add(new Option(label, label));
  }
  person.closest('[data-people-picker]').hidden = !people.size;
  const status = form.querySelector('.people-status');
  if (localPeople?.unavailable || localPeople?.skipped || localPeople && !people.size) {
    status.hidden = false;
    if (localPeople.unavailable) status.textContent = 'La vista privada de Personas no está disponible.';
    else if (localPeople.skipped) status.textContent = 'Algunos archivos XMP no se pudieron leer.';
    else status.textContent = 'Todavía no hay caras etiquetadas en el álbum de digiKam.';
  }

  const cameras = new Set(entries.map(({ camera }) => camera).filter(Boolean));
  const camera = form.elements.camera;
  for (const name of [...cameras].sort()) camera.add(new Option(name, name));
  camera.closest('label').hidden = !cameras.size;
  const from = form.elements.from;
  const to = form.elements.to;
  for (const input of [from, to]) {
    input.closest('label').hidden = !dates.length;
    if (dates.length) {
      input.min = dates[0];
      input.max = dates.at(-1);
    }
  }

  const colorKeys = new Set(entries.map((entry) => entry.color));
  const orientationKeys = new Set(entries.map((entry) => entry.orientation));
  const buttons = [];
  for (const [key, labels, present] of [
    ['color', colors, colorKeys], ['orientation', orientations, orientationKeys],
  ]) {
    const group = form.querySelector('[data-facet="' + key + '"]');
    const choices = group.querySelector('div');
    group.hidden = present.size < 2;
    if (group.hidden) continue;
    for (const [value, label] of labels) {
      if (!present.has(value)) continue;
      const button = document.createElement('button');
      button.type = 'button';
      button.setAttribute('aria-pressed', 'false');
      button.textContent = key === 'color' ? label[0] : label;
      if (key === 'color') button.style.setProperty('--swatch', label[1]);
      const choice = { key, value, button };
      buttons.push(choice);
      button.addEventListener('click', () => {
        button.setAttribute('aria-pressed', String(button.getAttribute('aria-pressed') !== 'true'));
        apply(true);
      });
      choices.append(button);
    }
  }

  function apply(writeUrl) {
    const enabled = buttons.filter(({ button }) => button.getAttribute('aria-pressed') === 'true');
    const active = { color: new Set(), orientation: new Set() };
    for (const { key, value } of enabled) active[key].add(value);
    const start = from.value;
    const end = to.value;
    const lower = start && end && start > end ? end : start;
    const upper = start && end && start > end ? start : end;
    const personPhotos = people.get(person.value);
    const count = enabled.length + Number(Boolean(camera.value)) + Number(Boolean(lower || upper)) + Number(Boolean(personPhotos));
    const matches = entries.filter((entry) =>
      (!active.color.size || active.color.has(entry.color)) &&
      (!active.orientation.size || active.orientation.has(entry.orientation)) &&
      (!camera.value || entry.camera === camera.value) &&
      (!personPhotos || personPhotos.has(entry.id)) &&
      (!lower && !upper || entry.date && (!lower || entry.date >= lower) && (!upper || entry.date <= upper))
    );

    if (writeUrl) {
      const url = new URL(location.href);
      for (const key of filterKeys) url.searchParams.delete(key);
      for (const { key, value } of enabled) url.searchParams.append(key, value);
      for (const [key, value] of [['camera', camera.value], ['from', lower], ['to', upper]]) {
        if (value) url.searchParams.set(key, value);
      }
      history.replaceState(history.state, '', url);
      if (localPeople) privateSessionSet(peopleSelection, person.value);
    }
    syncCollectionLinks();
    form.querySelector('output').textContent = matches.length + ' de ' + entries.length + ' fotos';
    form.querySelector('[data-clear-filters]').disabled = !count;
    update(matches, count, writeUrl);
  }

  function readUrl() {
    const params = new URLSearchParams(location.search);
    for (const { key, value, button } of buttons) {
      button.setAttribute('aria-pressed', String(params.getAll(key).includes(value)));
    }
    camera.value = cameras.has(params.get('camera')) ? params.get('camera') : '';
    const saved = localPeople ? privateSessionGet(peopleSelection) : null;
    person.value = people.has(saved) ? saved : '';
    for (const input of [from, to]) {
      const value = params.get(input.name);
      input.value = dates.length && datePattern.test(value) ? value : '';
    }
    apply(false);
  }

  form.addEventListener('submit', (event) => event.preventDefault());
  form.addEventListener('change', () => apply(true));
  form.querySelector('[data-clear-filters]').addEventListener('click', () => {
    form.reset();
    for (const { button } of buttons) button.setAttribute('aria-pressed', 'false');
    apply(true);
  });
  window.addEventListener('popstate', readUrl);
  readUrl();
}
