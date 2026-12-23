"""Outils communs : surfaces implicites (numpy), maillage, rendu d'argile (Cycles), export compact.
Repère du jeu partout : x vers la gauche du personnage, y en haut, z devant. Mètres."""
import numpy as np, json, base64, os
from skimage.measure import marching_cubes
import fast_simplification as fsimp
from scipy.interpolate import PchipInterpolator

def V(*a): return np.array(a, float)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def capsule(p, a, b, ra, rb=None):
    rb = ra if rb is None else rb; a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def ellipsoid(p, c, r, M=None):
    q = p - np.asarray(c, float); q = q @ np.asarray(M).T if M is not None else q; r = np.asarray(r, float); k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def polycap(p, pts, rad, k=.006):  # chaîne de capsules effilées
    d = None
    for i in range(len(pts) - 1): c = capsule(p, pts[i], pts[i + 1], rad[i], rad[i + 1]); d = c if d is None else np.minimum(d, c)
    return d
def gauss(x, y, cx, cy, sx, sy): return np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax]
def curve(xs, ys): f = PchipInterpolator(xs, ys, extrapolate=True); return f

def mesh(f, lo, hi, step, target=None, normals=True):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); n = np.ceil((hi - lo) / step).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * step for i in range(3)]; D = np.empty(n, np.float32)
    for i in range(0, n[0], 12): X = np.stack(np.meshgrid(ax[0][i:i + 12], ax[1], ax[2], indexing='ij'), -1); D[i:i + 12] = f(X.reshape(-1, 3)).reshape(X.shape[:3])
    v, t, _, _ = marching_cubes(D, 0, spacing=(step,) * 3); v = v + lo; t = t[:, ::-1]
    if target and len(t) > target: v, t = fsimp.simplify(v.astype(np.float32), t.astype(np.int32), target_count=target, agg=3); v = v.astype(float)
    v = project(f, v, 3); N = grad(f, v) if normals else None
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0: t = t[:, ::-1]   # volume signé : faces vers l'extérieur
    return v, t, N
def grad(f, v, e=6e-4): g = np.stack([f(v + e * np.eye(3)[i]) - f(v - e * np.eye(3)[i]) for i in range(3)], -1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
def project(f, v, it=3):
    for _ in range(it): d = f(v); e = 6e-4; g = np.stack([f(v + e * np.eye(3)[i]) - f(v - e * np.eye(3)[i]) for i in range(3)], -1) / (2 * e); v = v - (np.clip(d, -.004, .004) / np.maximum((g * g).sum(1), .2))[:, None] * g
    return v
def vnormals(v, t):
    n = np.zeros_like(v); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; g = np.cross(b - a, c - a)
    for i in range(3): np.add.at(n, t[:, i], g)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
def weld(v, t, eps=1e-5):
    k = np.round(v / eps).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return v[i], inv.reshape(-1)[t], i
def clean(v, t):
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; u, inv = np.unique(t, return_inverse=True); return v[u], inv.reshape(-1, 3), u

def tranche(v, t, n, s, *autres):
    """garde la partie s > 0 d'un maillage en coupant net les triangles traversés (s : champ par sommet)"""
    from collections import defaultdict
    I = s[t] > 0; k = I.sum(1); T = t[k == 3].tolist(); V_ = [v]; N_ = [n]; A_ = [[a] for a in autres]; m = {}; nb = len(v); nv, nn, na = [], [], [[] for _ in autres]
    def cr(a, b):
        q = (a, b) if a < b else (b, a)
        if q not in m: a, b = q; w = s[a] / (s[a] - s[b]); m[q] = nb + len(nv); nv.append(v[a] * (1 - w) + v[b] * w); nn.append(n[a] * (1 - w) + n[b] * w); [na[i].append(x[a] * (1 - w) + x[b] * w) for i, x in enumerate(autres)]
        return m[q]
    for tr, inn, c in zip(t[(k == 1) | (k == 2)], I[(k == 1) | (k == 2)], k[(k == 1) | (k == 2)]):
        j = int(np.argmax(inn)) if c == 1 else int(np.argmin(inn)); a, b, d = int(tr[j]), int(tr[(j + 1) % 3]), int(tr[(j + 2) % 3]); ab, ad = cr(a, b), cr(a, d)
        if c == 1: T.append([a, ab, ad])
        else: T += [[ab, b, d], [ab, d, ad]]
    if nv: V_.append(np.array(nv)); N_.append(np.array(nn)); [A_[i].append(np.array(x)) for i, x in enumerate(na)]
    v2 = np.concatenate(V_); n2 = np.concatenate(N_); v2, T, u = clean(v2, np.array(T)); n2 = n2[u]; n2 /= np.maximum(np.linalg.norm(n2, axis=1, keepdims=True), 1e-9); return (v2, T, n2, *[np.concatenate(x)[u] for x in A_])
# ---------- Blender
def B(v): v = np.asarray(v); return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)          # jeu -> Blender
def J(v): v = np.asarray(v); return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)          # Blender -> jeu
def reset():
    import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); return bpy
def obj(name, v, f, col=None, smooth=True):
    import bpy; m = bpy.data.meshes.new(name); m.from_pydata(B(v).tolist(), [], [list(map(int, q)) for q in f]); m.update(); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
    if smooth: m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    if col is not None: mt = bpy.data.materials.new(name); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .75; m.materials.append(mt)
    return o
def lire(o, ev=True):
    import bpy; d = o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if ev else o; m = d.to_mesh(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); m.calc_loop_triangles(); t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); d.to_mesh_clear(); return J(v.reshape(-1, 3)), t.reshape(-1, 3)
def argile(out, views, res=(420, 560), spp=20, target=(0, 1.46, 0), dist=1.0, fov=22):
    """planche de vues : views = [(azimut, élévation)]"""
    import bpy, math; from PIL import Image; from mathutils import Vector; s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    L = bpy.data.lights.new('s', 'SUN'); L.energy = 2.6; L.angle = .05; lo = bpy.data.objects.new('s', L); lo.rotation_euler = (math.radians(50), 0, math.radians(38)); s.collection.objects.link(lo); c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); s.collection.objects.link(co); s.camera = co; c.angle = math.radians(fov); c.sensor_fit = 'VERTICAL'; ims = []
    for i, vw in enumerate(views):
        az, el = vw[:2]; tg = vw[2] if len(vw) > 2 else target; ds = vw[3] if len(vw) > 3 else dist; a, e = math.radians(az), math.radians(el); p = np.array(tg) + ds * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); co.location = Vector(B(p)); co.rotation_euler = (Vector(B(np.array(tg))) - co.location).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = f'/tmp/_arg{os.getpid()}_{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).convert('RGB'))
    W = Image.new('RGB', (sum(i.width for i in ims), ims[0].height)); x = 0
    for i in ims: W.paste(i, (x, 0)); x += i.width
    W.save(out)
