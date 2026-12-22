// Animations procédurales : boucles des monstres et animaux (précalculées), poses des héros et des boss (en direct).
const S = Math.sin, K = Math.cos, TAU = Math.PI * 2, abs = Math.abs, max = Math.max, min = Math.min;
const cl = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ss = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
const wave = p => S(p * TAU);
const back = x => { const c = 2.2; x -= 1; return 1 + (c + 1) * x * x * x + c * x * x; };

export const CLIPS = {
  gelee: {
    go: { n: 24, f(b, p) { const j = p > .25 && p < .85 ? S((p - .25) / .6 * Math.PI) : 0, sq = p <= .25 ? S(p / .25 * Math.PI) : p >= .85 ? S((p - .85) / .15 * Math.PI) * .8 : 0; b.root.py = j * .55; const s = 1 - sq * .32 + j * .16; b.body.sy = s; b.body.sx = b.body.sz = 1 / Math.sqrt(s); b.top.rx = -.3 * j + .25 * sq; b.top.sy = 1 + .15 * j; b.jaw.sy = 1 + j * .9; b.eyeL.sy = b.eyeR.sy = 1 - sq * .35; } },
    atk: { n: 12, f(b, p) { b.body.sy = 1 + .1 * wave(p); b.jaw.sy = 1.8; b.top.rx = .4 * wave(p); } } },
  champi: {
    go: { n: 20, f(b, p) { const w = wave(p); b.hip.py = abs(w) * .07; b.hip.rz = w * .14; b.hip.rx = .12; b.legL.rx = w * .95; b.legR.rx = -w * .95; b.legL.py = max(0, -K(p * TAU)) * .06; b.legR.py = max(0, K(p * TAU)) * .06; b.armL.rx = -w * .8; b.armR.rx = w * .8; b.armL.rz = .7 + .3 * w; b.armR.rz = -.7 + .3 * w; b.cap.rz = -w * .1; b.cap.rx = .06 * wave(p * 2); b.cap.sy = 1 + .06 * wave(p * 2); } },
    atk: { n: 12, f(b, p) { b.armL.rz = 1.4; b.armR.rz = -1.4; b.cap.rx = .3 * wave(p); b.hip.py = abs(wave(p)) * .1; } } },
  zinzin: {
    go: { n: 18, f(b, p) { const w = wave(p); b.root.py = .62 - w * .09; b.wingL.rz = w * .75 + .1; b.wingR.rz = -w * .75 - .1; b.wing2L.rz = S(p * TAU - .9) * .7; b.wing2R.rz = -S(p * TAU - .9) * .7; b.body.rx = .15 + .06 * w; b.jaw.sy = 1 + .5 * max(0, w); } },
    atk: { n: 10, f(b, p) { b.root.py = .6; b.wingL.rz = 1; b.wingR.rz = -1; b.body.rx = .6; b.jaw.sy = 2; } } },
  sanglichon: {
    go: { n: 20, f(b, p) { const w = wave(p); b.legFL.rx = w * .7; b.legBR.rx = w * .7; b.legFR.rx = -w * .7; b.legBL.rx = -w * .7; b.body.py = abs(w) * .05; b.body.rz = w * .05; b.head.rx = .1 + .07 * wave(p * 2); b.earL.rz = .2 * w; b.earR.rz = -.2 * w; b.tail.ry = wave(p * 2) * .5; } },
    prep: { n: 12, f(b, p) { const w = wave(p * 2); b.body.rx = .16; b.body.pz = -.12; b.head.rx = .45; b.legFL.rx = -.6 * max(0, w); b.body.px = w * .025; b.tail.rx = .8; b.eyeL.sy = b.eyeR.sy = .7; } },
    atk: { n: 10, f(b, p) { const w = wave(p); b.body.rx = .12 * w + .1; b.body.py = .07 + abs(w) * .12; b.head.rx = .4; b.legFL.rx = b.legFR.rx = -w * 1.1; b.legBL.rx = b.legBR.rx = w * 1.1; b.tail.rx = 1; } } },
  crachou: {
    go: { n: 28, f(b, p) { const w = wave(p); b.stem.rz = w * .13; b.stem2.rz = w * .13; b.head.rz = -w * .22; b.head.rx = .08 * wave(p * 2); b.leafL.rz = .16 * wave(p + .2); b.leafR.rz = -.16 * wave(p + .2); b.stem2.sy = 1 + .05 * wave(p * 2); } },
    atk: { n: 18, f(b, p) { const a = p < .5 ? ss(0, .5, p) : 1 - ss(.5, .62, p); b.stem.rx = -.35 * a + (p > .5 ? .35 * S((p - .5) * TAU) : 0); b.stem2.rx = -.4 * a + (p > .5 ? .4 * S((p - .5) * TAU) : 0); b.head.rx = -.2 * a; const s = 1 + .35 * a; b.head.sx = b.head.sz = s; b.head.sy = 1 + .2 * a; b.jaw.sz = p > .5 ? 1 + .9 * S((p - .5) * TAU) : 1 - .3 * a; b.leafL.rz = .5 * a; b.leafR.rz = -.5 * a; } } },
  petard: {
    go: { n: 18, f(b, p) { const w = wave(p); b.legL.rx = w * 1.1; b.legR.rx = -w * 1.1; b.body.py = abs(w) * .08; b.body.rz = w * .16; b.fuse.rz = -w * .3; } },
    prep: { n: 16, f(b, p) { const w = wave(p * 4), k = p; const s = 1 + k * .3 + w * .06; b.body.sx = b.body.sz = s; b.body.sy = 1 + k * .3 - w * .06; b.body.px = w * .03; b.fuse.sy = 1.3 - k; b.eyeL.sy = b.eyeR.sy = b.eyeL.sx = b.eyeR.sx = 1.15; } },
    atk: { n: 2, f() { } } },
  pincou: {
    go: { n: 18, f(b, p) { const w = wave(p); b.body.py = abs(w) * .05; b.body.rz = w * .07; b.leg1L.rz = w * .4; b.leg2L.rz = -w * .4; b.leg1R.rz = w * .4; b.leg2R.rz = -w * .4; b.armL.ry = -.2 + .15 * w; b.armR.ry = .2 + .15 * w; b.clawL.rz = .3 * wave(p * 2); b.clawR.rz = -.3 * wave(p * 2); b.eyeL.rz = .1 * w; b.eyeR.rz = .1 * w; } },
    atk: { n: 10, f(b, p) { b.armL.ry = -.8; b.armR.ry = .8; b.clawL.rx = b.clawR.rx = .5 * wave(p); } } },
  lapin: { idle: { n: 30, f(b, p) { b.ear.rx = -.12 + .1 * wave(p) + (p > .7 && p < .8 ? .4 : 0); b.head.rx = .06 * wave(p * 2); b.body.sy = 1 + .03 * wave(p * 2); b.head.ry = .3 * S(p * TAU); } }, go: { n: 20, f(b, p) { const j = S(p * Math.PI); b.root.py = j * .32; b.body.rx = .35 * K(p * Math.PI); b.ear.rx = -.7 * j - .1; b.body.sz = 1 + .16 * j; } } },
  poussin: { idle: { n: 30, f(b, p) { const q = p > .5 && p < .8 ? abs(S((p - .5) / .3 * TAU)) : 0; b.body.rx = q * .7; b.head.rx = q * .5; b.head.ry = p < .5 ? .5 * wave(p * 2) : 0; b.wingL.rz = .1; b.wingR.rz = -.1; } }, go: { n: 16, f(b, p) { const w = wave(p); b.body.rz = w * .2; b.body.py = abs(w) * .05; b.wingL.rz = .9 + .5 * wave(p * 2); b.wingR.rz = -.9 - .5 * wave(p * 2); b.head.rx = .15 * wave(p * 2); } } },
  mouton: { idle: { n: 34, f(b, p) { b.head.rx = .75 * ss(.1, .25, p) * (1 - ss(.8, .95, p)) + .06 * wave(p * 6) * (p > .25 && p < .8 ? 1 : 0); b.body.sy = 1 + .02 * wave(p * 2); } }, go: { n: 20, f(b, p) { const w = wave(p); b.legFL.rx = b.legBR.rx = w * .6; b.legFR.rx = b.legBL.rx = -w * .6; b.body.py = abs(w) * .05; b.head.rx = .1 * wave(p * 2); } } },
};

// s : {id,t,run,ph,atk,side,dash,air,vy,hurt,win,ult,kart,lean,dead,intro}
export function heroPose(b, s) {
  const t = s.t, r = s.run, w = S(s.ph), w2 = K(s.ph), id = s.id, br = S(t * 2.6);
  // respiration, clignement
  b.chest.sy = 1 + br * .018 * (1 - r); b.head.rx = br * .025; b.armL.rz = -.25 + br * .03; b.armR.rz = .25 - br * .03;
  const bl = t % 3.4; const bk = bl < .13 || (bl > .28 && bl < .38 && Math.floor(t / 3.4) % 3 === 0) ? .1 : 1; b.eyeL.sy = b.eyeR.sy = bk;
  b.tail1.ry = S(t * 3.1) * .3 + w * .3 * r; b.tail2.ry = S(t * 3.1 - .7) * .35 + S(s.ph - .8) * .35 * r; b.tail3.ry = S(t * 3.1 - 1.4) * .3; b.tail1.rx = -.25 * r - .1 * abs(w) * r;
  b.earL.rz = -.05 + .05 * S(t * 1.7) - .1 * r; b.earR.rz = .05 - .05 * S(t * 1.7 + 1) + .1 * r; b.earL.rx = b.earR.rx = -.3 * r - .12 * abs(w) * r + s.vy * -.05;
  b.cape.rx = .2 + .75 * r + .08 * S(t * 9) * r + .05 * S(t * 2); b.cape2.rx = .15 + .45 * r + .2 * S(t * 9 - 1) * r + .06 * S(t * 2 - .7);
  if (b.hat) { b.hat.rx = -.04 * r + .03 * w2 * r; if (b.hat2) { b.hat2.rz = .1 * S(t * 2.3) + .2 * w * r; b.hat2.rx = -.35 * r; } }
  // course
  b.hip.py = (abs(w2) * .1 - .02) * r; b.hip.rx = .2 * r; b.hip.ry = w * .12 * r; b.hip.rz = -s.lean * .28; b.chest.ry = -w * .22 * r; b.head.rx += -.12 * r; b.head.ry = w * .08 * r; b.head.rz = w * .05 * r + s.lean * .15;
  b.legL.rx = w * 1.15 * r; b.legR.rx = -w * 1.15 * r; b.legL.py = max(0, w2) * .1 * r; b.legR.py = max(0, -w2) * .1 * r; b.footL.rx = max(0, w) * .5 * r; b.footR.rx = max(0, -w) * .5 * r;
  b.armL.rx = -w * 1.0 * r; b.armR.rx = w * .45 * r - .15; b.armL.rz += .3 * r;
  if (id === 'panda') { b.armR.rx += .5; b.weapon.rx = -.9; b.armR.rz = .1; b.hip.rz += w * .1 * r; } if (id === 'manchot') { b.hip.rz += w * .2 * r; b.armL.rz += .4 * r + .1; b.armR.rx = -.1; }
  // attaque
  if (s.atk >= 0) {
    const a = s.atk;
    if (id === 'renarde') { const k = back(cl(a / .55)), e = 1 - ss(.6, 1, a), d = s.side; b.chest.ry = mix(1.25, -1.35, k) * d * e; b.hip.ry += mix(.5, -.5, k) * d * e; b.armR.rx = mix(-.2, -1.35, e); b.armR.rz = .25 - .8 * e; b.weapon.rx = .75 * e; b.weapon.rz = -.4 * d * e; b.armL.rz = -.2 + 1.1 * e; b.head.ry = -b.chest.ry * .7; b.hip.pz = .12 * S(a * Math.PI); }
    if (id === 'panda') { const u = ss(0, .38, a) * (1 - ss(.42, .55, a)), d = ss(.42, .55, a) * (1 - ss(.75, 1, a)); b.armR.rx = .35 - 2.7 * u - 1.2 * d; b.armL.rx = -2.3 * u - 1.2 * d; b.armL.rz = -.5; b.chest.rx = -.4 * u + .55 * d; b.weapon.rx = -.9 - .5 * u + 1.5 * d; b.hip.py += .14 * u - .1 * d; b.root.sy = 1 + .1 * u - .12 * d; b.root.sx = b.root.sz = 1 - .05 * u + .07 * d; b.head.rx += -.2 * u + .25 * d; }
    if (id === 'grenouille') { const e = S(cl(a) * Math.PI); b.armR.rx = -1.7 * e; b.armR.rz = .25 - .5 * e; b.chest.ry = .35 * e; b.weapon.rx = .9 * e; b.armL.rz = .8 * e; b.armL.rx = -.8 * e; b.root.sy = 1 + .06 * S(a * TAU); }
    if (id === 'manchot') { const e = Math.exp(-a * 6); b.armR.rx = .5 * e; b.armR.pz = -.22 * e; b.chest.ry = .35 * e; b.chest.rx = -.35 * e; b.hip.pz = -.16 * e; b.armL.rz += 1.1 * e; b.weapon.sz = 1 - .22 * e; b.weapon.sx = b.weapon.sy = 1 + .22 * e; }
  }
  if (s.dash > 0) { const d = S(cl(s.dash) * Math.PI); b.hip.rx = mix(b.hip.rx, .9, d); b.armL.rx = 1.3 * d; b.armR.rx = 1.1 * d; b.legL.rx = 1.2 * d; b.legR.rx = .6 * d; b.head.rx = -.65 * d; b.root.sz = 1 + .22 * d; b.root.sx = 1 - .1 * d; b.cape.rx = 1.4 * d; }
  if (s.air > 0) { const u = cl(s.vy / 8, -1, 1); b.legL.rx = .7; b.legR.rx = -.5; b.armL.rz = 1.2 - u * .4; b.armR.rz = -1.2 + u * .4; b.armL.rx = b.armR.rx = 0; b.root.sy = 1 + abs(u) * .12; b.root.sx = b.root.sz = 1 - abs(u) * .06; b.hip.rx = .25 * u; b.hip.ry = 0; }
  if (s.spin) b.root.ry = s.spin; if (s.flip) { b.root.rx = s.flip; b.root.py = .6 * (1 - K(s.flip)) * .5; }
  if (s.hurt > 0) { const h = s.hurt; b.chest.rx = -.5 * h; b.head.rx = -.4 * h; b.armL.rz = .9 * h; b.armR.rz = -.9 * h; b.eyeL.sy = b.eyeR.sy = .25; b.root.px = S(t * 70) * .04 * h; }
  if (s.kart) { b.hip.rx = -.12; b.hip.rz = -s.lean * .4; b.legL.rx = b.legR.rx = -1.35; b.armL.rx = b.armR.rx = -1.15; b.armL.rz = -.55; b.armR.rz = .55; b.armL.ry = -s.lean * .4; b.armR.ry = -s.lean * .4; b.head.rx = -.05 + .05 * S(t * 30); b.head.rz = s.lean * .3; b.weapon.sx = b.weapon.sy = b.weapon.sz = .01; b.cape.rx = 1.2 + .1 * S(t * 25); b.hip.py = 0; b.chest.ry = 0; }
  if (s.win) { const h = abs(S(t * 5.2)); b.root.py = h * .42; b.root.sy = 1 + .1 * h - .1 * (h < .15 ? 1 : 0); b.armL.rz = 1.5 + .3 * S(t * 10); b.armR.rz = -1.5 - .3 * S(t * 10); b.armL.rx = b.armR.rx = 0; b.legL.rx = .3 * h; b.legR.rx = -.3 * h; b.head.rx = -.2; b.head.rz = .15 * S(t * 5.2); b.hip.ry = .25 * S(t * 2.6); b.chest.ry = 0; b.eyeL.sy = b.eyeR.sy = .32; if (b.jaw) b.jaw.sy = 1.9; }
  if (s.pose) { const g = S(t * 2.2); b.hip.ry = .1 * g; b.hip.rz = .06 * g; b.head.rz = -.1 * g; b.head.ry = .12 * S(t * 1.1); b.armL.rz = -.1 + .06 * g; b.hip.py = abs(S(t * 2.2)) * .025; if (id === 'renarde') { b.armR.rx = -.5; b.armR.rz = .1; b.weapon.rx = -.6; } if (id === 'panda') { b.armR.rx = -.1; b.armR.rz = -.35; b.weapon.rx = -1.35; b.weapon.rz = .35; } if (id === 'manchot') { b.armR.rx = -.05; b.armL.rz = -.75; } }
  if (s.dead > 0) { const d = ss(0, .6, s.dead); b.root.rx = -1.45 * d; b.root.py = .28 * d; b.armL.rz = 1.2 * d; b.armR.rz = -1.2 * d; b.eyeL.sy = b.eyeR.sy = .12; b.legL.rx = -.3 * d; b.legR.rx = .3 * d; }
}

// s : {t,mode,p,run,ph,hurt}
export const bossPose = {
  roigelato(b, s) {
    const t = s.t, w = S(t * 3); let q = .04 * w; b.crown.rz = .07 * S(t * 2.2); b.crown.py = .05 * w; b.armL.rz = .2 + .2 * w; b.armR.rz = -.2 - .2 * w; b.top.rx = .04 * S(t * 2); b.jaw.sy = 1 + .1 * w;
    if (s.mode === 'prep') { q = -.38 * ss(0, .8, s.p) + .03 * S(t * 40) * s.p; b.armL.rz = -.6; b.armR.rz = .6; b.eyeL.sy = b.eyeR.sy = .65; } if (s.mode === 'air') { q = .3 * K(s.p * Math.PI) ** 2; b.armL.rz = 1.3; b.armR.rz = -1.3; b.crown.py = .35 * S(s.p * Math.PI); b.jaw.sy = 1.9; } if (s.mode === 'land') { q = -.45 * Math.exp(-s.p * 5) * K(s.p * 14); b.crown.py = .7 * abs(S(s.p * 8)) * Math.exp(-s.p * 4); }
    if (s.mode === 'spit') { const u = ss(0, .5, s.p) * (1 - ss(.5, .62, s.p)); q = .22 * u - (s.p > .5 ? .22 * S((s.p - .5) * TAU) : 0); b.top.rx = -.3 * u; b.jaw.sy = 1 + 1.6 * (s.p > .45 ? 1 : u); b.jaw.sx = 1.2; b.armL.rz = 1 * u; b.armR.rz = -1 * u; } if (s.mode === 'roar') { b.jaw.sy = 2.2; b.jaw.sx = 1.3; b.armL.rz = 1.3 + .2 * S(t * 30); b.armR.rz = -1.3 - .2 * S(t * 30); b.top.rx = -.2; q = .1 + .03 * S(t * 30); }
    b.body.sy = 1 + q; b.body.sx = b.body.sz = 1 - q * .55; b.eyeL.sy *= t % 4 < .12 ? .1 : 1; b.eyeR.sy *= t % 4 < .12 ? .1 : 1; if (s.dead) { b.eyeL.sy = b.eyeR.sy = .12; b.body.rz = .1 * S(t * 40); }
  },
  pincemoi(b, s) {
    const t = s.t, r = s.run, w = S(s.ph); b.body.py = .06 * S(t * 3) + abs(w) * .14 * r; b.body.rz = w * .07 * r; for (let i = 1; i < 4; i++) { const k = S(s.ph + i * 2.1); b['leg' + i + 'L'].rz = k * .4 * r + .04 * S(t * 3 + i); b['leg' + i + 'R'].rz = k * .4 * r - .04 * S(t * 3 + i); }
    b.armL.ry = -.1 + .1 * S(t * 2); b.armR.ry = .1 - .1 * S(t * 2 + 1); b.pinL.rz = -.25 + .25 * S(t * 5); b.pinR.rz = .25 - .25 * S(t * 5 + 1); b.eyeL.rz = .1 * S(t * 2.7); b.eyeR.rz = .1 * S(t * 2.7 + .8); b.eyeL.sy = b.eyeR.sy = t % 3.7 < .12 ? .1 : 1; b.hat.rz = .04 * w * r;
    if (s.mode === 'prep') { b.body.py = -.3 * s.p; b.body.px = .05 * S(t * 50) * s.p; b.armL.rz = .7 * s.p; b.armR.rz = -.7 * s.p; b.pinL.rz = -.6 * abs(S(t * 16)); b.pinR.rz = .6 * abs(S(t * 16)); }
    if (s.mode === 'slam') { const u = ss(0, .45, s.p) * (1 - ss(.5, .6, s.p)), d = ss(.5, .6, s.p) * (1 - ss(.8, 1, s.p)), L = s.side > 0; const A = L ? b.armL : b.armR, k = L ? 1 : -1; A.rx = -1.5 * u + .75 * d; A.rz = .5 * k * u; b.body.rz += -.12 * k * u; b.body.rx = -.15 * u + .15 * d; }
    if (s.mode === 'bulles') { b.body.rx = -.2 + .1 * S(t * 18); b.jaw.sy = 2.6; b.armL.rz = .8; b.armR.rz = -.8; } if (s.mode === 'roar') { b.armL.rz = .9 + .1 * S(t * 25); b.armR.rz = -.9 - .1 * S(t * 25); b.pinL.rz = -.5 * abs(S(t * 14)); b.pinR.rz = .5 * abs(S(t * 14)); b.jaw.sy = 3; b.body.rx = -.25; b.hat.py = .15 * abs(S(t * 14)); } if (s.dead) { b.body.rx = Math.PI * .92 * ss(0, .5, s.p); b.body.py = .5; b.eyeL.sy = b.eyeR.sy = .15; }
  },
  hululu(b, s) {
    const t = s.t, f = S(t * 6); b.root.py = .9 + .25 * S(t * 2.4) - .1 * f; b.wingL.rz = .15 + f * .55; b.wingR.rz = -.15 - f * .55; b.wing2L.rz = S(t * 6 - .9) * .5; b.wing2R.rz = -S(t * 6 - .9) * .5; b.legL.rx = .4 + .1 * f; b.legR.rx = .4 - .1 * f; b.head.rz = .16 * S(t * 1.3); b.head.ry = .3 * S(t * .9); b.tail.rx = .15 * f; b.eyeL.sy = b.eyeR.sy = t % 4.1 < .13 ? .1 : 1; b.body.rx = .12 + .3 * s.run; b.earL.rz = -.1 * f; b.earR.rz = .1 * f;
    if (s.mode === 'prep') { b.wingL.ry = -.9 * s.p; b.wingR.ry = .9 * s.p; b.wingL.rz = .6; b.wingR.rz = -.6; b.body.rx = -.3 * s.p; b.root.py += .6 * s.p; } if (s.mode === 'tir') { const u = 1 - ss(.0, .4, s.p); b.wingL.ry = .7 * (1 - u) - .9 * u; b.wingR.ry = -.7 * (1 - u) + .9 * u; b.wingL.rz = b.wingR.rz = 0; b.body.rx = .3; } if (s.mode === 'fonce') { b.body.rx = 1.1; b.head.rx = -.9; b.wingL.rz = -.35; b.wingR.rz = .35; b.wing2L.rz = -.6; b.wing2R.rz = .6; b.root.py = .5; b.head.ry = b.head.rz = 0; } if (s.mode === 'spirale') { b.root.ry = t * 7; b.wingL.rz = b.wingR.rz = 0; b.wing2L.rz = b.wing2R.rz = 0; } if (s.mode === 'roar') { b.wingL.rz = .8 + .1 * S(t * 30); b.wingR.rz = -.8 - .1 * S(t * 30); b.jaw.sy = 1.6; b.jaw.rx = .3; b.body.rx = -.3; b.head.ry = 0; b.eyeL.sx = b.eyeR.sx = b.eyeL.sy = b.eyeR.sy = 1.2; } if (s.dead) { b.root.ry = t * 9; b.root.py = max(.0, .9 - s.p * 1.2); b.eyeL.sy = b.eyeR.sy = .15; }
  },
  magmou(b, s) {
    const t = s.t, r = s.run, w = S(s.ph), br = S(t * 2.2); b.body.py = abs(w) * .12 * r + .03 * br; b.body.rz = w * .09 * r; b.legL.rx = w * .6 * r; b.legR.rx = -w * .6 * r; b.legL.py = max(0, K(s.ph)) * .22 * r; b.legR.py = max(0, -K(s.ph)) * .22 * r; b.chest.sx = b.chest.sz = 1 + .025 * br; b.head.rx = .05 * br; b.head.ry = .15 * S(t * .9); b.armL.rz = -.15 + .1 * br; b.armR.rz = .15 - .1 * br; b.armL.rx = -w * .3 * r; b.armR.rx = w * .3 * r; b.wingL.ry = -.2 + .15 * S(t * 2.2); b.wingR.ry = .2 - .15 * S(t * 2.2); b.wing2L.ry = .2 * S(t * 2.2 - .7); b.wing2R.ry = -.2 * S(t * 2.2 - .7); b.tail1.ry = .3 * S(t * 1.6); b.tail2.ry = .35 * S(t * 1.6 - .8); b.tail3.ry = .35 * S(t * 1.6 - 1.6); b.jaw.rx = .06 + .05 * br; b.eyeL.sy = b.eyeR.sy = t % 3.9 < .13 ? .1 : 1;
    if (s.mode === 'prep') { b.head.rx = -.6 * s.p; b.chest.rx = -.3 * s.p; b.chest.sx = b.chest.sz = 1 + .16 * s.p; b.jaw.rx = .1 + .1 * S(t * 40) * s.p; b.armL.rz = .4 * s.p; b.armR.rz = -.4 * s.p; b.wingL.rz = .5 * s.p; b.wingR.rz = -.5 * s.p; } if (s.mode === 'feu') { b.head.rx = .3; b.chest.rx = .3; b.jaw.rx = .75 + .06 * S(t * 45); b.head.ry = 0; b.wingL.rz = .3; b.wingR.rz = -.3; } if (s.mode === 'stomp') { const u = ss(0, .5, s.p) * (1 - ss(.55, .65, s.p)); b.legL.rx = -.9 * u; b.legL.py = .7 * u; b.body.rz = -.16 * u; b.armL.rz = .7 * u; b.armR.rz = -.9 * u; b.body.py += .1 * u; } if (s.mode === 'roar') { b.head.rx = -.45; b.jaw.rx = .8 + .05 * S(t * 40); b.armL.rz = .8; b.armR.rz = -.8; b.wingL.rz = .7 + .1 * S(t * 20); b.wingR.rz = -.7 - .1 * S(t * 20); b.chest.rx = -.2; b.head.ry = .2 * S(t * 3); } if (s.mode === 'vol') { const f = S(t * 9); b.root.py = 2.6 * S(cl(s.p) * Math.PI); b.wingL.rz = f * .8 + .2; b.wingR.rz = -f * .8 - .2; b.wing2L.rz = S(t * 9 - .8) * .5; b.wing2R.rz = -S(t * 9 - .8) * .5; b.legL.rx = b.legR.rx = .5; } if (s.dead) { b.body.rx = -.5 * ss(0, .4, s.p); b.head.rx = -.4; b.jaw.rx = .6; b.root.px = .1 * S(t * 50); b.eyeL.sy = b.eyeR.sy = .15; b.armL.rz = .8; b.armR.rz = -.8; }
  },
};
