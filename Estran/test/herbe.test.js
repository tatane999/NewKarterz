import test from 'node:test'; import assert from 'node:assert/strict'; import { densite } from '../src/world/herbe.js';
test('l’herbe est complète quand le téléphone suit et s’éclaircit quand il peine', () => { assert.equal(densite(1), 1); assert.ok(Math.abs(densite(.55) - .35) < 1e-6); assert.ok(densite(.8) < 1 && densite(.8) > densite(.6)); assert.ok(densite(0) > .3 && densite(2) === 1); });
