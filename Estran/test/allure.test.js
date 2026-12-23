import test from 'node:test'; import assert from 'node:assert/strict'; import { allure } from '../src/chars/allure.js';
test("chaque joueur de complément a une attitude, quel que soit son numéro", () => {
  for (const h of [0, 1, 97, -1, -12345, 2 ** 31, 2 ** 31 + 77, 2 ** 32 - 1, 3987654321]) for (const broad of [1, 1.2]) { const a = allure({ broad }, h); for (const k of ['a', 'b', 'g']) assert.equal(typeof a[k], 'string', h + ' ' + k); for (const k of ['r', 'v', 't', 's']) assert.ok(Number.isFinite(a[k])); assert.ok(a.r > 0 && a.v > 0); }
});
