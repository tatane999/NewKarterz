// Icônes de l'interface : petites photos des modèles 3D du jeu.
import { THREE, U, G, Props, Actor } from './gfx.js';
const N = 168, LUT = new Uint8Array(256).map((_, i) => { const v = i / 255; return 255 * (v < .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055); });
export function faireIcones(gfx, list) {
  const r = gfx.r, out = {}, sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 60), rt = new THREE.WebGLRenderTarget(N, N, { samples: 4 }), px = new Uint8Array(N * N * 4), cv = document.createElement('canvas'); cv.width = cv.height = N; const cx = cv.getContext('2d'), im = cx.createImageData(N, N);
  const K = ['uCurve', 'uOut', 'uAsp'], old = K.map(k => U[k].value), f = U.uFocus.value.clone(), pl = U.uPlayer.value.clone(), fd = U.uFade.value.w, col = {}; for (const k of ['uSunCol', 'uSky', 'uGnd', 'uRim', 'uSun']) col[k] = U[k].value.clone(); U.uSun.value.set(.35, .75, .6).normalize(); U.uSunCol.value.set(.8, .7, .52); U.uSky.value.set(.42, .46, .58); U.uGnd.value.set(.3, .27, .38); U.uRim.value.set(.9, .9, 1); U.uCurve.value = 0; U.uOut.value = .02; U.uAsp.value = 1; U.uFocus.value.set(0, 0, 0); U.uPlayer.value.set(99, 0, 99); U.uFade.value.w = 0; const cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(); r.setClearColor(0x2a1a4a, 0);
  for (const [key, model, o = {}] of list) {
    const m = G[model]; let obj, c = new THREE.Vector3(), R; const box = new THREE.Box3();
    if (m.geo.attributes.aBi) {
      const a = obj = new Actor(model, { rim: .8 }); const P = m.geo.attributes.position, B = m.geo.attributes.aBi, idx = a.rig.idx; o.pose?.(a.rig.reset()); a.sync();
      if (o.bone) { const keep = [].concat(o.bone).map(n => idx[n]), v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) if (keep.includes(B.getX(i)) && m.geo.attributes.aBw.getX(i) > .6) box.expandByPoint(v.fromBufferAttribute(P, i)); if (o.seul) { const d = a.tex.image.data; for (let b = 0; b < a.rig.n; b++) for (let k = 0; k < 12; k++) d[b * 12 + k] = keep.includes(b) ? (k % 5 === 0 ? 1 : 0) : 0; a.tex.needsUpdate = true; } } else { m.geo.computeBoundingBox(); box.copy(m.geo.boundingBox); }
      obj = a.grp;
    } else { const p = new Props(model, 1, { outline: 1, shadow: false, sway: 0, rim: .8, color: o.col ? 1 : 0 }); p.begin(); p.add(0, 0, 0, 0, 1, 0, 0, 1, o.col && new THREE.Color(o.col)); p.end(); obj = p.grp; m.geo.computeBoundingBox(); box.copy(m.geo.boundingBox); }
    sc.add(obj); box.getCenter(c); const s = box.getSize(new THREE.Vector3()); const d = o.dir || [.5, .42, 1], D = new THREE.Vector3(...d).normalize(); R = (o.zoom || 1) * .5 * Math.max(Math.hypot(s.x, s.z) * .86, s.y * .95 + s.z * .3) * 1.1; U.uOut.value = .045 * R / 14; cam.left = cam.bottom = -R; cam.right = cam.top = R; cam.position.copy(c).addScaledVector(D, 14); cam.up.set(o.roll || 0, 1, 0); cam.lookAt(c); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    r.setRenderTarget(rt); r.clear(); r.render(sc, cam); r.readRenderTargetPixels(rt, 0, 0, N, N, px); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = ((N - 1 - y) * N + x) * 4, j = (y * N + x) * 4, a = px[i + 3]; const k = a ? 255 / a : 0; im.data[j] = LUT[Math.min(255, px[i] * k)]; im.data[j + 1] = LUT[Math.min(255, px[i + 1] * k)]; im.data[j + 2] = LUT[Math.min(255, px[i + 2] * k)]; im.data[j + 3] = a; }
    cx.putImageData(im, 0, 0); out[key] = cv.toDataURL(); sc.remove(obj);
  }
  r.setRenderTarget(null); r.setClearColor(cc, ca); rt.dispose(); K.forEach((k, i) => U[k].value = old[i]); U.uFocus.value.copy(f); U.uPlayer.value.copy(pl); U.uFade.value.w = fd; for (const k in col) U[k].value.copy(col[k]); return out;
}
