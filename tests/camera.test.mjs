import assert from 'node:assert/strict';
import test from 'node:test';
import { Vector3 } from '../viewer/vendor/three.module.min.js';
import { FRAME_MS, advanceMomentum, timeFactor, wheelPixels } from '../viewer/camera.mjs';

const rates = [30, 60, 120];

test('focus reaches the same position after 900 ms at each refresh rate', () => {
  const reference = timeFactor(0.055, 900);
  for (const rate of rates) {
    let position = 0;
    for (let frame = 0; frame < rate * 0.9; frame++) {
      position += (1 - position) * timeFactor(0.055, 1000 / rate);
    }
    assert.ok(Math.abs(position - reference) < 1e-12);
  }
  assert.ok(Math.abs(timeFactor(0.055, FRAME_MS) - 0.055) < 1e-12);
});

test('released momentum has a comparable stopping distance at each refresh rate', () => {
  function travel(rate) {
    const position = new Vector3();
    const velocity = new Vector3();
    const target = new Vector3(2.6, -0.8, 0.5);
    for (let frame = 0; frame < 2 * rate; frame++) {
      advanceMomentum(position, velocity, target, 1000 / rate, 0.085, 0.9);
    }
    assert.ok(velocity.length() < 0.001);
    return position.length();
  }

  const reference = travel(60);
  for (const rate of rates) {
    const distance = travel(rate);
    assert.ok(Math.abs(distance / reference - 1) < 0.08, `${rate} Hz: ${distance}`);
  }
});

test('wheel distance normalizes lines and pages', () => {
  assert.equal(wheelPixels(96, 0, 800), wheelPixels(6, 1, 800));
  assert.equal(wheelPixels(-2, 2, 800), -1600);
});
