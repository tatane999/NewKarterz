import * as THREE from 'three';
// bruit raccordable : pentes (rg), réseau de cellules (b), nuage (a)
let memo = null;
export function bruit(n = 256) {
  if (memo) return memo;
  const R = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }, h = new Float32Array(n * n), g = (q, sd) => { const a = new Float32Array(q * q); for (let i = 0; i < q * q; i++) a[i] = R(i + sd * 977); return a; }; let k = 1;
  for (const q of [8, 16, 32, 64]) { const a = g(q, q); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const u = x / n * q, v = y / n * q, i = u | 0, j = v | 0, fu = u - i, fv = v - j, su = fu * fu * (3 - 2 * fu), sv = fv * fv * (3 - 2 * fv), A = a[j * q + i], B = a[j * q + (i + 1) % q], D = a[(j + 1) % q * q + i], E = a[(j + 1) % q * q + (i + 1) % q]; h[y * n + x] += k * ((A + (B - A) * su) * (1 - sv) + (D + (E - D) * su) * sv); } k *= .5; }
  const m = 9, px = [], py = []; for (let i = 0; i < m * m; i++) { px.push((i % m + .12 + .76 * R(i + 5000)) / m); py.push(((i / m | 0) + .12 + .76 * R(i + 9000)) / m); } const d = new Uint8Array(n * n * 4);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = (y * n + x) * 4, q = (a, b) => h[((b + n) % n) * n + (a + n) % n], gx = q(x + 1, y) - q(x - 1, y), gy = q(x, y + 1) - q(x, y - 1); let a = 9, b = 9; const cx = x / n * m | 0, cy = y / n * m | 0; for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const ii = cx + i, jj = cy + j, kx = (ii + m) % m, ky = (jj + m) % m, dx = px[ky * m + kx] + (ii - kx) / m - x / n, dy = py[ky * m + kx] + (jj - ky) / m - y / n, r = dx * dx + dy * dy; if (r < a) { b = a; a = r; } else if (r < b) b = r; } d[o] = Math.max(0, Math.min(255, 128 + gx * 900)); d[o + 1] = Math.max(0, Math.min(255, 128 + gy * 900)); d[o + 2] = Math.min(255, (Math.sqrt(b) - Math.sqrt(a)) * m * 255); d[o + 3] = Math.min(255, h[y * n + x] / 1.875 * 255); }
  const t = new THREE.DataTexture(d, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return memo = t;
}
