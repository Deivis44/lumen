export function setupPhotoZoom(dialog, onZoom) {
  const stage = dialog.querySelector('.detail-stage');
  const image = stage.querySelector('img');
  const minus = dialog.querySelector('.detail-zoom-out');
  const plus = dialog.querySelector('.detail-zoom-in');
  const pointers = new Map();
  let scale = 1;
  let x = 0;
  let y = 0;

  function draw() {
    const ratio = Math.min(image.clientWidth / image.naturalWidth, image.clientHeight / image.naturalHeight);
    const maxX = Math.max(0, ((image.naturalWidth * ratio || image.clientWidth) * scale - stage.clientWidth) / 2);
    const maxY = Math.max(0, ((image.naturalHeight * ratio || image.clientHeight) * scale - stage.clientHeight) / 2);
    x = Math.max(-maxX, Math.min(maxX, x));
    y = Math.max(-maxY, Math.min(maxY, y));
    image.style.transform = scale === 1 ? '' : `translate(${x}px, ${y}px) scale(${scale})`;
    stage.classList.toggle('zoomed', scale > 1);
    minus.disabled = scale === 1;
    plus.disabled = scale === 4;
  }

  function zoom(next, clientX, clientY) {
    const target = Math.min(4, Math.max(1, next));
    if (clientX !== undefined) {
      const bounds = stage.getBoundingClientRect();
      const anchorX = clientX - bounds.left - bounds.width / 2;
      const anchorY = clientY - bounds.top - bounds.height / 2;
      x = anchorX - (anchorX - x) * target / scale;
      y = anchorY - (anchorY - y) * target / scale;
    } else {
      x *= target / scale;
      y *= target / scale;
    }
    scale = target;
    draw();
    onZoom(scale);
  }

  function reset() {
    pointers.clear();
    scale = 1;
    x = 0;
    y = 0;
    draw();
  }

  minus.addEventListener('click', () => zoom(scale / 1.5));
  plus.addEventListener('click', () => zoom(scale * 1.5));
  stage.addEventListener('wheel', (event) => {
    event.preventDefault();
    const delta = event.deltaY * (event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? stage.clientHeight : 1);
    zoom(scale * Math.exp(-delta * .002), event.clientX, event.clientY);
  }, { passive: false });
  stage.addEventListener('dblclick', (event) => zoom(scale > 1 ? 1 : 2, event.clientX, event.clientY));
  stage.addEventListener('pointerdown', (event) => {
    if (event.button !== 0 || pointers.size >= 2) return;
    stage.setPointerCapture(event.pointerId);
    pointers.set(event.pointerId, [event.clientX, event.clientY]);
  });
  stage.addEventListener('pointermove', (event) => {
    const previous = pointers.get(event.pointerId);
    if (!previous) return;
    const [px, py] = previous;
    const { clientX, clientY } = event;
    pointers.set(event.pointerId, [clientX, clientY]);
    if (pointers.size === 2) {
      const [, [ox, oy]] = [...pointers].find(([id]) => id !== event.pointerId);
      const lastDistance = Math.hypot(px - ox, py - oy);
      if (lastDistance) {
        const distance = Math.hypot(clientX - ox, clientY - oy);
        zoom(scale * distance / lastDistance, (clientX + ox) / 2, (clientY + oy) / 2);
      }
    } else if (scale > 1) {
      x += clientX - px;
      y += clientY - py;
      draw();
    }
  });
  for (const event of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    stage.addEventListener(event, ({ pointerId }) => pointers.delete(pointerId));
  }
  image.addEventListener('load', draw);
  window.addEventListener('resize', () => { if (dialog.open) draw(); });
  dialog.addEventListener('close', reset);
  return reset;
}
