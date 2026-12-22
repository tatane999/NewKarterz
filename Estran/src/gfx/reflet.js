// L'image renversée du monde dans une nappe d'eau plate. Petite, sans contours, une image sur deux : l'eau bouge, on ne voit pas la différence.
import * as THREE from 'three'; import { LAYER_CAST } from './core.js';
export const LAYER_CIEL = 3;
const V3 = THREE.Vector3, _n = new V3(0, 1, 0), _c = new V3(), _t = new V3(), _pl = new THREE.Plane(), _cp = new THREE.Vector4(), _q = new THREE.Vector4();
export class Reflet {
  constructor(y = 0, k = .42) { this.y = y; this.k = k; this.on = true; this.cam = new THREE.PerspectiveCamera(); this.cam.layers.set(LAYER_CAST); this.cam.layers.enable(LAYER_CIEL); this.rt = new THREE.WebGLRenderTarget(4, 4, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }); this.u = { uRefl: { value: this.rt.texture }, uRM: { value: new THREE.Matrix4() }, uRon: { value: 1 } }; this.n = 0; }
  rend(r, scene, cam, W, H) {
    this.u.uRon.value = this.on ? 1 : 0; if (!this.on) return; const w = Math.max(64, Math.round(W * this.k)), h = Math.max(64, Math.round(H * this.k)); if (this.rt.width !== w || this.rt.height !== h) { this.rt.setSize(w, h); this.n = 0; } if (this.n++ % 2 && !this.net) return;
    const c = this.cam, y = this.y; _c.setFromMatrixPosition(cam.matrixWorld); if (_c.y < y + .02) return; cam.getWorldDirection(_t); c.position.set(_c.x, 2 * y - _c.y, _c.z); c.up.set(0, 1, 0).applyQuaternion(cam.quaternion); c.up.y *= -1; const L = _t.set(_c.x + _t.x, 2 * y - (_c.y + _t.y), _c.z + _t.z); c.lookAt(L); c.near = cam.near; c.far = cam.far; c.updateMatrixWorld(); c.projectionMatrix.copy(cam.projectionMatrix);
    this.u.uRM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
    // coupe tout ce qui est sous l'eau : plan proche oblique
    _pl.setFromNormalAndCoplanarPoint(_n, _c.set(0, y, 0)).applyMatrix4(c.matrixWorldInverse); _cp.set(_pl.normal.x, _pl.normal.y, _pl.normal.z, _pl.constant); const P = c.projectionMatrix.elements; _q.set((Math.sign(_cp.x) + P[8]) / P[0], (Math.sign(_cp.y) + P[9]) / P[5], -1, (1 + P[10]) / P[14]); _cp.multiplyScalar(2 / _cp.dot(_q)); P[2] = _cp.x; P[6] = _cp.y; P[10] = _cp.z + 1 - .003; P[14] = _cp.w; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    r.setRenderTarget(this.rt); r.setClearColor(0x88aacc, 1); r.clear(); r.render(scene, c);
  }
  dispose() { this.rt.dispose(); }
}
// à placer dans un nuanceur : miroir(monde, déformation) ; sans image, un ciel simplifié
export const REFLET_GLSL = `uniform sampler2D uRefl; uniform mat4 uRM; uniform float uRon; uniform vec3 uCiH,uCiM,uCiT;
 vec3 miroir(vec3 w,vec2 d){ vec3 V=normalize(w-cameraPosition); float e=abs(V.y); vec3 s=mix(uCiH,uCiM,smoothstep(0.,.22,e)); s=mix(s,uCiT,smoothstep(.16,.75,e)); if(uRon<.5) return s; vec4 r=uRM*vec4(w,1.); vec2 u=r.xy/r.w+d; u=clamp(u,vec2(.002),vec2(.998)); return texture2D(uRefl,u).rgb; }`;
