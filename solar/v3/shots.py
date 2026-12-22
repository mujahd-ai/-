"""Cycles shots for the v3 reel.
usage: python shots.py SHOT [--frames a,b,c | --range a b] [--w 720] [--spp 16] [--out frames]
Frame numbers are global film frames (25 fps)."""
import bpy, json, math, sys, os, time, argparse
import numpy as np
from mathutils import Vector, Matrix

ap = argparse.ArgumentParser()
ap.add_argument('shot'); ap.add_argument('--frames'); ap.add_argument('--range', nargs=2, type=int)
ap.add_argument('--step', type=int, default=1); ap.add_argument('--offset', type=int, default=0)
ap.add_argument('--w', type=int, default=720); ap.add_argument('--spp', type=int, default=16); ap.add_argument('--out', default='frames')
A = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(f'{HERE}/timing.json')); FPS = T['fps']; SC = T['scenes']; SEG = T['seg']
w = lambda i, j: SEG[i]['w'][j]
rng = np.random.default_rng(7)

clamp = lambda x, a=0., b=1.: max(a, min(b, x))
prog = lambda t, a, b: clamp((t - a) / (b - a))
eo = lambda x: 1 - (1 - clamp(x)) ** 4
eio = lambda x: (lambda x: 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2)(clamp(x))
sm = lambda x: (lambda x: x * x * (3 - 2 * x))(clamp(x))
lerp = lambda a, b, x: a + (b - a) * x
vl = lambda a, b, x: Vector(a).lerp(Vector(b), x)

def hexc(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)

# ---------------------------------------------------------------- scene setup
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; C = S.cycles
C.device = 'CPU'; C.samples = A.spp; C.use_adaptive_sampling = False
C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'
C.use_light_tree = False; C.max_bounces = 4; C.diffuse_bounces = 2; C.glossy_bounces = 2; C.transmission_bounces = 2; C.transparent_max_bounces = 6
C.caustics_reflective = C.caustics_refractive = False; C.sample_clamp_indirect = 4
S.render.use_persistent_data = True
if os.environ.get('TH'): S.render.threads_mode = 'FIXED'; S.render.threads = int(os.environ['TH'])
S.render.resolution_x = A.w; S.render.resolution_y = A.w * 16 // 9
S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 96
S.view_settings.view_transform = 'Khronos PBR Neutral'
C.denoising_prefilter = 'FAST'
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True
BG = next(n for n in W.node_tree.nodes if n.type == 'BACKGROUND')
def world(col, s): BG.inputs[0].default_value = hexc(col); BG.inputs[1].default_value = s

COL = bpy.context.collection
def link(o, parent=None):
    COL.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new('e', None); o.location = loc; return link(o, parent)

def mat(col='#ffffff', rough=.6, metal=0., emit=None, es=0., coat=0., tex=None, spec=.5, bump=0., scale=None):
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = hexc(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .03
    if emit: b.inputs['Emission Color'].default_value = hexc(emit); b.inputs['Emission Strength'].default_value = es
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{HERE}/tex/{tex}', check_existing=True)
        nt.links.new(t.outputs[0], b.inputs['Emission Color' if emit else 'Base Color'])
        if scale:
            u = nt.nodes.new('ShaderNodeUVMap'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale
            nt.links.new(u.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 6
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
        nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    m['b'] = b.name; return m
def bsdf(m): return m.node_tree.nodes[m['b']]
def setem(m, s): bsdf(m).inputs['Emission Strength'].default_value = s
def setcol(m, a, b, k):
    a, b = hexc(a), hexc(b); bsdf(m).inputs['Base Color'].default_value = [lerp(x, y, k) for x, y in zip(a, b)]
def glassmat(tint='#dfe8ea', refl=1.45):
    m = bpy.data.materials.new('g'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); f = nt.nodes.new('ShaderNodeFresnel')
    f.inputs[0].default_value = refl; t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = hexc(tint)
    g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02
    # the Fresnel node inverts the IOR on back faces (black total reflection on thin panes), so undo that
    ge = nt.nodes.new('ShaderNodeNewGeometry'); ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 1 / refl - refl; ma.inputs[2].default_value = refl
    nt.links.new(ge.outputs['Backfacing'], ma.inputs[0]); nt.links.new(ma.outputs[0], f.inputs[0])
    nt.links.new(f.outputs[0], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(g.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
    return m

def mesh(name, v, f, m=None, parent=None, uv=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f])
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.asarray(uv, dtype=np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.update(); o = bpy.data.objects.new(name, me)
    if m: me.materials.append(m)
    return link(o, parent)
BOXF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def box(size, loc, m, parent=None, bev=.015, seg=2):
    x, y, z = [s / 2 for s in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    o = mesh('b', v, BOXF, m, parent, uv=[(0, 0), (1, 0), (1, 1), (0, 1)] * 6); o.location = loc
    if bev:
        b = o.modifiers.new('b', 'BEVEL'); b.width = min(bev, min(size) * .45); b.segments = seg; b.limit_method = 'NONE'
        if seg > 2: o.data.polygons.foreach_set('use_smooth', [True] * 6)
    return o
def bx(x0, x1, y0, y1, z0, z1, m, parent=None, bev=.015):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, parent, bev)
def cyl(r, h, loc, m, parent=None, n=48, r2=None, bev=0.):
    r2 = r if r2 is None else r2
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    prof = [(r - bev, 0), (r, bev), (r2, h - bev), (r2 - bev, h)] if bev else [(r, 0), (r2, h)]
    v = [(q * math.cos(t), q * math.sin(t), z) for q, z in prof for t in a]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)]
    f += [tuple(range(n))[::-1], tuple((len(prof) - 1) * n + i for i in range(n))]
    o = mesh('c', v, f, m, parent); o.location = loc
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4 and not bev
    return o
def plane(w_, h_, loc, m, parent=None, rot=(0, 0, 0)):
    o = mesh('p', [(-w_ / 2, -h_ / 2, 0), (w_ / 2, -h_ / 2, 0), (w_ / 2, h_ / 2, 0), (-w_ / 2, h_ / 2, 0)], [(0, 1, 2, 3)], m, parent, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    o.location = loc; o.rotation_euler = rot; return o

SUN = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); link(SUN)
def sun(az, el, s, col='#fff2dc', ang=2.5):
    """az: degrees, 0 = from the camera (-Y), positive = from the right"""
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    SUN.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); SUN.data.energy = s; SUN.data.color = hexc(col)[:3]; SUN.data.angle = math.radians(ang)
def area(loc, target, size, power, col='#ffffff'):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'DISK'; l.size = size; l.energy = power; l.color = hexc(col)[:3]
    o = link(bpy.data.objects.new('a', l)); o.location = loc; o.rotation_euler = (Vector(loc) - Vector(target)).to_track_quat('Z', 'Y').to_euler(); return o

CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(CAM); S.camera = CAM
CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 36; CAM.data.clip_end = 2000
def cam(pos, tgt, lens=50, sy=0., dof=None, fstop=2.8):
    p, q = Vector(pos), Vector(tgt); CAM.location = p; CAM.rotation_euler = (p - q).to_track_quat('Z', 'Y').to_euler()
    CAM.data.lens = lens; CAM.data.shift_y = sy
    CAM.data.dof.use_dof = dof is not None
    if dof is not None: CAM.data.dof.focus_distance = dof; CAM.data.dof.aperture_fstop = fstop

PAPER = '#ebe7df'
def cyclo(m, y=26, r=14, z=-.35, wid=160):
    pr = [(-90, 0)] + [(y - r + r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi / 2, 20)] + [(y, 120)]
    v = [(s * wid, yy, zz + z) for yy, zz in pr for s in (-1, 1)]
    return mesh('cyc', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)], m, smooth=True)

# ---------------------------------------------------------------- models
M = dict(plaster=mat('#f1ede4', .85, bump=.08), stone=mat('#d9d2c4', .8), dark=mat('#23211f', .5), frame=mat('#1d1c1b', .4, .5), alu=mat('#b9bcc0', .3, .9),
         wood=mat('#a98a68', .6), rust=mat('#A8412A', .6), yellow=mat('#FCCD5A', .5), trunk=mat('#5b4a3a', .9), leaf=mat('#6f7a52', .7), leaf2=mat('#8a9168', .7),
         glass=glassmat(), inner=mat('#d8c7ab', .8), sofa=mat('#7a6a5a', .9), white=mat('#f6f5f2', .35))
def leaves(center, rad, n, size, m, parent=None, boxy=None):
    if boxy: p = (rng.random((n, 3)) - .5) * np.array(boxy); k = rng.integers(0, 3, n); s = np.sign(p[np.arange(n), k]); p[np.arange(n), k] = s * np.array(boxy)[k] / 2 * (.9 + .1 * rng.random(n))
    else: d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = d * rad * (rng.random(n)[:, None] ** .25)
    a = rng.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, rng.normal(size=(n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]
    L = size * (.7 + .6 * rng.random(n))[:, None]
    v = np.stack([p - a * L, p + b * L * .35, p + a * L, p - b * L * .35], 1).reshape(-1, 3)
    o = mesh('lv', v, np.arange(4 * n).reshape(-1, 4), m, parent); o.location = center; return o
def tree(loc, h=4., parent=None, m=None):
    e = empty(loc, parent); cyl(.09, h * .6, (0, 0, 0), M['trunk'], e, 10, .06)
    for k in range(5):
        a = k * 2.4; r = h * .13 if k else 0
        leaves((r * math.cos(a), r * math.sin(a), h * (.72 + .07 * ((k * 7) % 3))), h * .2, 520, h * .032, m or M['leaf' if k % 2 else 'leaf2'], e)
    return e

MP = None
def panel(parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """1.13 x 1.95 m module lying in XY, face +Z"""
    global MP
    if not MP: MP = mat('#ffffff', .22, 0, tex='panel.png', coat=1.) if A.shot == 'macro' else mat('#ffffff', .3, 0, tex='panel.png', spec=.25)
    e = empty(loc, parent); e.rotation_euler = rot
    f = M['frame']
    box((1.13, 1.95, .03), (0, 0, 0), f, e, .004); plane(1.09, 1.91, (0, 0, .0165), MP, e)
    for sx in (-1, 1): box((.02, 1.95, .04), (sx * .555, 0, .003), f, e, .003)
    for sy in (-1, 1): box((1.13, .02, .04), (0, sy * .965, .003), f, e, .003)
    return e

def villa(parent=None):
    """modern two-volume house, front = -Y. returns dict with light materials and panel empties"""
    g = empty(parent=parent); P, F, G = M['plaster'], M['frame'], M['glass']
    lit = mat('#fff0d8', .8, emit='#ffc27a', es=0.)
    room = M['inner']
    bx(-8.4, 8.4, -7.6, 6, -.35, 0, M['stone'], g, .05)
    # ground volume
    bx(-5.2, 3.2, -2.6, 3.6, 2.85, 3.15, P, g); bx(-5.2, -4.95, -2.6, 3.6, 0, 2.85, P, g); bx(-4.95, 2.95, 3.35, 3.6, 0, 2.85, P, g); bx(2.95, 3.2, -2.6, 3.6, 0, 2.85, P, g)
    bx(.7, .9, -2.2, 3.4, 0, 2.85, P, g); bx(-4.95, 2.95, -2.3, 3.35, 0, .04, M['wood'], g, 0)
    bx(-4.94, .7, 3.3, 3.34, .04, 2.85, room, g, 0)
    for k in range(17): bx(.92 + k * .12, .98 + k * .12, -2.62, -2.5, .02, 2.85, M['wood'], g, .008)
    bx(.9, 2.95, -2.49, -2.44, 0, 2.85, M['dark'], g, 0)
    plane(5.6, .001 + 5.4, (-2.1, .5, 2.84), lit, g, (math.pi, 0, 0))
    plane(5.6, 2.8, (-2.1, -2.35, 1.43), G, g, (math.pi / 2, 0, 0))
    for x in (-4.92, -3.5, -2.1, -.7, .68): bx(x - .03, x + .03, -2.42, -2.3, 0, 2.85, F, g, .005)
    bx(-3.9, -1.7, 1.2, 2.1, .04, .5, M['sofa'], g, .08); bx(-3.9, -1.7, 1.9, 2.2, .04, .95, M['sofa'], g, .08); bx(-3.2, -2.3, -.1, .5, .3, .36, M['wood'], g); bx(-.9, .2, 2.9, 3.3, .04, 1.9, M['wood'], g)
    bx(-3.6, -2.2, 3.24, 3.3, 1.4, 2.3, M['rust'], g)
    # upper volume, cantilevered
    x0, x1, y0, y1, z0, z1 = -2.6, 7, -3.6, 2.8, 3.15, 6.25
    bx(x0, x1, y0, y1, z0, z0 + .28, P, g); bx(x0, x1, y0, y1, z1 - .28, z1, P, g); bx(x0, x0 + .28, y0, y1, z0 + .28, z1 - .28, P, g, 0); bx(x1 - .28, x1, y0, y1, z0 + .28, z1 - .28, P, g, 0); bx(x0 + .28, x1 - .28, y1 - .25, y1, z0 + .28, z1 - .28, P, g, 0)
    bx(x0 + .28, x1 - .28, y1 - .3, y1 - .26, z0 + .1, z1 - .1, room, g, 0); bx(3.1, 3.25, y0 + 1, y1 - .2, z0 + .1, z1 - .1, P, g)
    plane(9, 5, (2.2, .1, z1 - .29), lit, g, (math.pi, 0, 0)); plane(9.04, 2.54, (2.2, y0 + .9, 4.7), G, g, (math.pi / 2, 0, 0))
    for x in (-2.29, -.5, 1.3, 3.1, 4.9, 6.69): bx(x - .03, x + .03, y0 + .82, y0 + .95, z0 + .28, z1 - .28, F, g, .005)
    bx(x0 + .28, x1 - .28, y0 + .1, y0 + .13, z0 + .28, z0 + 1.2, G, g, 0); bx(x0 + .28, x1 - .28, y0 + .09, y0 + .14, z0 + 1.2, z0 + 1.24, F, g, .004)
    cur = mat('#efe8db', .95)
    for k in range(14): cyl(.05, 2.5, (3.35 + k * .085, y0 + 1.1 + .03 * (k % 2), z0 + .28), cur, g, 10)
    bx(4.2, 5.9, .6, 2.2, z0 + .28, z0 + .8, M['white'], g, .06); bx(-1.6, -.6, 2.2, 2.5, z0 + .28, 5.3, M['wood'], g)
    for x, y in ((6.75, -3.35), (6.75, 2.5)): bx(x - .05, x + .05, y - .05, y + .05, 0, z0, F, g, .005)
    # parapet
    for a in ((x0, x1, y0, y0 + .16), (x0, x1, y1 - .16, y1), (x0, x0 + .16, y0 + .16, y1 - .16), (x1 - .16, x1, y0 + .16, y1 - .16)): bx(*a, z1, z1 + .22, P, g)
    # terrace rail, steps, pool, path, planting
    bx(-5.1, -2.7, -2.52, -2.49, 3.15, 4.05, G, g, 0); bx(-5.1, -5.07, -2.5, 3.5, 3.15, 4.05, G, g, 0)
    for k in range(3): bx(-4.6 - k * .12, -.2 + k * .12, -3.3 - k * .4, -2.62 + k * .01, -.02 * k, .12 * (3 - k) - .05, M['white'], g)
    water = mat('#2f5a60', .03, 0, spec=.8); bx(-7.2, -1.4, -6.9, -5.1, -.02, .012, water, g, 0)
    for a in ((-7.35, -1.25, -7.05, -6.9), (-7.35, -1.25, -5.1, -4.95), (-7.35, -7.2, -6.9, -5.1), (-1.4, -1.25, -6.9, -5.1)): bx(*a, -.1, .07, M['white'], g)
    for k in range(5): bx(1.2, 2.7, -3.4 - k * .85, -2.75 - k * .85, 0, .05, M['white'], g)
    leaves((-6.9, 2.2, .55), 1, 2600, .11, M['leaf'], g, boxy=(.8, 7, 1.1)); leaves((5.4, 5.2, .6), 1, 2600, .11, M['leaf'], g, boxy=(5.6, .8, 1.2))
    tree((-6.4, -2.9, 0), 4.6, g); tree((7.2, -5.6, 0), 3.7, g); tree((-3.9, 5, 0), 5.6, g)
    pn = []
    for r in range(2):
        for k in range(7):
            p = panel(g, (-1.55 + k * 1.24, -1.75 + r * 2.55, z1 + .42), (math.radians(11), 0, 0)); p['home'] = list(p.location); pn.append(p)
    return dict(g=g, lit=lit, panels=pn)

def shop(parent):
    g = empty(parent=parent); P = M['plaster']; lit = mat('#fff0d8', .8, emit='#ffc27a', es=2.)
    bx(-6.5, 6.5, -6, 5, -.35, 0, M['stone'], g, .05)
    bx(-5, 5, -2.5, 3.5, 3.9, 4.3, P, g); bx(-5, -4.7, -2.5, 3.5, 0, 3.9, P, g); bx(4.7, 5, -2.5, 3.5, 0, 3.9, P, g); bx(-4.7, 4.7, 3.2, 3.5, 0, 3.9, P, g); bx(-4.7, 4.7, -2.5, -2.25, 3, 3.9, P, g)
    plane(9.3, 5, (0, .5, 3.88), lit, g, (math.pi, 0, 0)); plane(9.4, 3, (0, -2.3, 1.5), M['glass'], g, (math.pi / 2, 0, 0)); bx(-4.7, 4.7, -2.2, 3.2, 0, .03, M['wood'], g, 0)
    for x in (-4.68, -1.6, 1.6, 4.68): bx(x - .04, x + .04, -2.4, -2.2, 0, 3, M['frame'], g, .005)
    for s in range(3):
        for x in (-3.2, 3.2): bx(x - 1.1, x + 1.1, 2.6, 3.1, .6 + s * .8, .66 + s * .8, M['wood'], g)
        for k in range(6): cyl(.1, .3 + .06 * (k % 3), (-4.05 + k * .33, 2.85, .66 + s * .8), M[('rust', 'yellow', 'white')[(k + s) % 3]], g, 16)
    for k in range(16):
        c = M['yellow'] if k % 2 else M['white']; o = box((9.6 / 16, 1.7, .05), (-4.8 + (k + .5) * .6, -3.2, 2.95), c, g, 0); o.rotation_euler = (math.radians(20), 0, 0)
    for r in range(2):
        for k in range(7): panel(g, (-3.75 + k * 1.25, -.9 + r * 2.5, 4.68), (math.radians(11), 0, 0))
    tree((-5.6, -4.6, 0), 3.4, g); tree((5.6, -4.6, 0), 3.4, g); return g
def factory(parent):
    g = empty(parent=parent); P = M['plaster']; lit = mat('#fff0d8', .8, emit='#ffc27a', es=1.4)
    bx(-9, 9, -6, 8, -.35, 0, M['stone'], g, .05); bx(-7.5, 7.5, -2.5, 7, 0, 4.2, P, g)
    for k in range(3):   # saw-tooth roof
        x = -7.5 + k * 5; v = [(x, -2.5, 4.2), (x + 5, -2.5, 4.2), (x + 5, -2.5, 7), (x, 7, 4.2), (x + 5, 7, 4.2), (x + 5, 7, 7)]
        mesh('st', v, [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], P, g)
        a = math.atan2(2.8, 5)
        for i in range(2):
            for j in range(4): panel(g, (x + 1.45 + i * 2.1, -1.4 + j * 2.05 + .1, 4.2 + (1.45 + i * 2.1) * .56 + .12), (0, -a, 0)).scale = (1.6, 1, 1)
    for k in range(3): bx(-6.6 + k * 4.7, -2.9 + k * 4.7 + .1, -2.6, -2.48, 0, 3.1, M['frame'] if k != 1 else M['rust'], g)
    for k in (0, 2): plane(3.5, 2.9, (-4.75 + k * 4.7, -2.62, 1.55), lit, g, (math.pi / 2, 0, 0)); [bx(-6.5 + k * 4.7 + j * .87, -6.45 + k * 4.7 + j * .87, -2.7, -2.6, 0, 3.05, M['frame'], g, 0) for j in range(5)]
    tree((-8, -4.6, 0), 3.8, g); tree((8, -4.6, 0), 3.8, g); return g

# ---------------------------------------------------------------- shots: build() returns update(t)
def dusk_house():                                                            # 1a: evening, the power cuts out
    f = mat('#3b4152', .9); cyclo(f); H = villa(); [setattr(c, 'hide_render', True) for p in H['panels'] for c in p.children]
    cut, end = w(0, 2) + .3, w(0, 4) + .1
    world('#33415f', .55); sun(-50, 38, .55, '#9db4ea', 6)
    def up(t):
        on = 1 if t < cut else (0 if (t > cut + .42 or int((t - cut) * 14) % 2) else .55)
        setem(H['lit'], 9 * on)
        world('#3d4c6e', 1.0 if on else .8)
        u = t / end; cam(vl((-14, -53, 9.5), (-10.5, -49, 8.4), sm(u)), (.4, 0, 2.6), 54.5, .125)
    return up

def slips():                                                                 # 1b: the bills pile up
    f = mat('#201d20', .8); plane(60, 60, (0, 0, 0), f)
    world('#5a5f70', .22); area((3.4, 1.8, 6.5), (0, 0, 0), 2.6, 330, '#ffe3bf'); area((-3, -2, 3), (0, 0, 0), 2, 25, '#93a8dc')
    sm_ = mat('#ffffff', .8, tex='slip.png'); t0 = w(0, 4) - .1; items = []
    for k in range(20):
        n = 14; c = rng.uniform(.03, .05); v = []; uv = []; q = []
        for i in range(n + 1):
            s = i / n; z = c * (2 * s - 1) ** 2 + .012 * math.sin(s * 9 + k); [v.append((sx * .4, (s - .5) * 1.6, z)) for sx in (-1, 1)]
        for i in range(n): q.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)); uv += [(0, i / n), (1, i / n), (1, (i + 1) / n), (0, (i + 1) / n)]
        o = mesh('s', v, q, sm_, uv=uv, smooth=True); items.append((o, t0 + .02 + 2.5 * (k / 20) ** .85, rng.uniform(-.24, .24), rng.uniform(-.3, .3), rng.uniform(-.7, .7), rng.uniform(-1, 1), k * .024 + .012))
    def up(t):
        for o, a, x, y, r, s, z in items:
            p = prog(t, a, a + .55); e = 1 - (1 - p) ** 2.2; o.hide_render = p <= 0
            o.location = (x + (1 - e) * s * .9, y - (1 - e) * .9, z + (1 - e) * 1.5); o.rotation_euler = ((1 - e) * s * .9, (1 - e) * .7 * s, r + (1 - e) * s * 1.6)
        u = prog(t, t0, SC[1]); cam(vl((.9, -4.4, 6.7), (.5, -3.9, 6.3), sm(u)), (0, 0, .2), 52, .19)
    return up

def sunrise():                                                               # 2: a yellow sun lifts behind the house
    f = mat(PAPER, .95); cyclo(f, 30); H = villa(); [setattr(c, 'hide_render', True) for p in H['panels'] for c in p.children]
    sm_ = mat('#000000', 1, emit='#fcc33f', es=1.0); disc = cyl(7.2, .05, (0, 0, 0), sm_, n=128); disc.rotation_euler = (math.pi / 2, 0, 0); t0 = SC[1]
    def up(t):
        u = eo(prog(t, t0, t0 + 2.6)); disc.location = (.8, 14, lerp(-9, 8.2, u))
        world('#cfd6e6', lerp(.12, .75, sm(prog(t, t0, t0 + 1.8)))); sun(lerp(75, 38, u), lerp(6, 32, u), lerp(.4, 3.6, u), '#ffecd2'); setem(H['lit'], 0)
        v = prog(t, t0, SC[2]); cam(vl((-10.5, -53, 8.6), (-7.5, -49.5, 8), sm(v)), (.6, 0, 2.6), 57, .125)
    return up

def install():                                                               # 3: panels glide in; house > shop > factory
    cyclo(mat(PAPER, .95), 60, 20); H = villa(); setem(H['lit'], 1.2)
    a = empty((24, 0, 0)); shop(a); b = empty((50, 0, 0)); factory(b)
    world('#d9e0ea', .75); sun(48, 42, 3.7, '#fff3e2'); t0 = SC[2]; g1, g2 = w(2, 6) - .55, w(2, 7) - .55
    def up(t):
        for k, p in enumerate(H['panels']):
            s = t0 + .35 + k * .15; q = eo(prog(t, s, s + 1.0)); h = Vector(p['home']); p.location = h + Vector((lerp(5, 0, q), lerp(-3.4, 0, q), lerp(6, 0, q ** 1.5)))
            p.rotation_euler = (math.radians(11) + (1 - q) * .6, (1 - q) * -.8, (1 - q) * .5)
            for c in p.children: c.hide_render = t < s
        orb = sm(prog(t, t0, g1 + .3)); x = 24 * eio(prog(t, g1, g1 + .85)) + 26 * eio(prog(t, g2, g2 + .85))
        an = lerp(-.52, -.12, orb); r = 47; far = eio(prog(t, g2, g2 + .85)) * 5
        cam((x + math.sin(an) * r, -math.cos(an) * (r + far), lerp(26, 22, orb)), (x + .5, 0, 2.6), 53, .12)
    return up

def macro():                                                                 # 4: glass and cells, raking light
    world('#0b0f18', .6); for_ = 0
    for i in range(-7, 8):
        for j in range(-2, 9): panel(None, (i * 1.17, j * 1.99, 0))
    strip = []
    for k, (y, p) in enumerate(((9, 800), (15, 420))):
        o = area((0, y, 5.5), (0, 2, 0), 3, p, '#ffdca8' if k == 0 else '#a9c2ff'); o.data.shape = 'RECTANGLE'; o.data.size = 1.1 if k == 0 else 4; o.data.size_y = 5; strip.append(o)
    t0, t1 = SC[3], SC[4]
    def up(t):
        u = prog(t, t0, t1); strip[0].location.x = lerp(-6, 6, u); strip[0].rotation_euler = (strip[0].location - Vector((0, 2.4, 0))).to_track_quat('Z', 'Y').to_euler()
        cam(vl((-1.5, -3.0, 2.3), (.9, -2.2, 2.0), u), vl((-.3, 1.4, 0), (.35, 1.9, 0), u), 34, -.04, dof=4.2, fstop=2.0)
    return up

def room():                                                                  # 5: inverter + battery at home
    wall = mat('#ebe7df', .9, bump=.12); oak = mat('#ffffff', .45, tex='oak.png', scale=(2.4, 2.4, 1))
    plane(14, 6, (0, 0, 3), wall, rot=(math.pi / 2, 0, 0)); plane(14, 14, (0, -7, 0), oak); bx(-7, 7, -.025, 0, 0, .09, M['white'], bev=.004)
    wh = mat('#f4f3f0', .32); dk = mat('#17181a', .12, coat=1.); led = mat('#ffffff', .5, emit='#FCCD5A', es=0.); scr = mat('#000000', .1, emit='#ffffff', es=0., tex='screen.png')
    bat = box((.78, .24, 1.28), (-.52, -.14, .82), wh, bev=.05, seg=5); box((.7, .02, .012), (-.52, -.262, 1.18), led, bev=.004)
    inv = box((.62, .22, .74), (.5, -.13, 1.5), wh, bev=.05, seg=5); box((.44, .012, .21), (.5, -.243, 1.64), dk, bev=.004); plane(.4, .186, (.5, -.2502, 1.64), scr, rot=(math.pi / 2, 0, 0)); box((.62 - .1, .02, .01), (.5, -.242, 1.3), led, bev=.003)
    bx(-.1, .82, -.05, 0, .62, .66, M['alu'], bev=.01); bx(.48, .52, -.05, -.01, .64, 1.14, M['alu'], bev=.01)
    cyl(.17, .36, (1.32, -.4, 0), M['rust'], r2=.21, bev=.01)
    for k in range(26):   # plant: long blades
        a = k * 2.4; L = rng.uniform(.6, 1.15); q = []; sp = rng.uniform(.15, .42)
        for i in range(9):
            s = i / 8; r = sp * s ** 1.7; z = .33 + L * s - .25 * s ** 3; wd = .035 * math.sin(math.pi * min(1, s * .9 + .1)) + .002
            for sg in (-1, 1): q.append((1.32 + r * math.cos(a) - sg * wd * math.sin(a), -.4 + r * math.sin(a) + sg * wd * math.cos(a), z))
        mesh('bl', q, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], M['leaf' if k % 3 else 'leaf2'], smooth=True)
    # window gobo so the sun draws a frame on the wall
    gb = mat('#111111', 1); e = empty((0, 0, 0))
    X, Z = 2.3, 3.4
    for a in ((-20, -X / 2, -20, 20), (X / 2, 20, -20, 20), (-X / 2, X / 2, Z / 2, 20), (-X / 2, X / 2, -20, -Z / 2), (-.04, .04, -Z / 2, Z / 2), (-X / 2, X / 2, .3, .37)):
        o = bx(a[0], a[1], -.02, .02, a[2], a[3], gb, e, 0); o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False
    world('#e9edf3', 1.0); t0, t1 = SC[4], SC[5]
    def up(t):
        u = prog(t, t0, t1); az, el = lerp(52, 46, u), lerp(24, 27, u); sun(az, el, 5.0, '#ffe9c8', .8)
        d = SUN.matrix_basis.to_quaternion() @ Vector((0, 0, 1)) if False else Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el))))
        e.location = Vector((.1, 0, 1.35)) + d * 7; e.rotation_euler = (0, 0, math.radians(az) * .55)
        k = sm(prog(t, t0 + .5, t0 + 1.2)); setem(led, 5 * k); setem(scr, 1.6 * k)
        cam(vl((-1.5, -5.2, 1.5), (-.7, -4.7, 1.45), sm(u)), (.22, 0, 1.12), 37, .1)
    return up

def coins():                                                                 # 6: 24 coins in one stack = 6 stacks of 4
    cyclo(mat('#f3e6cb', .9), 9, 5, 0); gold = mat('#f3c969', .27, 1.); R, Hh = .5, .105; one, six = [], []
    def coin():
        n = 72; o = cyl(R, Hh, (0, 0, 0), gold, n=n, bev=.018); d = cyl(R * .74, .012, (0, 0, Hh - .004), gold, o, 48, bev=.004); return o
    for k in range(24): one.append((coin(), rng.uniform(-.018, .018), rng.uniform(-.018, .018), k))
    for s in range(6):
        for k in range(4): six.append((coin(), s, k, rng.uniform(-.018, .018)))
    world('#fff1d8', .55); sun(-42, 38, 3.2, '#fff0da', 4); area((2, 3, 4), (0, 0, 1), 3, 120, '#ffffff')
    a, b, t1 = w(5, 3) - .55, w(5, 5) - .55, SC[6]; t0 = SC[5]
    def up(t):
        for o, x, y, k in one:
            s = a + k * .028; p = eo(prog(t, s, s + .45)); o.hide_render = p <= 0; o.location = (1.0 + x, 1.1 + y, k * Hh + (1 - p) * 3)
        for o, s, k, x in six:
            q = b + s * .13 + k * .045; p = eo(prog(t, q, q + .45)); o.hide_render = p <= 0
            for c in o.children: c.hide_render = p <= 0
            o.location = (-1.35 + (s % 3) * 1.2 + x, -.5 - (s // 3) * 1.25, k * Hh + (1 - p) * 2.4)
        for o, *_ in one:
            for c in o.children: c.hide_render = o.hide_render
        u = prog(t, t0, t1); cam(vl((-3.2, -12.2, 6.3), (-2.0, -11.6, 5.9), sm(u)), (0, 0, .75), 52, .12)
    return up

def branches():                                                              # 7: four homes light up, one per branch
    cyclo(mat(PAPER, .95), 60, 20, 0); hs = []; world('#d3dbea', .72); sun(50, 36, 3.5, '#fff0dc')
    for i, (x, y) in enumerate(((3.7, 9.6), (-3.7, 4.2), (3.7, -2.4), (-3.7, -7.8))):
        g = empty((x, y, 0)); base = mat('#ded6c8', .7); cyl(3.05, .22, (0, 0, 0), base, g, 96, bev=.03); lit = mat('#fff0d8', .8, emit='#ffc27a', es=0.); z = .22
        h1 = (1.5, 2.3, 1.5, 2.3)[i]; P = M['plaster']; mir = 1 if i % 2 else -1
        box((3.4, 2.6, h1), (0, .2, z + h1 / 2), P, g, .03); box((2.0, 2.2, 1.35), (mir * .5, 0, z + h1 + .67), P, g, .03)
        for q in range(3): plane(.72, .85, (-1.05 + q * 1.05, -1.112, z + .75), lit, g, (math.pi / 2, 0, 0)); bx(-1.05 + q * 1.05 - .02, -1.05 + q * 1.05 + .02, -1.13, -1.11, z + .32, z + 1.18, M['frame'], g, 0)
        plane(1.5, .7, (mir * .5, -1.112, z + h1 + .68), lit, g, (math.pi / 2, 0, 0))
        ps = [panel(g, (mir * .5 - .62 + q * .62, 0, z + h1 + 1.52), (math.radians(14), 0, 0)) for q in range(3)]
        for p in ps: p.scale = (.52, .8, .8)
        tree((mir * -2.1, -1.2, z), 1.7, g); leaves((mir * 1.9, -1.7, z + .16), 1, 500, .05, M['leaf'], g, boxy=(.9, .4, .32))
        hs.append((g, base, lit, w(6, 6 + i) - .1))
    t0, t1 = SC[6], SC[7]
    def up(t):
        for g, base, lit, s in hs:
            k = eo(prog(t, s, s + .6)); setcol(base, '#ded6c8', '#f7c24a', k); setem(lit, 7 * k); g.location.z = .35 * math.sin(math.pi * prog(t, s, s + .6)) * (1 - prog(t, s, s + .6))
        u = prog(t, t0, t1); cam(vl((-15, -35, 31), (-11.5, -35, 29.5), sm(u)), (0, .3, .6), 50, .125)
    return up

from shapely.geometry import Polygon
def iraq():                                                                  # 8: every governorate rises, from Salah al-Din outward
    cyclo(mat(PAPER, .95), 60, 20, 0); D = json.load(open(f'{HERE}/iraq.json')); K = 1.72; pv = []
    pj = lambda p: ((p[0] - 43.75) * math.cos(math.radians(33.2)) * K, (p[1] - 33.25) * K)
    for d in D:
        G = Polygon([pj(p) for p in d['g']['coordinates'][0]]).buffer(0).buffer(-.05, join_style=1).buffer(.022, join_style=1).simplify(.012)
        G = max(G.geoms, key=lambda g: g.area) if G.geom_type == 'MultiPolygon' else G; keep = list(G.exterior.coords)[:-1]
        cu = bpy.data.curves.new('pr', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = .3; cu.bevel_depth = .016; cu.bevel_resolution = 1
        sp = cu.splines.new('POLY'); sp.points.add(len(keep) - 1); sp.use_cyclic_u = True
        for q, p in zip(sp.points, keep): q.co = (*p, 0, 1)
        m = mat('#f4efe6', .55); cu.materials.append(m); o = link(bpy.data.objects.new('pr', cu)); pv.append([o, m, np.mean(keep, 0), d['name']])
    c0 = next(p[2] for p in pv if p[3].startswith('Sala')); pv.sort(key=lambda p: np.linalg.norm(p[2] - c0)); far = np.linalg.norm(pv[-1][2] - c0)
    world('#d5deec', .6); sun(-50, 30, 3.6, '#fff1de', 2); t0, t1 = SC[7], SC[8]
    def up(t):
        for k, (o, m, c, nm) in enumerate(pv):
            s = t0 + .55 + 1.75 * np.linalg.norm(c - c0) / far; p = eo(prog(t, s, s + .7)); o.location.z = lerp(-.12, .42 + (.22 if k == 0 else 0), p); setcol(m, '#f4efe6', '#b04a30' if k == 0 else '#f7c552', sm(prog(t, s, s + .4)))
        u = prog(t, t0, t1); cam(vl((-2, -22.5, 34), (1, -22.5, 32.4), sm(u)), (.35, 0, 0), 48.5, .115)
    return up

def finale():                                                                # 10: the logo's idea, built: house + sun + panels
    f = mat(PAPER, .95); cyclo(f, 30); H = villa(); setem(H['lit'], 3.2)
    sm_ = mat('#000000', 1, emit='#fcc33f', es=1.0); disc = cyl(6.4, .05, (.8, 14, 4.8), sm_, n=128); disc.rotation_euler = (math.pi / 2, 0, 0)
    world('#d9e0ea', .72); sun(44, 34, 3.7, '#ffeed8'); t0, t1 = SC[9], SC[10]
    def up(t):
        u = prog(t, t0, t1); cam(vl((-10, -46, 14), (-7, -51, 12.5), sm(u)), (.4, 0, 3.6), 53, .035)
    return up

SHOTS = dict(dusk=dusk_house, slips=slips, sunrise=sunrise, install=install, macro=macro, room=room, coins=coins, branches=branches, iraq=iraq, finale=finale)
if A.shot == 'track':
    from bpy_extras.object_utils import world_to_camera_view as wc
    out = {}
    for nm, i in (('sunrise', 1), ('branches', 6), ('finale', 9)):
        up = SHOTS[nm](); f0, f1 = round(SC[i] * FPS), round(SC[i + 1] * FPS); L = []
        for n in range(f0, f1 + 1):
            up(n / FPS); bpy.context.view_layer.update()
            pt = [(.8, 14, lerp(-9, 8.2, eo(prog(n / FPS, SC[1], SC[1] + 2.6))))] if nm == 'sunrise' else [(.8, 14, 4.8)] if nm == 'finale' else [(x + .1, y - 3.05, 0) for x, y in ((3.7, 9.6), (-3.7, 4.2), (3.7, -2.4), (-3.7, -7.8))]
            L.append([[round(q.x, 5), round(1 - q.y, 5)] for q in (wc(S, CAM, Vector(p)) for p in pt)])
        out[nm] = dict(f0=f0, p=L)
    json.dump(out, open(f'{HERE}/track.json', 'w')); sys.exit()
t = time.time(); up = SHOTS[A.shot](); print('build %.1fs' % (time.time() - t), flush=True)
fr = [int(x) for x in A.frames.split(',')] if A.frames else list(range(A.range[0], A.range[1]))[A.offset::A.step]
os.makedirs(A.out, exist_ok=True)
for n in fr:
    fp = f'{os.path.abspath(A.out)}/{n:05d}.jpg'
    if not A.frames and os.path.exists(fp) and os.path.getsize(fp) > 5000: continue
    t = time.time(); up(n / FPS); S.render.filepath = fp + '.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(fp + '.part.jpg', fp)
    print(f'{A.shot} {n} {time.time() - t:.1f}s', flush=True)
