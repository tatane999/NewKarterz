// Chaque monde est fabriqué une fois, puis gardé (les deux derniers visités) : on passe de l'un à l'autre sans attendre.
import { makePort } from './port.js'; import { makeMarais } from './marais.js'; import { poseMarais } from '../story/eaux.js'; import { ZONES, zoneOk } from './lieux.js';
Object.assign(ZONES.port, { fab: () => makePort(), pose: (W, J, d) => W.setTide(d.maree) }); Object.assign(ZONES.marais, { fab: () => makeMarais(), pose: poseMarais });
export function monde(app, z) { const M = app.mondes ||= new Map(); z = zoneOk(z); let W = M.get(z); if (W) { M.delete(z); M.set(z, W); return W; } W = ZONES[z].fab(); W.z = z; M.set(z, W); while (M.size > 2) { const [k, o] = M.entries().next().value; M.delete(k); o.root.removeFromParent(); o.dispose?.(); } return W; }
export const pret = (app, z) => !!app.mondes?.has(z);
export { ZONES };
