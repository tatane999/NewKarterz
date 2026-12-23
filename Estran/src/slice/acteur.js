// Les acteurs de la tranche sont les personnages du jeu (src/chars), branchés sur la lumière, les ombres et la brume de la tranche.
import * as THREE from 'three'; import { U, VIF } from './rendu.js'; import { G, FOG_GLSL } from '../gfx/core.js'; import { Character } from '../chars/character.js'; import { MINES } from './visage.js'; import { Clips } from '../chars/anim.js'; import { PLAYERS } from '../data/players.js'; import { KITS } from '../data/teams.js';
// une seule horloge, un seul soleil : les réglages communs des personnages deviennent ceux de la tranche
Object.assign(G, { uTime: U.uT, uSun: U.uSun, uSunCol: U.uSunC, uKeyC: U.uKeyC, uKeyP: U.uKeyP, uRes: U.uRes, uShadowMap: U.uSfT, uShadowMat: U.uSfM, uSvMap: U.uSvT, uSvMat: U.uSvM, uSvOn: U.uSvOn });
// la brume du port ; pendant la technique, le décor s'éteint mais les acteurs restent lisibles
const BRUME = /* glsl */`
uniform vec3 uFog,uFog2,uTon; uniform vec2 uFogR; uniform float uDim;
vec3 applyFog(vec3 c, vec3 w, vec3 cam, vec3 sun){ c*=uTon*mix(1.,.62,uDim); vec3 d=w-cam; float l=length(d), f=smoothstep(uFogR.x,uFogR.y,l); f=1.-exp(-f*1.9); float s=pow(max(dot(d/l,normalize(vec3(sun.x,.12,sun.z))),0.),5.); return mix(c,mix(uFog,uFog2,s*.75)*uTon,f*.92*(1.-uDim)); }`;
const C = '#ffd9bd', B = '#f2bf96', gens = (nom, h, o, clothes) => ({ nom, pos: 'MIL', el: 'vent', h, fat: 0, broad: 1, skin: C, hair: 'court', hairCol: '#d8d2c4', seed: nom.length + 3, acc: [], face: { eye: 'doux', iris: '#4b5a6b' }, boots: '#3a3f52', boots2: '#e9e3d0', ap: [], tech: [], ...o, clothes: { sock: '#e9dcc0', long: 1, ...clothes } });
export const DEFS = {
  malo: { d: PLAYERS.malo, kit: KITS.bernicles, num: 10, cap: 1 }, ysee: { d: PLAYERS.ysee, kit: KITS.digues, num: 10 },
  lanig: { d: gens('Lanig', 1.72, { skin: B, hair: 'court', hairCol: '#e6e2d8', hairHi: '#ffffff', acc: ['casquette'], accA: '#26355e', accB: '#e9dcc0', fat: .012, broad: 1.06, face: { eye: 'vieux', iris: '#4b7f8c', wrinkles: 1, brow: '#bdb6aa' } }, { top: '#f7f0df', top2: '#26406f', motif: 'mariniere', bottom: '#39506f', habit: ['gilet'], veste: '#c8452f', rev: '#7f2417' }) },
  perig: { d: gens('Perig', 1.68, { fig: 'come', hair: 'court', hairCol: '#8a4a2c', hairHi: '#e0a070', acc: ['bonnet'], accA: '#ffc81f', accB: '#c98a12', face: { eye: 'vif', iris: '#4f8f6a' } }, { top: '#f4efe0', top2: '#1f6f8a', motif: 'mariniere', bottom: '#2b3a5c', habit: ['salopette', 'bottes'], jupe: '#2b3a5c', rev: '#ffc81f', botte: '#e0a52c' }) },
  nolwenn: { d: gens('Nolwenn', 1.66, { fig: 'ines', hair: 'chignon', hairCol: '#a5512b', hairHi: '#ffc79a', accA: '#e8553f', face: { eye: 'grand', iris: '#3f8a5b', girl: 1 } }, { top: '#2f8791', top2: '#fdf7ea', motif: 'raies', bottom: '#27405e', habit: ['tablier'], tissu: '#fdf3e0', rev: '#e8553f' }) },
};
// ici un visage reste souvent tout entier à l'ombre (Ysée tourne le dos au soleil) : la peau y garde sa clarté
export const OMBRE_PEAU = /face\?mix\(vec3\(.*?,pale\):peau\?mix\(vec3\(.*?,pale\)/;
const ombreClaire = s => s.replace(OMBRE_PEAU, 'face?mix(vec3(.90,.77,.72),vec3(.96,.85,.86),pale):peau?mix(vec3(.80,.63,.56),vec3(.88,.73,.73),pale)');
const _v = new THREE.Vector3(), _m = new THREE.Matrix4();
export class Acteur extends Character {
  constructor(nom) {
    const D = DEFS[nom]; super(D.d, { kit: D.kit, num: D.num, captain: D.cap, hd: true }); this.nom = nom; const X = { uFog: U.uFog, uFog2: U.uFog2, uFogR: U.uFogR, uDim: U.uDim, uTon: { value: new THREE.Vector3(1, 1, 1) } }; Object.assign(this.u, X, { uAura: { value: 0 } }); Object.assign(this.vmat.uniforms, X);
    for (const m of [this.mat, this.omat, this.vmat]) m.fragmentShader = ombreClaire(m.fragmentShader.replace(FOG_GLSL, BRUME)); this.u.uVif.value = 1; this.u.uGlowC.value.set('#5fd8ff'); this.mesh.layers.mask = 1 | 1 << VIF; this.mesh.userData.pied = this.root; this.trait = this.out; for (const m of [this.mesh, this.out, this.voit]) m.frustumCulled = false; this.vent = new THREE.Vector3(); this.fist[0] = this.fist[1] = .35; this.ancre = 1; this.enLair = 0; this.prepare(0, 1, 2); this.mesh.userData.g1 = this.geo[1];
  }
  get attente() { return this.idle; } set attente(v) { this.idle = v; }
  get vit() { return this.speed; } set vit(v) { this.speed = v; }
  get regard() { return this.look; } set regard(v) { this.look = v; }
  get libre() { return this.free; } set libre(f) { this.free = f; }
  get sansCli() { return this.noBlink; } set sansCli(v) { this.noBlink = v; }
  get sansAppui() { return !this.ancre || !!this.enLair; }
  get loco() { const s = this.speed / this.scaleH; return s < 1.9 ? Clips.walk : s < 4.6 ? Clips.jog : Clips.sprint; }
  mine(n, v = 14) { if (this.mineN === n) return this; this.mineN = n; this.mineV = v; if (MINES[n] && n[0] !== '!') this.expr = n; return this; }
  joue(nom, o = {}) { return this.play(nom, { from: o.de, to: o.a, rate: o.r, fin: o.fin ?? .14, fout: o.fout ?? .22, hold: o.garde, root: o.root, upper: o.haut, onEnd: o.fini, loop: o.boucle }); }
  stop(f = .2) { if (this.act && !this.act.ending) this.act.ending = f; }
  pose_(x, y, z, r) { this.root.position.set(x, y, z); if (r !== undefined) this.root.rotation.y = this.rya = r; this.saut = 1; this.vir = 0; return this; }
  os(i, out = new THREE.Vector3()) { return this.bonePos(i, out); }
  /** Finesse selon la taille à l'écran, pour une ou deux caméras ; les reflets prennent toujours la version légère. */
  finesse(cam, cam2, reflet) {
    let k = 9; const p = this.root.position; for (const c of [cam, cam2]) if (c) k = Math.min(k, Math.hypot(c.position.x - p.x, c.position.y - p.y - .9, c.position.z - p.z) * Math.tan(c.fov * Math.PI / 360)); if (reflet) { this.lod_(2); return; } this.kv = k; const a = this.nv ?? 1; this.lod_(this.nv = k < (a === 0 ? 2.9 : 2.6) ? 0 : k < (a === 1 ? 7.6 : 6.8) ? 1 : 2); this.voit.visible = k < .95; this.mesh.userData.g1 = this.geo[k < 1.6 ? 1 : 2];
    const l = _v.copy(cam.position).applyMatrix4(_m.copy(this.bones[4].matrixWorld).invert()), d = Math.max(.1, l.length()); this.u.uRegard.value.z = -l.x / d * 2.2; this.u.uRegard.value.w = -(l.y - .1) / d * 1.4;
  }
  maj(dt) { this.update(dt); this.u.uGlowK.value = this.u.uAura.value * .8; }
}
