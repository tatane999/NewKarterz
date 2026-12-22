// Tenues : face et dos peints sur une même toile (0,96 m de large, 0,66 m de haut chacun).
import * as THREE from 'three';
export const CRESTS = {
  bernicle(g, s, a, b) { g.fillStyle = a; g.beginPath(); g.moveTo(0, -s); g.quadraticCurveTo(s * .7, -s * .2, s * 1.05, s * .72); g.quadraticCurveTo(0, s * 1.05, -s * 1.05, s * .72); g.quadraticCurveTo(-s * .7, -s * .2, 0, -s); g.fill(); g.strokeStyle = b; g.lineWidth = s * .13; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(i * s * .05, -s * .72); g.lineTo(i * s * .4, s * .72); g.stroke(); } },
  digue(g, s, a, b) { g.fillStyle = a; g.fillRect(-s, -s, s * 2, s * 2); g.fillStyle = b; for (let y = 0; y < 3; y++) for (let x = 0; x < 3; x++) g.fillRect(-s + (x + (y % 2) * .5) * s * .72 + s * .04, -s * .9 + y * s * .64, s * .6, s * .5); },
  goeland(g, s, a, b) { g.strokeStyle = a; g.lineWidth = s * .34; g.lineJoin = 'round'; g.beginPath(); g.moveTo(-s * 1.1, -s * .4); g.quadraticCurveTo(-s * .5, -s * .7, 0, s * .3); g.quadraticCurveTo(s * .5, -s * .7, s * 1.1, -s * .4); g.stroke(); },
  ancre(g, s, a) { g.strokeStyle = a; g.lineWidth = s * .26; g.lineCap = 'round'; g.beginPath(); g.arc(0, -s * .72, s * .25, 0, 7); g.moveTo(0, -s * .45); g.lineTo(0, s * .9); g.moveTo(-s * .5, -s * .15); g.lineTo(s * .5, -s * .15); g.moveTo(-s * .85, s * .25); g.quadraticCurveTo(-s * .6, s * .9, 0, s * .92); g.quadraticCurveTo(s * .6, s * .9, s * .85, s * .25); g.stroke(); },
  crabe(g, s, a) { g.fillStyle = a; g.beginPath(); g.ellipse(0, s * .15, s * .75, s * .5, 0, 0, 7); g.fill(); g.strokeStyle = a; g.lineWidth = s * .2; for (const k of [-1, 1]) { g.beginPath(); g.moveTo(k * s * .5, -s * .1); g.lineTo(k * s, -s * .6); g.stroke(); g.beginPath(); g.arc(k * s * .95, -s * .8, s * .22, k > 0 ? .4 : -1.2, k > 0 ? 5.2 : 3.6); g.stroke(); for (let i = 0; i < 3; i++) { g.beginPath(); g.moveTo(k * s * .6, s * (.1 + i * .2)); g.lineTo(k * s * 1.1, s * (.35 + i * .25)); g.stroke(); } } },
  vague(g, s, a) { g.strokeStyle = a; g.lineWidth = s * .28; for (let i = 0; i < 3; i++) { g.beginPath(); for (let x = -1; x <= 1.01; x += .1) g.lineTo(x * s, (i - 1) * s * .6 + Math.sin(x * 7) * s * .16); g.stroke(); } },
};
export function drawKit(g, W, H, k, num) { // W = 2H : face à gauche, dos à droite
  const S = H / 256, px = 256 / .96; // repère : 256 unités = 0,96 m
  for (const back of [0, 1]) {
    g.save(); g.beginPath(); g.rect(back * W / 2, 0, W / 2, H); g.clip(); g.translate(back * W / 2, 0); g.scale(S, S); g.fillStyle = k.a; g.fillRect(0, 0, 256, 256);
    const Y = y => 256 - (.05 + (y - .79) * .868) / .66 * 256, X = x => 128 + x * .84 * px; g.fillStyle = k.b;
    switch (k.motif) {
      case 'mariniere': for (let y = .83; y < 1.27; y += .052) g.fillRect(0, Y(y + .019), 256, 256 * .019 / .66); break;
      case 'echarpe': g.beginPath(); { const f = back ? -1 : 1; g.moveTo(X(-.17 * f), Y(1.34)); g.lineTo(X(-.06 * f), Y(1.34)); g.lineTo(X(.19 * f), Y(.76)); g.lineTo(X(.07 * f), Y(.72)); } g.fill(); break;
      case 'moities': g.fillRect(back ? 0 : 128, 0, 128, 256); break;
      case 'chevron': for (const o of [0, .085]) { g.beginPath(); g.moveTo(X(-.3), Y(1.32 - o)); g.lineTo(X(0), Y(1.13 - o)); g.lineTo(X(.3), Y(1.32 - o)); g.lineTo(X(.3), Y(1.27 - o)); g.lineTo(X(0), Y(1.08 - o)); g.lineTo(X(-.3), Y(1.27 - o)); g.fill(); } break;
      case 'raies': for (let x = -.17; x < .18; x += .068) g.fillRect(X(x) - 4, 0, 9.5, 256); break;
      case 'vagues': for (let j = 0; j < 4; j++) { g.beginPath(); g.moveTo(0, 256); for (let x = 0; x <= 256; x += 4) g.lineTo(x, Y(.90 - j * .035) + Math.sin(x * .09 + j) * 5); g.lineTo(256, 256); g.globalAlpha = .4 + j * .2; g.fill(); } g.globalAlpha = 1; break;
      case 'bloc': g.fillRect(0, Y(1.14), 256, 256); break;
      case 'coquille': { // la bernicle : empiècement festonné et côtes qui rayonnent depuis le col
        g.save(); g.translate(X(0), Y(1.36)); g.fillStyle = k.b2 || k.b; for (let i = -6; i <= 6; i++) { const a = i * .155; g.beginPath(); g.moveTo(Math.sin(a) * 60, Math.cos(a) * 60); g.lineTo(Math.sin(a - .036) * 300, Math.cos(a - .036) * 300); g.lineTo(Math.sin(a + .036) * 300, Math.cos(a + .036) * 300); g.fill(); }
        const sc = (r, d) => { g.beginPath(); g.moveTo(-220, -80); g.lineTo(-220, 80); for (let i = -9; i <= 9; i++) { const a0 = (i - .5) * .155, a1 = (i + .5) * .155, am = i * .155; if (i === -9) g.lineTo(Math.sin(a0) * r, Math.cos(a0) * r); g.quadraticCurveTo(Math.sin(am) * (r + d), Math.cos(am) * (r + d), Math.sin(a1) * r, Math.cos(a1) * r); } g.lineTo(220, 60); g.lineTo(220, -80); g.closePath(); g.fill(); };
        g.fillStyle = k.c2 || '#fff'; sc(100, 19); g.fillStyle = k.b; sc(95, 19); g.restore(); break; }
      case 'briques': for (let y = 0; y < 12; y++) for (let x = 0; x < 9; x++) { g.globalAlpha = .55; g.fillRect((x + (y % 2) * .5) * 30 - 8, 256 - y * 15 - 14, 28, 13); } g.globalAlpha = 1; break;
      case 'ecailles': g.globalAlpha = .7; for (let y = 0; y < 14; y++) for (let x = 0; x < 14; x++) { g.beginPath(); g.arc((x + (y % 2) * .5) * 20, 70 + y * 14, 9, 0, Math.PI); g.strokeStyle = k.b; g.lineWidth = 2.6; g.stroke(); } g.globalAlpha = 1; break;
      case 'gardien': for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(X(-.3), Y(.80 + i * .1)); g.lineTo(X(0), Y(.74 + i * .1)); g.lineTo(X(.3), Y(.80 + i * .1)); g.lineTo(X(.3), Y(.825 + i * .1)); g.lineTo(X(0), Y(.765 + i * .1)); g.lineTo(X(-.3), Y(.825 + i * .1)); g.fill(); } break;
    }
    if (k.sl) { g.fillStyle = k.sl; for (const s of [-1, 1]) { const Q = (x, y) => [128 + s * x * px, 256 - (y - .74) / .66 * 256]; g.beginPath(); for (const [x, y] of [[.1115, 1.32], [.1115, 1.150], [.128, 1.095], [.20, 1.02], [.42, .98], [.42, 1.32]]) g.lineTo(...Q(x, y)); g.fill(); } }
    if (num != null) {
      const t = String(num); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = k.n; g.strokeStyle = k.no || k.a; g.lineJoin = 'round';
      if (back) { g.font = `800 ${t.length > 1 ? 66 : 74}px "Barlow Condensed", Impact, sans-serif`; g.save(); g.translate(X(0), Y(1.085)); g.scale(1.15, 1); g.lineWidth = 9; g.strokeText(t, 0, 0); g.fillText(t, 0, 0); g.restore(); }
      else { g.font = `800 25px "Barlow Condensed", Impact, sans-serif`; g.lineWidth = 5; g.strokeText(t, X(-.060), Y(1.175)); g.fillText(t, X(-.060), Y(1.175)); }
    }
    if (!back && k.crest) { g.save(); g.translate(X(.068), Y(1.178)); CRESTS[k.crest]?.(g, 8.6, k.ca || k.n, k.cb || k.a); g.restore(); }
    if (!back && k.sponsor) { g.fillStyle = k.n; g.textAlign = 'center'; g.font = `700 ${(k.ss || 15) * .78}px "Barlow Condensed", Impact, sans-serif`; const L = k.sponsor.split('|'); L.forEach((l, i) => { g.lineWidth = 4; g.strokeStyle = k.no || k.a; const y = Y(1.085) + i * (k.ss || 15) * .75; g.strokeText(l, X(0), y); g.fillText(l, X(0), y); }); }
    g.restore();
  }
}
const cache = new Map();
export function kitTexture(k, num, hd) {
  const key = k.id + '|' + num + '|' + (hd ? 1 : 0); let t = cache.get(key); if (t) { t.used = performance.now(); return t; }
  const H = hd ? 512 : 256, c = document.createElement('canvas'); c.width = H * 2; c.height = H; drawKit(c.getContext('2d'), H * 2, H, k, num);
  t = new THREE.CanvasTexture(c); t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; cache.set(key, t); return t;
}
export function clearKits() { for (const t of cache.values()) t.dispose(); cache.clear(); }
