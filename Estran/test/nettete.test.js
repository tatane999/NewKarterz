import test from 'node:test'; import assert from 'node:assert/strict'; import { Nettete } from '../src/nettete.js';
// Un téléphone imité : la carte graphique coûte a + b·k² ms, l'écran bat à 60 Hz, le système peut plafonner à 30.
const rng = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
function joue({ a, b, cap = 0, s = 40, change }) { const N = new Nettete(), r = rng(7); let t = 0, bas = 0, n = 0, som = 0; const V = 1000 / 60; while (t < s * 1000) { if (change && t > s * 500) { cap = change.cap ?? cap; b = change.b ?? b; } const c = a + b * N.k * N.k; let dt = Math.max(cap ? 2 * V : V, Math.ceil(c / V - .02) * V); if (r() < .02) dt += V; dt += (r() - .5) * .8; t += dt; N.image(dt / 1000); if (t > s * 750) { bas = Math.max(bas, N.k); n++; som += dt; } } return { k: N.k, ms: som / n, N }; }
test('téléphone rapide mais plafonné à 30 images/s : l’image reste nette', () => { const q = joue({ a: 3, b: 6, cap: 30 }); assert.ok(q.k > .97, 'netteté ' + q.k); assert.equal(q.N.plafond, true); });
test('téléphone rapide à 60 : pleine netteté', () => { assert.ok(joue({ a: 3, b: 8 }).k > .97); });
test('carte graphique trop lente : la netteté baisse jusqu’à tenir 60', () => { const q = joue({ a: 5, b: 22 }); assert.ok(q.k < .8 && q.k > .55, 'netteté ' + q.k); assert.ok(q.ms < 19, 'ms ' + q.ms); });
test('impossible de tenir 60 même flou : on préfère 30 images nettes', () => { const q = joue({ a: 18, b: 10 }); assert.ok(q.k > .85, 'netteté ' + q.k); assert.ok(q.ms < 38); });
test('l’économie d’énergie s’active puis se coupe en jeu', () => { assert.ok(joue({ a: 3, b: 6, change: { cap: 30 } }).k > .97); const q = joue({ a: 3, b: 6, cap: 30, change: { cap: 0 } }); assert.ok(q.k > .97 && !q.N.plafond); });
test('ça chauffe : la netteté cède en cours de route', () => { const q = joue({ a: 4, b: 8, change: { b: 20 }, s: 60 }); assert.ok(q.k < .85 && q.ms < 19, q.k + ' ' + q.ms); });
