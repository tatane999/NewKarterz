// Les gens du quai : ils travaillent, discutent, se promènent, suivent Malo du regard et répondent quand on leur parle.
import * as THREE from 'three'; import { Heros, DEFS } from './heros.js'; import { A } from '../assets.js';
const L = [
  { n: 'nolwenn', titre: 'Nolwenn', p: [-12.6, .1], ry: -.9, i: 'idle', actes: ['wave', 'epaules', 'pensif'], mine: 'sourire', mots: [[[1, "Malo ! Ta crêpe refroidit.", 'joie', 'wave'], [0, "Gardez-la-moi. J'ai un but à mettre.", 'joie']], [[1, "File donc. Elle t'attend au bout du quai.", 'sourire', 'main_']]] },
  { n: 'gildas', titre: 'Gildas', p: [-6.2, 3.3], ry: -2.2, i: 'costaud', actes: ['vieux', 'epaules'], mine: 'calme', mots: [[[1, "La petite de la Digue est là depuis l'aube. Elle ne rate rien.", 'doute', 'talk'], [0, "Je sais. C'est pour ça que je viens.", 'defi']], [[1, "La mer est basse. Elle remontera, va.", 'calme', 'epaules']]] },
  { n: 'perig', titre: 'Perig', p: [1.5, -.6], ry: 1.2, i: 'idle', actes: ['ado', 'pensif'], mine: 'sourire', ronde: [[1.5, -.6], [9.4, 2.9], [3.4, 3.6], [-1.6, 1.6]], mots: [[[1, "Tu cours toujours, toi. Tu vas user les dalles.", 'joie', 'talk'], [0, "Elles sont là depuis trois cents ans, elles tiendront !", 'rire']], [[1, "Allez, file !", 'sourire', 'wave']]] },
];
const _s = new THREE.Sphere(new THREE.Vector3(), 1.4), _f = new THREE.Frustum(), _m = new THREE.Matrix4();
export class Habitants {
  constructor(T) { this.T = T; this.L = L.map((d, k) => { const h = new Heros(d.n, A[DEFS[d.n].data]); h.titre = d.titre; h.cam = T.R.cam; h.attente = d.i; h.phase = k * 1.7; T.S.add(h.root); return { ...d, h, k, vu: 0, t: 3 + k * 2, e: 0, d: 99, acc: 0 }; }); this.pose(1); }
  pose(on) { this.on = on; this.proche = null; for (const f of this.L) { f.h.root.visible = !!on; if (on) { f.h.pose_(f.p[0], 0, f.p[1], f.ry); f.h.mine(f.mine); f.h.act = null; f.e = 0; f.parle = 0; } } }
  maj(dt) {
    const T = this.T, m = T.M.root.position, Q = T.P.u.uPieds.value; if (!this.on) { for (let i = 3; i < 6; i++) Q[i].w = 0; return; } _f.setFromProjectionMatrix(_m.multiplyMatrices(T.R.cam.projectionMatrix, T.R.cam.matrixWorldInverse)); this.proche = null;
    for (const f of this.L) {
      const h = f.h, p = h.root.position; f.d = Math.hypot(p.x - m.x, p.z - m.z); if (!this.proche || f.d < this.proche.d) this.proche = f; Q[3 + f.k].set(p.x, 0, p.z, .42); if (!f.parle) {
        if (f.ronde && !h.act) { const w = f.ronde[f.e]; if (f.d < 1.5) h.vit = Math.max(0, h.vit - dt * 5); else if (f.pause > 0) { f.pause -= dt; h.vit = Math.max(0, h.vit - dt * 3); } else if (T.marche(h, w[0], w[1], 1.15, dt) || Math.hypot(p.x - w[0], p.z - w[1]) < .3) { f.e = (f.e + 1) % f.ronde.length; if (f.e % 2) f.pause = 2.5; } }
        h.regard = f.d < 5 ? T.M.os(4, f.r ||= new THREE.Vector3()) : null; f.t -= dt; if (f.t < 0 && h.vit < .05) { f.t = 5 + Math.random() * 6; h.joue(f.actes[Math.random() * f.actes.length | 0], { fin: .4, fout: .5, haut: 1 }); }
      }
      _s.center.set(p.x, .9, p.z); const c = _s.center.distanceTo(T.R.cam.position), vu = c < 48 && _f.intersectsSphere(_s); h.root.visible = vu; f.acc += dt; if (vu && (c < 14 || (T.nImg || 0) % 2 === f.k % 2)) { h.maj(Math.min(.06, f.acc)); f.acc = 0; } else if (!vu) f.acc = 0;
    }
  }
}
