// Chaque monde est fabriqué une fois, puis gardé (les deux derniers visités) : on passe de l'un à l'autre sans attendre.
import { makePort } from './port.js'; import { makeMarais } from './marais.js'; import { poseMarais } from '../story/eaux.js'; import { ZONES, zoneOk } from './lieux.js'; import { prepare } from './decor.js';
Object.assign(ZONES.port, { fab: async p => makePort(await prepare('port', p)), pose: (W, J, d) => W.setTide(d.maree) }); Object.assign(ZONES.marais, { fab: async p => { await prepare('marais', p); return makeMarais(); }, pose: poseMarais });
export async function monde(app, z, prog) {
  const M = app.mondes ||= new Map(); z = zoneOk(z); let W = M.get(z); if (W) { M.delete(z); M.set(z, W); return W; }
  const E = app.mondesEnCours ||= {}; W = await (E[z] ||= ZONES[z].fab(prog).then(w => { w.z = z; M.set(z, w); delete E[z]; return w; }, e => { delete E[z]; throw e; }));
  while (M.size > 2) { const [k, o] = M.entries().next().value; M.delete(k); o.root.removeFromParent(); o.dispose?.(); } return W;
}
export const pret = (app, z) => !!app.mondes?.has(z);
export { ZONES };
