export const FRAME_MS = 1000 / 60;

// Preserve the existing 60 Hz tuning while integrating shorter or longer frames.
export function timeFactor(amountAt60Hz, elapsedMs) {
  return 1 - (1 - amountAt60Hz) ** (elapsedMs / FRAME_MS);
}

export function advanceMomentum(position, velocity, target, elapsedMs, smoothing, retention) {
  let remaining = elapsedMs;
  while (remaining > 0.01) {
    const step = Math.min(remaining, FRAME_MS);
    const scale = step / FRAME_MS;
    velocity.lerp(target, timeFactor(smoothing, step));
    position.addScaledVector(velocity, scale);
    target.multiplyScalar(retention ** scale);
    remaining -= step;
  }
}

export function wheelPixels(delta, mode, viewportHeight) {
  // WheelEvent deltaMode values are pixels, lines and pages.
  if (mode === 1) return delta * 16;
  if (mode === 2) return delta * viewportHeight;
  return delta;
}
