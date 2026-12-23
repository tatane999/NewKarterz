import test from 'node:test'; import assert from 'node:assert/strict'; import { niveauMusique, niveauAmbiance, AMBIANCES } from '../src/audio.js';
// Retour d'Antoine : le fond de mer (« le vent ») couvrait la musique de 6 dB.
const AVEC = { mer: ['titre', 'port', 'soir', 'match'], public: ['match', 'rival'], tempete_fond: ['tempete'], marais_fond: ['marais', 'festnoz', 'aube'] };
test('un fond d’ambiance reste au moins 10 dB sous la musique qu’il accompagne', () => { for (const a of AMBIANCES) for (const m of AVEC[a]) assert.ok(niveauAmbiance(a) <= niveauMusique(m) - 10, `${a} ${niveauAmbiance(a)} contre ${m} ${niveauMusique(m).toFixed(1)}`); });
