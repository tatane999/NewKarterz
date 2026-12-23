// La tranche éclaircit l'ombre de la peau en remplaçant un passage de l'ombrage du jeu : si ce passage change, il faut le savoir tout de suite.
import test from 'node:test'; import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs';
test("l'ombre de la peau reste réglable par la tranche", () => { const lis = f => readFileSync(new URL(f, import.meta.url), 'utf8'), m = lis('../src/slice/acteur.js').match(/OMBRE_PEAU = \/(.*)\/;/); assert.ok(m); assert.equal(lis('../src/chars/matieres.js').split(new RegExp(m[1])).length, 2); });
