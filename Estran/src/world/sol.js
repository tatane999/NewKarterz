// Ce que tous les lieux partagent : marcher, glisser le long des murs, ne pas traverser les maisons.
import * as THREE from 'three';
const _p = new THREE.Vector3();
// W.floors : { x0, x1, z0, z1, y } plat ; { ax, a, b, y0, y1|dy } en pente ; { cx, cz, r, y } rond ; { f(x, z) } relief. W.solid : boîtes, W.round : cylindres.
export function marchable(W) {
  const F = W.floors, fy = (f, x, z) => { if (f.cx != null) return Math.hypot(x - f.cx, z - f.cz) < f.r ? f.y : null; if (x < f.x0 || x > f.x1 || z < f.z0 || z > f.z1) return null; if (f.f) { const y = f.f(x, z); return y > W.lvl.value - .12 ? y : null; } const y1 = f.dy ? f.dy() : f.y1; if (f.ax) { const t = Math.max(0, Math.min(1, ((f.ax === 'x' ? x : z) - f.a) / (f.b - f.a))); return f.y0 + (y1 - f.y0) * t + (f.arc ? Math.sin(t * Math.PI) * f.arc : 0); } return f.dy ? y1 : f.y; };
  W.ground = (x, z, y) => { if (y >= 9) return W.top(x, z); let b = null; for (const f of F) { const h = fy(f, x, z); if (h != null && h <= y + .75 && h > y - 1.1 && (b == null || h > b)) b = h; } return b; };
  W.top = (x, z) => { let b = null; for (const f of F) { const h = fy(f, x, z); if (h != null && (b == null || h > b)) b = h; } return b; };
  W.push = (p, r, extra) => { for (const o2 of W.round) { const dx = p.x - o2.x, dz = p.z - o2.z, d = Math.hypot(dx, dz), m = o2.r + r; if (d < m && d > 1e-4) { p.x = o2.x + dx / d * m; p.z = o2.z + dz / d * m; } } if (extra) for (const o2 of extra) { const dx = p.x - o2.x, dz = p.z - o2.z, d = Math.hypot(dx, dz), m = o2.r + r; if (d < m && d > 1e-4) { p.x = o2.x + dx / d * m; p.z = o2.z + dz / d * m; } } for (const b of W.solid) { if (p.y > b.h - .2 || p.y < b.y - 1.6) continue; const dx = p.x - b.x, dz = p.z - b.z, lx = dx * b.c - dz * b.s, lz = dx * b.s + dz * b.c, ox = b.w + r - Math.abs(lx), oz = b.d + r - Math.abs(lz); if (ox > 0 && oz > 0) { let nx = lx, nz = lz; if (ox < oz) nx += Math.sign(lx || 1) * ox; else nz += Math.sign(lz || 1) * oz; p.x = b.x + nx * b.c + nz * b.s; p.z = b.z - nx * b.s + nz * b.c; } } };
  // avance p de (dx,dz) en glissant le long des murs ; p.y suit le sol
  W.walk = (p, dx, dz, r = .36, extra) => { const t = _p; const go = (a, b) => { t.set(p.x + a, p.y, p.z + b); W.push(t, r, extra); W.push(t, r, extra); const y = W.ground(t.x, t.z, p.y); if (y == null) return false; p.set(t.x, y, t.z); return true; }; return go(dx, dz) || go(dx, 0) || go(0, dz); };
  W.inside = (x, y, z) => { for (const b of W.solid) { if (y > b.h || y < b.y) continue; const dx = x - b.x, dz = z - b.z; if (Math.abs(dx * b.c - dz * b.s) < b.w + .25 && Math.abs(dx * b.s + dz * b.c) < b.d + .25) return true; } return false; };
  return W;
}
