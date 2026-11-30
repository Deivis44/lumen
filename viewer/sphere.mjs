const TURN_PER_PIXEL = .00255;
const DRIFT_RADIANS_PER_SECOND = .011;
const MAX_CONTEXT_TILES = 120;

export function createSphereViewer(THREE, renderer, overviewCamera, background) {
  const scene = new THREE.Scene();
  scene.background = background;
  const camera = overviewCamera.clone();
  const center = new THREE.Vector3();
  const origin = new THREE.Vector3();
  const headingDirection = new THREE.Vector3();
  const rotation = new THREE.Quaternion();
  const fromRotation = new THREE.Quaternion();
  const look = new THREE.Euler(0, 0, 0, 'YXZ');
  const ray = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  let tiles = [];
  let movement = [];
  let context = [];
  let orbitLines = [];
  let start;
  let duration;
  let drift = 0;
  let fov;
  let heading;
  let onExit;

  function resetLook() {
    if (onExit) return;
    look.set(heading.x, heading.y, 0, 'YXZ');
    fov = overviewCamera.fov;
  }

  function proxy(source) {
    const tile = new THREE.Mesh(source.geometry, source.material);
    tile.onBeforeRender = source.onBeforeRender;
    tile.userData = source.userData;
    tile.position.copy(source.position);
    tile.quaternion.copy(source.quaternion);
    tile.scale.copy(source.scale);
    scene.add(tile);
    return { tile, materialOpacity: tile.material.opacity, materialDepthWrite: tile.material.depthWrite };
  }

  function snapshot(source) {
    return { source, opacity: source.material.opacity };
  }

  function remove(entry) {
    const { tile, materialOpacity, materialDepthWrite } = entry;
    tile.material.opacity = materialOpacity;
    tile.material.depthWrite = materialDepthWrite;
    scene.remove(tile);
  }

  function clearContext() {
    for (const entry of context) remove(entry);
    for (const { line } of orbitLines) {
      scene.remove(line);
      line.material.dispose();
    }
    context = [];
    orbitLines = [];
  }

  function addLines(paths) {
    for (const source of paths) {
      const line = new THREE.LineLoop(source.geometry, source.material.clone());
      scene.add(line);
      orbitLines.push({ line, opacity: source.material.opacity });
    }
  }

  function close() {
    for (const entry of tiles) remove(entry);
    clearContext();
    tiles = [];
    movement = [];
    drift = 0;
    onExit = undefined;
  }

  function startFlight(previous, position) {
    origin.copy(previous.position);
    fromRotation.copy(previous.quaternion);
    camera.position.copy(origin);
    camera.quaternion.copy(fromRotation);
    center.copy(position);
    start = performance.now();
  }

  function planFlight() {
    rotation.setFromEuler(look);
    const travelMs = 920 + Math.min(300, origin.distanceTo(center) * 1.45);
    duration = Math.max(travelMs, fromRotation.angleTo(rotation) * 520);
  }

  function surface(source, target) {
    return target.copy(source.userData.clusterPos).add(source.userData.clusterOrbit.offset);
  }

  function recordMovement(tile, opacity, toPosition, toQuaternion) {
    movement.push({
      tile, fromPosition: tile.position.clone(), fromQuaternion: tile.quaternion.clone(),
      toPosition, toQuaternion, opacity,
    });
  }

  function open(meshes, position, firstPhotoId, overviewMeshes, paths, immediate = false) {
    const previous = tiles.length ? camera : overviewCamera;
    const visible = tiles.length ? tiles.map(({ tile }) => snapshot(tile)) :
      overviewMeshes.filter((mesh) => mesh.visible).map(snapshot);
    const previousById = new Map(visible.map((entry) => [entry.source.userData.photo.id, entry]));
    const selected = new Set(meshes.map((mesh) => mesh.userData.photo.id));
    startFlight(previous, position);
    const fromOverview = !tiles.length;
    close();
    if (fromOverview) addLines(paths);
    camera.fov = overviewCamera.fov;
    camera.updateProjectionMatrix();

    headingDirection.subVectors(center, origin);
    if (headingDirection.lengthSq() < 1) {
      headingDirection.set(0, 0, -1).applyQuaternion(fromRotation);
    }
    headingDirection.normalize();
    const direction = new THREE.Vector3();
    const pose = new THREE.Object3D();
    let best = -Infinity;
    for (const source of meshes) {
      const prior = previousById.get(source.userData.photo.id) ?? snapshot(source);
      const entry = proxy(prior.source);
      const { tile } = entry;
      const target = surface(source, new THREE.Vector3());
      pose.position.copy(target);
      pose.lookAt(center);
      recordMovement(tile, prior.opacity, target, pose.quaternion.clone());
      tiles.push(entry);

      direction.subVectors(target, center).normalize();
      const score = source.userData.photo.id === firstPhotoId ? Infinity : direction.dot(headingDirection);
      if (score > best) {
        best = score;
        heading = { x: Math.asin(direction.y), y: Math.atan2(-direction.x, -direction.z) };
      }
    }

    for (const { source, opacity } of visible) {
      if (selected.has(source.userData.photo.id) || opacity < .06) continue;
      context.push({ ...proxy(source), opacity });
      if (context.length === MAX_CONTEXT_TILES) break;
    }
    resetLook();
    planFlight();
    if (immediate) {
      camera.position.copy(center);
      camera.quaternion.copy(rotation);
      start -= duration;
    }
  }

  function exit(target, overviewMeshes, paths, done) {
    const selected = new Map(tiles.map((entry) => [entry.tile.userData.photo.id, entry.tile]));
    clearContext();
    addLines(paths);
    movement = [];
    onExit = done;
    startFlight(camera, target);
    look.set(0, 0, 0, 'YXZ');
    fov = overviewCamera.fov;

    for (const { tile } of tiles) tile.visible = false;
    for (const source of overviewMeshes) {
      const tile = selected.get(source.userData.photo.id);
      if (tile) {
        tile.visible = true;
        recordMovement(tile, tile.material.opacity, surface(source, new THREE.Vector3()), source.quaternion.clone());
      } else if (context.length < MAX_CONTEXT_TILES) {
        const entry = proxy(source);
        surface(source, entry.tile.position);
        context.push({ ...entry, opacity: 1 });
      }
    }
    planFlight();
  }

  function turn(dx, dy) {
    if (onExit) return;
    look.y += dx * TURN_PER_PIXEL;
    look.x = THREE.MathUtils.clamp(look.x + dy * TURN_PER_PIXEL, -1.38, 1.38);
  }

  function zoom(delta) {
    if (!onExit) fov = THREE.MathUtils.clamp(fov + delta, 33, 92);
  }

  function animatePhotos(progress) {
    const position = THREE.MathUtils.smoothstep(progress, 0, .98);
    const facing = THREE.MathUtils.smoothstep(progress, .08, .93);
    for (const { tile, fromPosition, fromQuaternion, toPosition, toQuaternion, opacity } of movement) {
      tile.position.lerpVectors(fromPosition, toPosition, position);
      tile.quaternion.slerpQuaternions(fromQuaternion, toQuaternion, facing);
      tile.material.opacity = THREE.MathUtils.lerp(opacity, 1, position);
      tile.material.depthWrite = tile.material.opacity > .98;
    }
    const alpha = onExit ? THREE.MathUtils.smoothstep(progress, .12, .94) :
      1 - THREE.MathUtils.smoothstep(progress, .15, .79);
    for (const { tile, opacity } of context) {
      tile.material.opacity = opacity * alpha;
      tile.material.depthWrite = alpha > .98 && opacity > .98;
      tile.visible = alpha > .015;
    }
    for (const { line, opacity } of orbitLines) line.material.opacity = opacity * alpha;
    if (progress === 1 && !onExit) {
      movement = [];
      clearContext();
    }
  }

  function render(now, dt, reduced, allowDrift) {
    const progress = reduced ? 1 : Math.min(1, (now - start) / duration);
    const eased = (1 - Math.cos(Math.PI * progress)) * .5;
    if (progress === 1 && !reduced && allowDrift && !onExit) {
      drift = THREE.MathUtils.lerp(drift, DRIFT_RADIANS_PER_SECOND, 1 - Math.exp(-dt / 550));
      look.y += drift * dt / 1000;
    } else {
      drift = 0;
    }
    rotation.setFromEuler(look);
    camera.position.lerpVectors(origin, center, eased);
    if (progress < 1) camera.quaternion.slerpQuaternions(fromRotation, rotation, eased);
    else if (reduced || onExit) camera.quaternion.copy(rotation);
    else camera.quaternion.slerp(rotation, 1 - Math.exp(-dt / 125));

    if (movement.length || onExit) animatePhotos(progress);

    const nextFov = reduced ? fov : THREE.MathUtils.lerp(camera.fov, fov, 1 - Math.exp(-dt / 130));
    if (camera.aspect !== overviewCamera.aspect || Math.abs(camera.fov - nextFov) > .05) {
      camera.aspect = overviewCamera.aspect;
      camera.fov = nextFov;
      camera.updateProjectionMatrix();
    }
    renderer.render(scene, camera);
    if (progress === 1 && onExit) {
      const done = onExit;
      close();
      done();
    }
  }

  function pick(clientX, clientY) {
    if (onExit) return;
    pointer.set(clientX / renderer.domElement.clientWidth * 2 - 1,
      1 - clientY / renderer.domElement.clientHeight * 2);
    ray.setFromCamera(pointer, camera);
    return ray.intersectObjects(tiles.map(({ tile }) => tile), false)[0]?.object.userData.photo;
  }

  return {
    open, close, exit, turn, zoom, render, pick, resetLook,
    get position() { return camera.position; },
    get active() { return tiles.length > 0; },
  };
}
