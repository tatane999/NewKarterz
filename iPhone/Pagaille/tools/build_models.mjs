// node tools/build_models.mjs  -> js/models.js
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
import { build, pack } from './sdf.mjs'; import { allege } from './allege.mjs'; import { heroes, monstres, boss } from './persos.mjs';
const dir = path.dirname(fileURLToPath(import.meta.url)); let props = []; try { props = (await import('./decor.mjs')).props; } catch (e) { if (e.code !== 'ERR_MODULE_NOT_FOUND') throw e; }
const FIN = new Set(['etoile', 'piece', 'coeur', 'gemme', 'aimant', 'carotte', 'banane', 'piment', 'eclair', 'botte', 'gant', 'horloge', 'trefle', 'couronne', 'moulin', 'jarre', 'kart', 'dragonnet', 'mouton']); // objets vus de près
const only = process.argv[2]; const t0 = Date.now(), out = [];
for (const d of [...heroes, ...monstres, ...boss, ...props]) { if (only && !only.split(',').includes(d.name)) continue; const t = Date.now(), m = build(d), brut = m.I.length / 3; if (!process.env.BRUT) allege(m, heroes.includes(d) ? .6 : boss.includes(d) ? .6 : monstres.includes(d) ? .46 : FIN.has(d.name) ? .72 : .45, heroes.includes(d) || FIN.has(d.name) ? .006 : .012); out.push(m); console.log(d.name.padEnd(14), String(m.V.length).padStart(6), 'sommets', String(m.I.length / 3).padStart(6), 'tri (brut', brut + ', ombre', (m.L?.length || 0) / 3 + ')', Date.now() - t, 'ms'); }
const { head, bin } = pack(out); const f = path.join(dir, only ? '../js/models_test.js' : '../js/models.js');
fs.writeFileSync(f, '// Généré par tools/build_models.mjs — ne pas modifier à la main.\nexport const MODEL_HEAD=[\n' + head.map(h => JSON.stringify(h, (k, v) => typeof v === 'number' ? +v.toFixed(4) : v)).join(',\n') + '\n];\nexport const MODEL_B64="' + Buffer.from(bin).toString('base64') + '";\n');
console.log(out.length, 'modèles', (bin.length / 1024).toFixed(0), 'Ko', Date.now() - t0, 'ms');
