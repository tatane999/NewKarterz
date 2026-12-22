// Visages peints sur toile : 0,2 m de visage par texture. Formes d'yeux, sourcils et bouches dessinés, neuf expressions.
import * as THREE from 'three';
const U = 512 / 0.2;                                   // pixels par mètre à 512
const shade = (c, k) => { const x = new THREE.Color(c); return `rgb(${[x.r, x.g, x.b].map(v => Math.round(Math.min(1, v * k) * 255)).join()})`; };
export const EXPR = ['neutre', 'calme', 'sourire', 'rire', 'fache', 'cri', 'choc', 'triste', 'mal', 'ferme'];
// forme : [demi-largeur, haut, bas, angle externe, poids du trait]
const EYES = {
  vif: { w: 53, up: 43, lo: 27, tilt: -9, in: 6, lash: 11 }, dur: { w: 55, up: 32, lo: 20, tilt: -15, in: 12, lash: 13 }, rond: { w: 50, up: 50, lo: 34, tilt: -2, in: -4, lash: 10 },
  doux: { w: 53, up: 42, lo: 30, tilt: 7, in: -6, lash: 10 }, fin: { w: 56, up: 22, lo: 14, tilt: -11, in: 4, lash: 11 }, grand: { w: 56, up: 54, lo: 34, tilt: -6, in: 2, lash: 14 }, vieux: { w: 44, up: 20, lo: 13, tilt: 6, in: -3, lash: 7 },
};
export function drawFace(g, S, f, expr = 'neutre') {
  g.clearRect(0, 0, S, S); g.save(); g.scale(S / 512, S / 512); g.lineCap = 'round'; g.lineJoin = 'round';
  const e = { ...(EYES[f.eye] || EYES.vif) }, cx = 256, ey = 512 - (1.4765 - 1.385) * U, ex = 101; const ink = f.ink || '#1b1428', skinD = shade(f.skin, .74), skinM = shade(f.skin, .86);
  let open = 1, pupil = 1, brow = 0, browY = 0, mouth = 'trait', cheek = .16; 
  switch (expr) { case 'calme': open = .8; break; case 'sourire': mouth = 'sourire'; browY = -4; cheek = .3; break; case 'rire': open = -1; mouth = 'rire'; browY = -10; cheek = .42; break; case 'fache': open = .84; brow = 15; browY = 9; mouth = 'serre'; pupil = .92; break; case 'cri': open = 1.0; brow = 17; browY = 7; mouth = 'cri'; pupil = .74; break; case 'choc': open = 1.18; brow = -7; browY = -16; mouth = 'o'; pupil = .55; break; case 'triste': open = .78; brow = -14; browY = -3; mouth = 'moue'; break; case 'mal': open = -2; brow = 12; browY = 8; mouth = 'grimace'; break; case 'ferme': open = 0; mouth = 'trait'; break; }
  // joues
  for (const s of [-1, 1]) { const q = g.createRadialGradient(cx + s * 122, ey + 66, 4, cx + s * 122, ey + 66, 46); q.addColorStop(0, `rgba(235,80,70,${cheek})`); q.addColorStop(1, 'rgba(235,80,70,0)'); g.fillStyle = q; g.fillRect(cx + s * 122 - 50, ey + 16, 100, 100); }
  if (f.freckles) { g.fillStyle = shade(f.skin, .66); for (const [x, y] of [[-128, 48], [-106, 62], [-140, 66], [-118, 78], [-90, 50], [128, 50], [106, 62], [142, 68], [118, 80], [92, 48], [-6, 50], [12, 56]]) { g.beginPath(); g.arc(cx + x, ey + y, 4, 0, 7); g.fill(); } }
  for (const s of [-1, 1]) {
    g.save(); g.translate(cx + s * ex, ey); g.scale(s * 1.2, 1.2); // x>0 vers l'extérieur
    const w = e.w, up = e.up * Math.max(open, .05), lo = e.lo * (open > 0 ? Math.min(1, .6 + open * .4) : 1), t = e.tilt, ii = e.in;
    if (open === -1) { g.strokeStyle = ink; g.lineWidth = e.lash; g.beginPath(); g.moveTo(-w * .8, 10); g.quadraticCurveTo(0, -44, w * .86, 8); g.stroke(); }
    else if (open === -2) { g.strokeStyle = ink; g.lineWidth = e.lash; g.beginPath(); g.moveTo(w * .75, -24); g.lineTo(-w * .6, 2); g.lineTo(w * .7, 22); g.stroke(); }
    else if (open === 0) { g.strokeStyle = ink; g.lineWidth = e.lash; g.beginPath(); g.moveTo(-w * .85, 2); g.quadraticCurveTo(0, 28, w * .92, 0 + t * .5); g.stroke(); if (f.girl) { g.lineWidth = 6; g.beginPath(); g.moveTo(w * .8, 6); g.lineTo(w * 1.12, 15); g.stroke(); } }
    else {
      const eye = () => { g.beginPath(); g.moveTo(-w, ii); g.bezierCurveTo(-w * .72, -up * .92, -w * .1, -up * 1.12, w * .32, -up * .98); g.bezierCurveTo(w * .74, -up * .82, w * .98, t * 1.0 - up * .15, w * 1.02, t); g.bezierCurveTo(w * .9, lo * .7, w * .5, lo * 1.05, 0, lo * 1.02); g.bezierCurveTo(-w * .55, lo * .98, -w * .85, lo * .55, -w, ii); g.closePath(); };
      eye(); g.fillStyle = '#fbfcff'; g.fill(); g.save(); eye(); g.clip();
      g.fillStyle = 'rgba(95,110,170,.42)'; g.fillRect(-w * 1.2, -up * 1.3, w * 2.5, up * .62);
      // iris : dégradé, pupille, reflets
      const ir = Math.min(38, e.up * .95) * (f.iris2 ? 1.02 : 1) * (.55 + .45 * pupil), ih = ir * (e.up > 40 ? 1.18 : 1.1), ox = -3 + (f.gaze || 0) * s, oy = -2; const q = g.createLinearGradient(0, -ih, 0, ih); q.addColorStop(0, shade(f.iris, .38)); q.addColorStop(.48, shade(f.iris, .95)); q.addColorStop(1, shade(f.iris2 || f.iris, 1.5));
      g.fillStyle = shade(f.iris, .26); g.beginPath(); g.ellipse(ox, oy, ir + 3, ih + 3, 0, 0, 7); g.fill(); g.fillStyle = q; g.beginPath(); g.ellipse(ox, oy, ir, ih, 0, 0, 7); g.fill();
      g.fillStyle = shade(f.iris, .16); g.beginPath(); g.ellipse(ox, oy - 1, ir * .44, ih * .50, 0, 0, 7); g.fill();
      g.fillStyle = 'rgba(255,255,255,.26)'; g.beginPath(); g.ellipse(ox, oy + ih * .58, ir * .66, ih * .27, 0, 0, 7); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ox - ir * .36 * s, oy - ih * .40, ir * .30, ih * .27, 0, 0, 7); g.fill(); g.beginPath(); g.arc(ox + ir * .40 * s, oy + ih * .32, ir * .13, 0, 7); g.fill(); g.restore();
      // paupière supérieure épaisse et cassée, coin externe relevé
      g.fillStyle = ink; const l = e.lash; g.beginPath(); g.moveTo(-w - 3, ii + 4); g.bezierCurveTo(-w * .78, -up * 1.0, -w * .1, -up * 1.22, w * .34, -up * 1.08); g.bezierCurveTo(w * .8, -up * .92, w * 1.06, t - up * .2, w * 1.16, t + (f.girl ? -5 : 2)); g.bezierCurveTo(w * 1.0, t + 1, w * .82, -up * .52, w * .32, -up * 1.0 + l * .92); g.bezierCurveTo(-w * .1, -up * 1.1 + l * .85, -w * .66, -up * .82 + l * .55, -w - 3, ii + 4); g.fill();
      if (f.girl) { g.strokeStyle = ink; g.lineWidth = 6; g.beginPath(); g.moveTo(w * .96, t - 1); g.lineTo(w * 1.24, t - 15); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(w * .84, t - up * .35); g.lineTo(w * 1.12, t - up * .35 - 14); g.stroke(); }
      g.strokeStyle = shade(f.skin, .45); g.lineWidth = 4.5; g.beginPath(); g.moveTo(w * .88, lo * .52 + t * .2); g.quadraticCurveTo(w * .5, lo * 1.12, -w * .1, lo * 1.08); g.stroke();
      g.strokeStyle = skinD; g.lineWidth = 4; g.beginPath(); g.moveTo(-w * .55, -up * 1.12 - 7); g.quadraticCurveTo(w * .2, -up * 1.38 - 9, w * .86, -up * .92 + t * .6 - 5); g.stroke();
    }
    // sourcil
    const bw = f.browW ?? 11, by = -(EYES[f.eye] || EYES.vif).up - 32 + browY + (f.browY || 0), bi = brow + (f.browIn ?? 4); g.fillStyle = f.brow || ink; g.beginPath(); g.moveTo(-w * .82, by + bi + bw * .5); g.quadraticCurveTo(-w * .1, by - 11 - brow * .15, w * 1.06, by + 1 - brow * .3); g.quadraticCurveTo(w * .1, by + bw * .55 - 6 + brow * .1, -w * .78, by + bi + bw * 1.25); g.closePath(); g.fill();
    g.restore();
  }
  // nez : une ombre et un trait
  const ny = 512 - (1.459 - 1.385) * U; g.fillStyle = skinM; g.beginPath(); g.moveTo(cx - 2, ny + 4); g.lineTo(cx + 13, ny + 6); g.lineTo(cx + 3, ny + 15); g.closePath(); g.fill(); g.strokeStyle = skinD; g.lineWidth = 4; g.beginPath(); g.moveTo(cx - 6, ny + 10); g.lineTo(cx + 6, ny + 12); g.stroke();
  if (f.plaster) { g.save(); g.translate(cx, ny - 12); g.rotate(-.08); g.fillStyle = '#f3e2c4'; g.beginPath(); g.roundRect(-38, -13, 76, 26, 11); g.fill(); g.strokeStyle = '#b99e74'; g.lineWidth = 3; g.stroke(); g.strokeRect(-13, -13, 26, 26); g.restore(); }
  // bouche
  const my = 512 - (1.4265 - 1.385) * U, m = f.mouth ?? 1; g.strokeStyle = shade(f.skin, .36); g.lineWidth = 6; const M = '#8c1f2c', T = '#e8646a';
  const big = (w, h, flat) => { g.fillStyle = M; g.beginPath(); g.moveTo(cx - w, my - h * .35); g.quadraticCurveTo(cx, my - h * (flat ? .42 : .75), cx + w, my - h * .35); g.quadraticCurveTo(cx + w * .82, my + h * .75, cx, my + h * .8); g.quadraticCurveTo(cx - w * .82, my + h * .75, cx - w, my - h * .35); g.closePath(); g.fill(); g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(cx - w, my - h, w * 2, h * (flat ? .98 : .74)); g.fillStyle = T; g.beginPath(); g.ellipse(cx, my + h * .78, w * .56, h * .42, 0, 0, 7); g.fill(); g.restore(); g.stroke(); };
  switch (mouth) {
    case 'trait': g.beginPath(); g.moveTo(cx - 25 * m, my); g.quadraticCurveTo(cx, my + 4, cx + 25 * m, my - 1); g.stroke(); break;
    case 'serre': g.beginPath(); g.moveTo(cx - 30, my + 5); g.quadraticCurveTo(cx, my - 6, cx + 30, my + 3); g.stroke(); break;
    case 'sourire': g.beginPath(); g.moveTo(cx - 40, my - 9); g.quadraticCurveTo(cx, my + 19, cx + 40, my - 10); g.stroke(); g.lineWidth = 4; g.beginPath(); g.moveTo(cx + 37, my - 15); g.lineTo(cx + 46, my - 6); g.stroke(); break;
    case 'rire': big(48, 34, 1); break; case 'cri': big(46, 54); break;
    case 'o': g.fillStyle = M; g.beginPath(); g.ellipse(cx, my + 8, 19, 25, 0, 0, 7); g.fill(); g.stroke(); break;
    case 'moue': g.beginPath(); g.moveTo(cx - 24, my + 8); g.quadraticCurveTo(cx, my - 7, cx + 24, my + 8); g.stroke(); break;
    case 'grimace': g.fillStyle = '#fff'; g.beginPath(); g.roundRect(cx - 38, my - 11, 76, 26, 9); g.fill(); g.stroke(); g.lineWidth = 3; for (let i = -2; i < 3; i++) { g.beginPath(); g.moveTo(cx + i * 14, my - 11); g.lineTo(cx + i * 14, my + 15); g.stroke(); } g.beginPath(); g.moveTo(cx - 38, my + 2); g.lineTo(cx + 38, my + 2); g.stroke(); break;
  }
  if (f.scar) { g.strokeStyle = shade(f.skin, .6); g.lineWidth = 6; g.beginPath(); g.moveTo(cx + 78, ey - 78); g.lineTo(cx + 108, ey + 58); g.stroke(); }
  if (f.paint) { g.fillStyle = f.paint; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 88, ey + 44); g.lineTo(cx + s * 156, ey + 38); g.lineTo(cx + s * 150, ey + 52); g.lineTo(cx + s * 90, ey + 58); g.fill(); g.beginPath(); g.moveTo(cx + s * 94, ey + 66); g.lineTo(cx + s * 144, ey + 60); g.lineTo(cx + s * 138, ey + 72); g.lineTo(cx + s * 98, ey + 78); g.fill(); } }
  if (f.wrinkles) { g.strokeStyle = skinD; g.lineWidth = 4; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 50, my - 44); g.quadraticCurveTo(cx + s * 66, my - 18, cx + s * 56, my + 6); g.stroke(); g.beginPath(); g.moveTo(cx + s * 60, ey + 30); g.quadraticCurveTo(cx + s * 92, ey + 42, cx + s * 126, ey + 28); g.stroke(); } }
  if (f.beardShade) { g.fillStyle = `rgba(60,55,80,.22)`; g.beginPath(); g.ellipse(cx, my + 14, 105, 60, 0, 0, 7); g.fill(); }
  g.restore();
}
