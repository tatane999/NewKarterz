"""Lumière précalculée du port : dépliage unique puis cuisson Cycles (ciel + rebonds du soleil, sans l'ombre directe du soleil, qui reste vive dans le jeu).
python cuisson.py scene.npz [taille] [rayons] -> assets/slice/port.json + port_lum.webp"""
import sys, os, json, time, gzip, base64; sys.path.insert(0, os.path.dirname(__file__)); import numpy as np, bpy, math; from mathutils import Vector; from geo import ENSEIGNE, VERRE, FILET, LAMPE, UNI
from PIL import Image
src = sys.argv[1]; R = int(sys.argv[2]) if len(sys.argv) > 2 else 2048; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 48; D = dict(np.load(src)); v, t = D['v'], D['t']; t0 = time.time(); B = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = 4
me = bpy.data.meshes.new('port'); me.from_pydata(B(v).tolist(), [], t.tolist()); me.update(); o = bpy.data.objects.new('port', me); s.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
# albédo moyen par sommet pour les rebonds de couleur
MOY = np.array([[.97, .95, .91], [.79, .71, .63], [.81, .74, .64], [.38, .43, .56], [.92, .91, .88], [.72, .57, .41], [.83, .73, .54], [.51, .72, .33], [.68, .61, .57], [.94, .87, .7], [.95, .94, .94], [.59, .56, .5], [.25, .35, .5], [.8, .8, .8], [1, .95, .8], [1, 1, 1], [1, 1, 1]]); al = np.clip(MOY[D['lay'].astype(int)] * D['ti'], 0, 1) ** 1.6
ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[al, np.ones(len(al))].ravel())
def chrono(x): print(' ', x, round(time.time() - t0, 1), 's', flush=True)
# dépliage : chaque face est projetée selon sa normale, îlots regroupés, plus d'importance près du quai
def deplie():
    """îlots = composantes connexes de facettes coplanaires contiguës ; rangement par étagères"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1) / 2; fn /= np.maximum(2 * ar[:, None], 1e-12); k = np.round(v * 2000).astype(np.int64); _, pid = np.unique(k, axis=0, return_inverse=True); pid = pid.ravel(); ed = {}; E = np.sort(np.concatenate([pid[t[:, [0, 1]]], pid[t[:, [1, 2]]], pid[t[:, [2, 0]]]]), 1); fi = np.tile(np.arange(len(t)), 3); od = np.lexsort((E[:, 1], E[:, 0])); E, fi = E[od], fi[od]; same = (E[1:] == E[:-1]).all(1); i, j = fi[:-1][same], fi[1:][same]; lay = D['lay'][t[:, 0]]; ok = ((fn[i] * fn[j]).sum(1) > .80) & (lay[i] == lay[j]); i, j = i[ok], j[ok]; n, lab = connected_components(coo_matrix((np.ones(len(i)), (i, j)), shape=(len(t), len(t))), directed=False)
    # normale moyenne de l'îlot ; les îlots trop courbes sont recoupés par direction dominante
    N_ = np.zeros((n, 3)); [np.add.at(N_[:, q], lab, fn[:, q] * ar) for q in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9); mal = (fn * N_[lab]).sum(1) < .45; dom = np.abs(fn).argmax(1) * 2 + (np.take_along_axis(fn, np.abs(fn).argmax(1)[:, None], 1)[:, 0] > 0); bad = np.zeros(n, bool); np.logical_or.at(bad, lab, mal); lab2 = np.where(bad[lab], lab * 7 + 1 + dom, lab * 7); _, lab = np.unique(lab2, return_inverse=True); n = lab.max() + 1; N_ = np.zeros((n, 3)); [np.add.at(N_[:, q], lab, fn[:, q] * ar) for q in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9)
    up = np.where(np.abs(N_[:, 1:2]) > .9, [[0, 0, -1.]], [[0, 1., 0]]); tx = np.cross(up, N_); tx /= np.maximum(np.linalg.norm(tx, axis=1, keepdims=True), 1e-9); ty = np.cross(N_, tx); P = v[t]; L3 = np.repeat(lab[:, None], 3, 1); u = np.stack([(P * tx[L3]).sum(2), (P * ty[L3]).sum(2)], 2); mi = np.full((n, 2), 1e9); ma = np.full((n, 2), -1e9); [np.minimum.at(mi, lab, u[:, q]) for q in range(3)]; [np.maximum.at(ma, lab, u[:, q]) for q in range(3)]; ce = np.zeros((n, 3)); w = np.zeros(n); np.add.at(w, lab, ar); [np.add.at(ce[:, q], lab, P[:, :, q].mean(1) * ar) for q in range(3)]; ce /= np.maximum(w[:, None], 1e-12)
    dist = np.maximum(np.maximum(np.abs(ce[:, 0]) - 38, 0), np.maximum(np.maximum(-15 - ce[:, 2], ce[:, 2] - 14), 0)); den = 1 / (1 + dist / 9); lig = np.zeros(n); lig[lab] = lay; den = np.where(ce[:, 1] < -1.7, den * .3, den); den = np.where((ma - mi).max(1) < .35, den * .55, den); sz = (ma - mi) * den[:, None]; GR = (w * den * den > .42) & (sz.min(1) > .22); gros = np.where(GR)[0]; tr = sz[:, 1] > sz[:, 0]; W = np.where(tr, sz[:, 1], sz[:, 0]); H = np.where(tr, sz[:, 0], sz[:, 1]); od = gros[np.argsort(-H[gros], kind='stable')]; pad = 3.0
    def range_(q):
        X = np.zeros(n); Y = np.zeros(n); x = y = pad; h = 0; w_ = np.ceil(W * q) + pad; h_ = np.ceil(H * q) + pad
        for k_ in od:
            if x + w_[k_] > R - 1: x = pad; y += h; h = 0
            X[k_], Y[k_] = x, y; x += w_[k_]; h = max(h, h_[k_])
        return X, Y, y + h
    lo, hi = 1., 80.
    for _ in range(16): m = (lo + hi) / 2; _, _, yy = range_(m); lo, hi = (m, hi) if yy < R - 2 else (lo, m)
    X, Y, _ = range_(lo); z = (u - mi[L3]) * den[L3][..., None] * lo; z = np.where(tr[L3][..., None], z[..., ::-1], z); z = z + np.stack([X, Y], 1)[L3] + .5; print('îlots', n, 'dans la carte', len(gros), 'texels/m', round(lo, 1), flush=True); return z / R, GR[lab]
L, GRF = deplie(); chrono('dépliage'); # deux objets : 'carte' (grandes surfaces) et 'detail' (lumière par sommet)
bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
def objet(nom, sel, uv=None):
    T = t[sel]; me = bpy.data.meshes.new(nom); nv = len(T) * 3; idx = T.ravel(); me.vertices.add(nv); me.vertices.foreach_set('co', B(v[idx]).astype('f4').ravel()); me.loops.add(nv); me.loops.foreach_set('vertex_index', np.arange(nv, dtype='i4')); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, nv, 3, dtype='i4')); me.update(calc_edges=True); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[al[idx], np.ones(nv)].astype('f4').ravel())
    if uv is not None: q = me.uv_layers.new(name='l'); q.data.foreach_set('uv', uv.reshape(-1).astype('f4'))
    me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.attributes.new('sharp_face', 'BOOLEAN', 'FACE') if False else None; me.normals_split_custom_set_from_vertices(B(D['n'][idx]).tolist()); o = bpy.data.objects.new(nom, me); s.collection.objects.link(o); return o
o = objet('carte', GRF, L[GRF]); od_ = objet('detail', ~GRF); od_.data.color_attributes.new('lum', 'FLOAT_COLOR', 'POINT'); chrono('objets')
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; nt.links.new(at.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 1; bs.inputs['Specular IOR Level'].default_value = 0; im = bpy.data.images.new('b', R, R, float_buffer=True); tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = im; nt.nodes.active = tn; o.data.materials.append(m); od_.data.materials.append(m)
# la mer renvoie du bleu
sm = bpy.data.meshes.new('mer'); sm.from_pydata([(-300, -300, -1.5), (300, -300, -1.5), (300, 300, -1.5), (-300, 300, -1.5)], [], [(0, 1, 2, 3)]); so = bpy.data.objects.new('mer', sm); s.collection.objects.link(so); mm = bpy.data.materials.new('mer'); mm.use_nodes = True; mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .42, .52, 1); mm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; sm.materials.append(mm)
F = D['F']
if len(F): # végétation : ombre douce approchée par des boules
    bv, bf = [], []; ic = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1], [-1, 0, 0], [0, 0, -1], [0, -1, 0]]) * .55; fi = [(0, 2, 1), (0, 1, 4), (0, 4, 3), (0, 3, 2), (5, 1, 2), (5, 4, 1), (5, 3, 4), (5, 2, 3)]; k = 0
    for q in F:
        if q[7] == 6: continue
        bv.append(q[:3] + ic * q[3]); bf += [tuple(k + j for j in x) for x in fi]; k += 6
    bm = bpy.data.meshes.new('veg'); bm.from_pydata(B(np.concatenate(bv)).tolist(), [], bf); bo = bpy.data.objects.new('veg', bm); s.collection.objects.link(bo); bmt = bpy.data.materials.new('veg'); bmt.use_nodes = True; bmt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .34, .10, 1); bm.materials.append(bmt)
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; gr = w.node_tree.nodes.new('ShaderNodeValToRGB'); tc = w.node_tree.nodes.new('ShaderNodeTexCoord'); sx = w.node_tree.nodes.new('ShaderNodeSeparateXYZ'); w.node_tree.links.new(tc.outputs['Generated'], sx.inputs[0]); w.node_tree.links.new(sx.outputs[2], gr.inputs[0]); w.node_tree.links.new(gr.outputs[0], bg.inputs[0]); gr.color_ramp.elements[0].color = (.86, .84, .95, 1); gr.color_ramp.elements[1].color = (.36, .56, 1.0, 1); bg.inputs[1].default_value = 1.0
su = bpy.data.lights.new('s', 'SUN'); su.energy = 3.0; su.angle = .02; su.color = (1, .90, .72); lo = bpy.data.objects.new('s', su); d = Vector((.52, -.58, .62)); lo.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(lo)
s.cycles.samples = SPP; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 3; s.cycles.use_denoising = False; s.render.bake.margin = 3; s.render.bake.use_pass_color = False; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
s.render.bake.margin_type = 'EXTEND'
def choisit(x): bpy.ops.object.select_all(action='DESELECT'); x.select_set(True); bpy.context.view_layer.objects.active = x
def cuit(dire, ind, soleil, ciel, spp):
    su.energy = 3.0 if soleil else 0; bg.inputs[1].default_value = ciel; s.cycles.samples = spp; b = s.render.bake; b.use_pass_direct = dire; b.use_pass_indirect = ind; b.target = 'IMAGE_TEXTURES'; choisit(o); bpy.ops.object.bake(type='DIFFUSE'); a = np.empty(R * R * 4, np.float32); im.pixels.foreach_get(a); chrono('carte')
    b.target = 'VERTEX_COLORS'; choisit(od_); q = od_.data.color_attributes['lum']; od_.data.color_attributes.active_color = q; s.cycles.samples = max(8, spp // 2); bpy.ops.object.bake(type='DIFFUSE'); c = np.empty(len(q.data) * 4, np.float32); q.data.foreach_get('color', c); chrono('détails'); return a.reshape(R, R, 4)[..., :3].copy(), c.reshape(-1, 4)[:, :3].copy()
c1, d1 = cuit(True, True, False, 1.0, SPP); c2, d2 = cuit(False, True, True, 0.0, SPP); lum = c1 * .80 + c2 * .85; lumv = d1 * .80 + d2 * .85
# lissage de la lumière par sommet : moyenne par facette puis par position
k_ = np.round(v[t[~GRF].ravel()] * 400).astype('i8'); nk = np.round(D['n'][t[~GRF].ravel()] * 3).astype('i8'); _, g_ = np.unique(np.c_[k_, nk], axis=0, return_inverse=True); g_ = g_.ravel(); ac = np.zeros((g_.max() + 1, 3)); [np.add.at(ac[:, c], g_, lumv[:, c]) for c in range(3)]; ac /= np.bincount(g_)[:, None]; T3 = g_.reshape(-1, 3)
for _ in range(3): # diffusion le long des arêtes : efface le grain sans traverser les pièces
    q = np.zeros_like(ac); c = np.zeros(len(ac)); mo = ac[T3].mean(1); [np.add.at(q, T3[:, i], mo) for i in range(3)]; [np.add.at(c, T3[:, i], 1) for i in range(3)]; ac = ac * .45 + .55 * q / np.maximum(c, 1)[:, None]
lumv = ac[g_]
# débruitage : non local, guidé par rien d'autre que la lumière (chaque îlot est lisse)
from scipy import ndimage as nd
def bilat(a, r=2, sg=.16):
    out = np.zeros_like(a); w_ = np.zeros(a.shape[:2] + (1,)); la = np.log(a.mean(2, keepdims=True) + .02)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1): b = np.roll(a, (dy, dx), (0, 1)); lb = np.roll(la, (dy, dx), (0, 1)); k = np.exp(-(dx * dx + dy * dy) / (r * r) - ((la - lb) / sg) ** 2) * (b.sum(2, keepdims=True) > 1e-4); out += b * k; w_ += k
    return np.where(w_ > 0, out / np.maximum(w_, 1e-6), a)
lum = np.stack([nd.median_filter(lum[..., c], 3) for c in range(3)], -1); lum = bilat(bilat(lum)); print('lumière moyenne', lum[lum.sum(2) > .01].mean(0), np.percentile(lum[lum.sum(2) > .01], [5, 50, 95]))
e = np.sqrt(np.clip(lum / 2.2, 0, 1)); Image.fromarray((e[::-1] * 255).astype('u1')).save('assets/slice/port_lum.webp', quality=88, method=6)
# export : sommets re-partagés quand tout coïncide
q = lambda a, k, ty: np.round(a * k).astype(ty); sh = t.ravel(); VL = np.zeros((len(t) * 3, 3)); LU = np.zeros((len(t) * 3, 2)); g3 = np.repeat(GRF, 3); LU[g3] = L[GRF].reshape(-1, 2); VL[~g3] = np.sqrt(np.clip(lumv / 2.2, 0, 1)); fl = np.stack([D['lay'], np.clip(D['vent'], 0, 1) * 255, D['grp']], 1)[sh]
cu2 = np.c_[q(v[sh], 280, 'i4'), q(D['n'][sh], 60, 'i4') * 2, q(D['uv'][sh], 900, 'i4'), q(LU, 65535, 'i4'), np.round(fl).astype('i4'), g3.astype('i4'), np.round(np.clip(D['ti'][sh] * 180, 0, 255)).astype('i4'), q(VL, 85, 'i4') * 3]
U, inv = np.unique(cu2, axis=0, return_inverse=True); T = inv.reshape(-1, 3); T = T[np.lexsort((T[:, 0], D['grp'][t[:, 0]]))]; n = len(U); z = lambda a: base64.b64encode(gzip.compress(a.tobytes(), 9)).decode()
UV = U[:, 6:8]; hors = np.abs(UV).max(); assert hors < 32767, hors
J = dict(n=n, tris=len(T), pos=z(U[:, :3].astype('<i2')), nor=z(np.c_[U[:, 3:6], 0 * U[:, :1]].astype('i1')), uv=z(UV.astype('<i2')), lu=z(U[:, 8:10].astype('<u2')), fl=z(U[:, 10:14].astype('u1')), ti=z(np.c_[U[:, 14:17], 0 * U[:, :1]].astype('u1')), vl=z(np.c_[U[:, 17:20], 0 * U[:, :1]].astype('u1')), idx=z(T.astype('<u4')), sd=dict(x=-38, z=-7, pas=.25, nx=D['SD'].shape[1], nz=D['SD'].shape[0], d=z(D['SD'])), nf=len(F), veg=z(F.astype('<f4')))
json.dump(J, open('assets/slice/port.json', 'w'), separators=(',', ':')); print('sommets', n, 'triangles', len(T), os.path.getsize('assets/slice/port.json') // 1024, 'Ko', os.path.getsize('assets/slice/port_lum.webp') // 1024, 'Ko', round(time.time() - t0, 1), 's')
