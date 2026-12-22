// Visages peints, en millimètres : grands yeux bas, paupière épaisse, sourcils pleins de la couleur des cheveux, nez en une touche, bouche fine.
import * as THREE from 'three';
export const FACE = { w: .22, y0: 1.325 };                 // carré de 22 cm projeté sur le visage
const rgb = c => { const x = new THREE.Color(c); return [x.r, x.g, x.b]; }, css = (v, a = 1) => `rgba(${v.map(x => Math.round(Math.max(0, Math.min(1, x)) * 255)).join()},${a})`;
const mul = (c, r, g = r, b = r) => { const v = rgb(c); return css([v[0] * r, v[1] * g, v[2] * b]); }, mixc = (a, b, t) => { const p = rgb(a), q = rgb(b); return css(p.map((x, i) => x + (q[i] - x) * t)); };
export const EXPR = ['neutre', 'calme', 'sourire', 'rire', 'fache', 'cri', 'choc', 'triste', 'mal', 'ferme'];
// w demi-largeur, up/lo hauteur au-dessus/au-dessous du centre, yi/yo hauteur des coins, a arrondi du haut, lid épaisseur de paupière, ir demi-largeur d'iris
const EYES = {
  vif: { w: 22.5, up: 18.5, lo: 15.5, yi: -4, yo: -7, sk: -2.5, lid: 4.0, ir: 14.6 }, dur: { w: 23, up: 15.5, lo: 13, yi: 1, yo: -10, sk: -5.5, lid: 4.6, ir: 12.6 }, rond: { w: 21.5, up: 20.5, lo: 17, yi: -5, yo: -5, sk: 0, lid: 3.7, ir: 15.4 },
  doux: { w: 22.5, up: 17.5, lo: 15.5, yi: -6, yo: 0, sk: 2.5, lid: 3.7, ir: 14.6 }, fin: { w: 23.5, up: 11.5, lo: 10.5, yi: -1, yo: -6, sk: -2.5, lid: 4.0, ir: 11.6 }, grand: { w: 23.5, up: 21.5, lo: 17.5, yi: -5, yo: -7, sk: -2, lid: 4.6, ir: 16.2 }, vieux: { w: 18.5, up: 9.5, lo: 8.5, yi: -2, yo: 1, sk: 1.5, lid: 2.8, ir: 9.6 },
};
export function drawFace(g, S, f, expr = 'neutre') {
  g.clearRect(0, 0, S, S); g.save(); const K = S / (FACE.w * 1000); g.scale(K, K); g.translate(FACE.w * 500, (FACE.y0 + FACE.w) * 1000); g.lineCap = 'round'; g.lineJoin = 'round'; // repère : x au centre, y = −altitude en mm
  const Y = m => -m * 1000, e = { ...(EYES[f.eye] || EYES.vif) }, ink = f.ink || '#17111f', ey = Y(f.eyeY ?? 1.4300), ex = f.eyeX ?? 45.5, line = mul(f.skin, .50, .30, .30), fold = mul(f.skin, .80, .58, .55), lash = mixc(ink, f.brow || ink, .16);
  const dit = expr.endsWith('+'); if (dit) expr = expr.slice(0, -1); // « + » : la même mine, bouche ouverte sur un mot
  let open = 1, pupil = 1, br = 0, by = 0, mouth = 'trait', cheek = f.girl ? .14 : .07, tight = 0;
  switch (expr) {
    case 'calme': open = .82; break; case 'sourire': mouth = 'sourire'; by = -1.5; cheek += .10; break; case 'rire': open = -1; mouth = 'rire'; by = -4; cheek += .18; break;
    case 'fache': open = .86; br = 7; by = 5; mouth = 'serre'; tight = 1; pupil = .94; break; case 'cri': open = .98; br = 8; by = 4.5; mouth = 'cri'; tight = 1; pupil = .80; break; case 'choc': open = 1.14; br = -3; by = -7; mouth = 'o'; pupil = .62; break;
    case 'triste': open = .82; br = -7; by = -1; mouth = 'moue'; break; case 'mal': open = -2; br = 6; by = 5; mouth = 'grimace'; tight = 1; break; case 'ferme': open = 0; break;
  }
  if (dit) mouth = mouth === 'rire' ? 'sourire' : mouth === 'cri' ? 'serre' : 'parle';
  if (f.beardShade) { g.fillStyle = mul(f.skin, .82, .76, .80); g.beginPath(); g.moveTo(-74, Y(1.402)); g.quadraticCurveTo(-46, Y(1.378), -22, Y(1.385)); g.quadraticCurveTo(0, Y(1.392), 22, Y(1.385)); g.quadraticCurveTo(46, Y(1.378), 74, Y(1.402)); g.lineTo(60, Y(1.325)); g.lineTo(-60, Y(1.325)); g.fill(); }
  for (const s of [-1, 1]) { const q = g.createRadialGradient(s * 56, ey + 26, 1, s * 56, ey + 26, 17); q.addColorStop(0, `rgba(240,86,80,${cheek})`); q.addColorStop(.6, `rgba(240,86,80,${cheek * .7})`); q.addColorStop(1, 'rgba(240,86,80,0)'); g.fillStyle = q; g.fillRect(s * 56 - 20, ey + 6, 40, 40); }
  if (f.freckles) { g.fillStyle = mul(f.skin, .82, .60, .52); for (const [x, y] of [[-60, 21], [-51, 25], [-43, 22], [-55, 29.5], [-46, 30], [60, 21.5], [51, 25], [43, 22.5], [55, 30], [46, 30.5], [-5, 21], [5.5, 22]]) { g.beginPath(); g.ellipse(x, ey + y, 1.5, 1.25, 0, 0, 7); g.fill(); } }
  if (f.paint) { g.fillStyle = f.paint; for (const s of [-1, 1]) for (const k of [0, 8]) { g.beginPath(); g.moveTo(s * 40, ey + 22 + k); g.lineTo(s * 66, ey + 19 + k); g.lineTo(s * 64, ey + 24 + k); g.lineTo(s * 41, ey + 26.5 + k); g.fill(); } }
  for (const s of [-1, 1]) {
    g.save(); g.translate(s * ex, ey); g.scale(s * 1.13, 1.17); // +x vers la tempe
    const o = Math.max(open, .05), w = e.w, up = e.up * o, lo = e.lo * (open > 0 ? .5 + .5 * Math.min(1.1, o) : 1), sk = e.sk - (tight ? 2.4 : 0) + (expr === 'triste' ? 3 : 0), yi = e.yi * o + (tight ? 3.2 : 0), yo = e.yo * o + (expr === 'triste' ? 3 : 0), L = e.lid;
    const lidUp = (d = 0) => { g.moveTo(-w - d * .4, yi - d * .1); g.bezierCurveTo(-w * .96, -up * .74 - sk - d, -w * .50, -up - sk * .9 - d, -w * .02, -up - d); g.bezierCurveTo(w * .46, -up + sk * .5 - d, w * .88, -up * .78 + sk - d * .8, w + d * .9, yo - d * .25); };
    if (open === -1) { g.strokeStyle = lash; g.lineWidth = L * 1.05; g.beginPath(); g.moveTo(-w * .86, 5); g.bezierCurveTo(-w * .4, -13, w * .4, -13, w * .92, 4); g.stroke(); g.strokeStyle = line; g.lineWidth = 1; g.beginPath(); g.moveTo(-w * .4, 12); g.quadraticCurveTo(0, 14, w * .5, 11); g.stroke(); }
    else if (open === -2) { g.strokeStyle = lash; g.lineWidth = L; g.beginPath(); g.moveTo(w * .86, -9); g.quadraticCurveTo(0, -2, -w * .72, 2); g.quadraticCurveTo(0, 4, w * .80, 10); g.stroke(); }
    else if (open === 0) { g.strokeStyle = lash; g.lineWidth = L; g.beginPath(); g.moveTo(-w * .90, 3); g.bezierCurveTo(-w * .4, 11, w * .45, 11, w * .98, 2); g.stroke(); g.lineWidth = L * .55; g.beginPath(); g.moveTo(w * .82, 6); g.lineTo(w * 1.12, 8.5); g.stroke(); if (f.girl) { g.beginPath(); g.moveTo(w * .60, 8.5); g.lineTo(w * .84, 13); g.stroke(); } }
    else {
      const eye = () => { g.beginPath(); lidUp(0); g.bezierCurveTo(w * .97, lo * .52, w * .66, lo * .96, w * .12, lo); g.bezierCurveTo(-w * .46, lo * 1.0, -w * .92, lo * .58, -w, yi); g.closePath(); };
      eye(); g.fillStyle = '#fdfdff'; g.fill(); g.save(); eye(); g.clip();
      const iw = e.ir * (.60 + .40 * pupil), ih = Math.min(e.lo * 1.02 + 3, 18.2) * (.66 + .34 * pupil) * (f.eye === 'fin' || f.eye === 'vieux' ? 1.05 : 1.08), ox = -1.2 + (f.gaze || 0) * s, oy = e.lo - ih - .6 + (1 - pupil) * -3.5;
      const oval = (a, b, cx = ox, cy = oy, n = 2.5) => { g.beginPath(); for (let i = 0; i <= 40; i++) { const t = i / 40 * Math.PI * 2, c = Math.cos(t), q = Math.sin(t); g.lineTo(cx + Math.sign(c) * Math.pow(Math.abs(c), 2 / n) * a, cy + Math.sign(q) * Math.pow(Math.abs(q), 2 / n) * b); } g.closePath(); };
      oval(iw + 1.5, ih + 1.5); g.fillStyle = mixc(ink, f.iris, .10); g.fill(); g.save(); oval(iw, ih); g.clip(); const q = g.createLinearGradient(0, oy - ih, 0, oy + ih); q.addColorStop(0, mul(f.iris, .26, .24, .34)); q.addColorStop(.42, mul(f.iris, .62, .60, .72)); q.addColorStop(.60, mul(f.iris, .98)); q.addColorStop(1, mixc(f.iris2 || f.iris, '#ffffff', .22)); g.fillStyle = q; g.fillRect(-40, -40, 80, 80);
      // croissant clair au bas de l'iris
      g.fillStyle = mixc(f.iris2 || f.iris, '#ffffff', .62); g.globalAlpha = .9; g.beginPath(); g.moveTo(ox - iw * .80, oy + ih * .22); g.quadraticCurveTo(ox - iw * .70, oy + ih * .86, ox, oy + ih * .88); g.quadraticCurveTo(ox + iw * .70, oy + ih * .86, ox + iw * .80, oy + ih * .22); g.quadraticCurveTo(ox + iw * .46, oy + ih * .52, ox, oy + ih * .54); g.quadraticCurveTo(ox - iw * .46, oy + ih * .52, ox - iw * .80, oy + ih * .22); g.fill(); g.globalAlpha = 1;
      oval(iw * .34, ih * .42, ox, oy - ih * .02, 2.1); g.fillStyle = mul(f.iris, .14, .12, .20); g.fill(); g.restore();
      g.fillStyle = mixc('#ffffff', '#8f8fc4', .62); g.globalAlpha = .55; g.beginPath(); lidUp(0); g.lineTo(w, yo + L * 1.5); g.bezierCurveTo(w * .8, -up * .55 + L, w * .4, -up + L * 1.7, 0, -up + L * 1.7); g.bezierCurveTo(-w * .5, -up + L * 1.7, -w * .9, -up * .5 + L, -w, yi + 2); g.fill(); g.globalAlpha = 1;
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(ox + s * -iw * .34, oy - ih * .36, iw * .25, ih * .22, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(ox + s * iw * .42, oy + ih * .20, iw * .11, ih * .09, 0, 0, 7); g.fill(); g.restore();
      // paupière : une vraie forme, épaisse vers la tempe, qui finit en pointe
      g.fillStyle = lash; g.beginPath(); lidUp(L * .62); g.lineTo(w * 1.20, yo - (f.girl ? 4.6 : 1.2)); g.quadraticCurveTo(w * 1.08, yo + 2.6, w * .97, yo + 4.2); g.bezierCurveTo(w * .84, -up * .60 + sk + L * .55, w * .44, -up + sk * .5 + L * .62, -w * .02, -up + L * .52); g.bezierCurveTo(-w * .48, -up - sk * .9 + L * .44, -w * .88, -up * .66 - sk + L * .30, -w - .3, yi + 1.4); g.closePath(); g.fill();
      if (f.girl) { for (const [x0, y0, x1, y1] of [[.80, -.70, 1.10, -.98], [.94, -.44, 1.24, -.64]]) { g.beginPath(); g.moveTo(w * x0 - 2.4, up * y0 + sk); g.quadraticCurveTo(w * (x0 + x1) / 2, up * (y0 + y1) / 2 + sk - 1, w * x1, up * y1 + sk); g.quadraticCurveTo(w * (x0 + x1) / 2 + 1, up * (y0 + y1) / 2 + sk + 2.2, w * x0 + 1, up * y0 + sk + 3.4); g.fill(); } }
      g.strokeStyle = line; g.lineWidth = 1.15; g.beginPath(); g.moveTo(w * .93, lo * .30); g.bezierCurveTo(w * .84, lo * .74, w * .56, lo * 1.02, w * .16, lo + .5); g.stroke();
      g.strokeStyle = fold; g.lineWidth = 1.1; g.beginPath(); g.moveTo(-w * .42, -up - sk * .8 - L * .62 - 3.4); g.quadraticCurveTo(w * .22, -up - L * .62 - 5.2 + sk * .3, w * .80, -up * .82 + sk - L - 2.2); g.stroke();
    }
    // sourcil : bloc plein, cassé, cerné d'encre
    const bw = (f.browW ?? 12) * .86, y0 = -e.up - 11.5 + by + (f.browY || 0) * .4, bi = br + (f.browIn ?? 2) * .5; g.beginPath(); g.moveTo(-w * 1.00, y0 + bi - bw * .28); g.quadraticCurveTo(-w * .30, y0 - 4.2 - bw * .42 + br * .15, w * .34, y0 - 5.2 - br * .10 - bw * .26); g.quadraticCurveTo(w * .86, y0 - 3.6 - br * .3, w * 1.16, y0 + 2.6 - br * .45); g.quadraticCurveTo(w * .70, y0 + .2 - br * .2 + bw * .18, w * .28, y0 - 3.4 + bw * .50 - br * .1); g.quadraticCurveTo(-w * .30, y0 - 2.0 + bw * .56 + br * .25, -w * .94, y0 + bi + bw * .78); g.closePath(); g.fillStyle = f.brow || ink; g.fill(); g.strokeStyle = mixc(ink, f.brow || ink, .12); g.lineWidth = 1.15; g.stroke();
    g.restore();
  }
  if (tight) { g.strokeStyle = fold; g.lineWidth = 1.2; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 7, ey - 24); g.quadraticCurveTo(s * 9.5, ey - 29, s * 8, ey - 34); g.stroke(); } }
  // nez : une ombre rosée et une touche
  const ny = Y(1.3935); g.fillStyle = mul(f.skin, .93, .66, .60); g.beginPath(); g.moveTo(-1.2, ny - 1.6); g.quadraticCurveTo(5.4, ny - .6, 6.6, ny + 3.2); g.quadraticCurveTo(3.4, ny + 6.4, -.8, ny + 6.2); g.quadraticCurveTo(-3.2, ny + 5, -3.4, ny + 3.6); g.closePath(); g.fill(); g.strokeStyle = line; g.lineWidth = 1.25; g.beginPath(); g.moveTo(-3.0, ny + 4.6); g.quadraticCurveTo(0, ny + 7.0, 3.4, ny + 5.6); g.stroke();
  if (f.plaster) { g.save(); g.translate(0, ny - 5); g.rotate(-.07); g.fillStyle = '#fbeed2'; g.beginPath(); g.roundRect(-15.5, -4.6, 31, 9.2, 4.2); g.fill(); g.strokeStyle = '#8d6d4c'; g.lineWidth = 1.1; g.stroke(); g.fillStyle = '#e9d2a6'; g.fillRect(-5, -4.0, 10, 8); g.restore(); }
  // bouche
  const my = Y(1.3665), m = f.mouth ?? 1, IN = '#7c1b2b', TG = '#ea7179'; g.strokeStyle = mixc(ink, f.skin, .16); g.lineWidth = 1.55; const P = c => { g.beginPath(); c(); g.stroke(); };
  const big = (w, h, d, two) => { const sh = () => { g.beginPath(); g.moveTo(-w, -h * .34 + d); g.quadraticCurveTo(-w * .5, -h * .50, 0, -h * .44); g.quadraticCurveTo(w * .5, -h * .50, w, -h * .34 + d); g.quadraticCurveTo(w * 1.02, h * .30, w * .56, h * .54); g.quadraticCurveTo(0, h * .68, -w * .56, h * .54); g.quadraticCurveTo(-w * 1.02, h * .30, -w, -h * .34 + d); g.closePath(); }; sh(); g.fillStyle = IN; g.fill(); g.save(); g.clip(); g.fillStyle = TG; g.beginPath(); g.ellipse(0, h * .62, w * .66, h * .44, 0, 0, 7); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(-w * 1.1, -h * .7); g.lineTo(w * 1.1, -h * .7); g.lineTo(w * .92, -h * .16 + d * .5); g.quadraticCurveTo(0, -h * .10, -w * .92, -h * .16 + d * .5); g.fill(); if (two) { g.beginPath(); g.moveTo(-w * .74, h * .8); g.lineTo(-w * .66, h * .42); g.quadraticCurveTo(0, h * .54, w * .66, h * .42); g.lineTo(w * .74, h * .8); g.fill(); } g.restore(); sh(); g.stroke(); };
  g.save(); g.translate(0, my);
  switch (mouth) {
    case 'parle': big(8.5 * m, 9.5, expr === 'triste' ? 1.5 : -.5); break;
    case 'trait': P(() => { g.moveTo(-9.5 * m, -.4); g.quadraticCurveTo(-1, 1.7, 9.5 * m, -.9); }); break;
    case 'serre': P(() => { g.moveTo(-10.5, 1.6); g.quadraticCurveTo(-1, -2.4, 10.5, .8); }); g.strokeStyle = fold; g.lineWidth = 1.1; P(() => { g.moveTo(-4, 7); g.lineTo(4, 6.8); }); break;
    case 'sourire': P(() => { g.moveTo(-15, -3.6); g.quadraticCurveTo(0, 6.6, 15, -4.2); }); P(() => { g.moveTo(13.6, -6.2); g.lineTo(16.8, -2.6); }); P(() => { g.moveTo(-13.8, -5.4); g.lineTo(-16.6, -2.2); }); break;
    case 'rire': big(19, 19, -1.6); break; case 'cri': g.translate(0, 1); big(20.5, 27, .8, 1); break;
    case 'o': g.fillStyle = IN; g.beginPath(); g.ellipse(0, 2.5, 6.6, 8.6, 0, 0, 7); g.fill(); g.stroke(); break;
    case 'moue': P(() => { g.moveTo(-9.5, 3); g.quadraticCurveTo(0, -2.8, 9.5, 3); }); break;
    case 'grimace': g.fillStyle = '#fff'; g.beginPath(); g.moveTo(-15, -3.5); g.quadraticCurveTo(0, -6.5, 15, -4.5); g.quadraticCurveTo(17.5, 1, 14, 5.5); g.quadraticCurveTo(0, 7.5, -14, 6); g.quadraticCurveTo(-17, 1, -15, -3.5); g.fill(); g.stroke(); g.lineWidth = 1.0; P(() => { g.moveTo(-15, 1); g.lineTo(15, .6); }); for (const x of [-9, -3, 3, 9]) P(() => { g.moveTo(x, -5); g.lineTo(x, 6.4); }); break;
  }
  g.restore();
  if (f.scar) { g.strokeStyle = mul(f.skin, .82, .52, .48); g.lineWidth = 2.4; g.beginPath(); g.moveTo(34, ey - 40); g.lineTo(47, ey - 22); g.moveTo(52, ey + 18); g.lineTo(56, ey + 27); g.stroke(); }
  if (f.wrinkles) { g.strokeStyle = fold; g.lineWidth = 1.4; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 17, Y(1.391)); g.quadraticCurveTo(s * 25, Y(1.381), s * 23, Y(1.366)); g.stroke(); g.beginPath(); g.moveTo(s * 30, ey + 14); g.quadraticCurveTo(s * 44, ey + 19, s * 58, ey + 13); g.stroke(); g.beginPath(); g.moveTo(s * 68, ey - 5); g.lineTo(s * 74, ey - 9); g.moveTo(s * 68, ey + 1); g.lineTo(s * 75, ey + 1); g.stroke(); } }
  g.restore();
}
