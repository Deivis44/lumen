const TAU = 2 * Math.PI;
const GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5));
const ORBIT_SPEED = .017;
const ORBIT_HEIGHT = .77;
const ORBIT_DEPTH = Math.sqrt(1 - ORBIT_HEIGHT ** 2);

export function createConstellation(THREE, scene, panel, selectGroup) {
  const plot = panel.querySelector('.constellation-map-plot');
  const ink = plot.querySelector('canvas');
  const context = ink.getContext('2d');
  const buttons = plot.querySelector('.constellation-map-groups');
  const marker = plot.querySelector('.constellation-position');
  const wide = matchMedia('(min-width: 900px)');
  const origin = new THREE.Vector3(0, 0, -85);
  const paths = [];
  const byKey = new Map();
  const pins = new Map();
  let span = 1;
  let clock = 0;
  let lastMap = -Infinity;
  let selected;
  let allowed = new Set();

  const arrangePanel = () => { panel.open = wide.matches; };
  arrangePanel();
  wide.addEventListener('change', arrangePanel);
  panel.addEventListener('toggle', () => { lastMap = -Infinity; });

  function coordinates(x, z) {
    return [50 + 41 * x / span, 50 + 41 * (z - origin.z) / span];
  }

  function updatePinCoordinates() {
    for (const [key, pin] of pins) {
      const { center } = byKey.get(key);
      const [x, y] = coordinates(center.x, center.z);
      pin.style.left = x + '%';
      pin.style.top = y + '%';
    }
  }

  function drawPaths() {
    const { width, height } = ink;
    const light = document.documentElement.dataset.lumenTheme === 'light';
    context.clearRect(0, 0, width, height);
    context.lineWidth = 1.4;
    context.strokeStyle = light ? 'rgba(0, 0, 0, .27)' : 'rgba(255, 255, 255, .36)';
    for (const { radius, line, keys } of paths) {
      line.visible = !panel.hidden && keys.some((key) => allowed.has(key));
      line.material.color.set(light ? 0x515151 : 0xd0d0d0);
      if (!line.visible) continue;
      context.beginPath();
      context.ellipse(width / 2, height / 2, width * .41 * radius / span,
        height * .41 * radius * ORBIT_DEPTH / span, 0, 0, TAU);
      context.stroke();
    }
  }
  document.addEventListener('lumen:themechange', drawPaths);

  function layout(groups, label) {
    for (const { line } of paths) {
      scene.remove(line);
      line.geometry.dispose();
      line.material.dispose();
    }
    paths.length = 0;
    byKey.clear();
    pins.clear();
    buttons.replaceChildren();
    clock = 0;

    const ordered = [...groups].sort((a, b) => b[1].length - a[1].length);
    if (!ordered.length) return;
    const radiusFor = (size) => Math.min(118, Math.max(18, 13 + Math.sqrt(size) * 5.5));
    const [coreKey, coreMeshes] = ordered[0];
    const coreRadius = radiusFor(coreMeshes.length);
    let orbitRadius = coreRadius;
    let furthest = coreRadius;

    function add([key, meshes], radius, angle, central = false) {
      const center = new THREE.Vector3(
        Math.cos(angle) * radius,
        Math.sin(angle) * radius * ORBIT_HEIGHT,
        origin.z + Math.sin(angle) * radius * ORBIT_DEPTH,
      );
      const group = { center, start: center.clone(), offset: new THREE.Vector3(), radius, angle, central };
      byKey.set(key, group);
      const shell = radiusFor(meshes.length);
      meshes.forEach((mesh, index) => {
        const y = .93 * (1 - 2 * (index + .5) / meshes.length);
        const horizontal = Math.sqrt(1 - y ** 2);
        const azimuth = index * GOLDEN_ANGLE - .48;
        mesh.userData.clusterPos.set(
          center.x + Math.sin(azimuth) * horizontal * shell,
          center.y + y * shell,
          center.z - Math.cos(azimuth) * horizontal * shell,
        );
        mesh.userData.shareGroupKey = key;
        mesh.userData.clusterOrbit = group;
      });

      const pin = document.createElement('button');
      pin.type = 'button';
      pin.className = 'constellation-pin';
      pin.dataset.central = String(central);
      pin.setAttribute('aria-pressed', 'false');
      pin.setAttribute('aria-label', label(key, meshes.length));
      pin.title = label(key, meshes.length);
      pin.onclick = () => {
        selectGroup(key);
        if (!wide.matches) {
          panel.open = false;
          panel.querySelector('summary').focus();
        }
      };
      pins.set(key, pin);
      buttons.append(pin);
    }

    add([coreKey, coreMeshes], 0, 0, true);
    const satellites = ordered.slice(1);
    for (let index = 0; index < satellites.length; index += 6) {
      const set = satellites.slice(index, index + 6);
      const largest = Math.max(...set.map(([, meshes]) => radiusFor(meshes.length)));
      orbitRadius += largest + 37;
      const ring = index / 6;
      set.forEach((entry, i) => add(entry, orbitRadius, -.27 + i * TAU / set.length + ring * .48));
      const points = [];
      for (let sample = 0; sample < 96; sample++) {
        const angle = TAU * sample / 96;
        points.push(new THREE.Vector3(Math.cos(angle) * orbitRadius,
          Math.sin(angle) * orbitRadius * ORBIT_HEIGHT,
          origin.z + Math.sin(angle) * orbitRadius * ORBIT_DEPTH));
      }
      const line = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(points),
        new THREE.LineBasicMaterial({ transparent: true, opacity: .28, depthWrite: false }));
      scene.add(line);
      paths.push({ radius: orbitRadius, line, keys: set.map(([key]) => key) });
      furthest = orbitRadius + largest;
      orbitRadius = furthest;
    }
    span = furthest;
    updatePinCoordinates();
  }

  function sync(visibleCounts, active, label) {
    allowed = new Set(visibleCounts.keys());
    selected = active;
    for (const [key, pin] of pins) {
      pin.hidden = !allowed.has(key);
      pin.setAttribute('aria-pressed', String(key === selected));
      if (!pin.hidden) {
        const name = label(key, visibleCounts.get(key));
        pin.title = name;
        pin.setAttribute('aria-label', name);
      }
    }
    drawPaths();
  }

  function tick(now, dt, cameraPosition, rotate) {
    if (rotate && dt) {
      clock += dt / 1000 * ORBIT_SPEED;
      for (const group of byKey.values()) {
        if (group.central) continue;
        const angle = group.angle + clock * 96 / Math.max(96, group.radius);
        group.center.set(
          Math.cos(angle) * group.radius,
          Math.sin(angle) * group.radius * ORBIT_HEIGHT,
          origin.z + Math.sin(angle) * group.radius * ORBIT_DEPTH,
        );
        group.offset.subVectors(group.center, group.start);
      }
    }
    if (panel.hidden || !panel.open || now - lastMap < 90) return;
    lastMap = now;
    updatePinCoordinates();
    const [x, y] = coordinates(cameraPosition.x, cameraPosition.z);
    marker.style.left = THREE.MathUtils.clamp(x, 4, 96) + '%';
    marker.style.top = THREE.MathUtils.clamp(y, 5, 95) + '%';
  }

  function show(visible) {
    panel.hidden = !visible;
    for (const { line, keys } of paths) {
      line.visible = visible && keys.some((key) => allowed.has(key));
    }
  }

  function extendBounds(box) {
    const rings = paths.filter(({ line }) => line.visible);
    if (!rings.length) return;
    const radius = rings.at(-1).radius;
    box.expandByPoint(new THREE.Vector3(-radius, -radius * ORBIT_HEIGHT, origin.z - radius * ORBIT_DEPTH));
    box.expandByPoint(new THREE.Vector3(radius, radius * ORBIT_HEIGHT, origin.z + radius * ORBIT_DEPTH));
  }

  return {
    layout, sync, tick, show, extendBounds, get: (key) => byKey.get(key),
    get visiblePaths() { return paths.filter(({ line }) => line.visible).map(({ line }) => line); },
  };
}
