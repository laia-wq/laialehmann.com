"""Real materials and scanned models for the houseboat.

PH_ASSETS points at a folder with Poly Haven downloads (all CC0):
  <PH_ASSETS>/models/<asset>/<asset>_2k.blend   lifebuoy, old_tyre, planter_box_01,
                                                periwinkle_plant, shrub_sorrel_01
  <PH_ASSETS>/tex/<asset>/{diff,nor,rough}.jpg  green_metal_rust, green_rough_planks,
                                                rusty_corrugated_iron
Without it, houseboat() keeps its older, simpler parts.
"""
import os, glob, math, random
import bpy
from mathutils import Vector, Matrix

PH = os.environ.get('PH_ASSETS', '')
_MODELS = {}
_MATS = {}


def available():
    return bool(PH) and os.path.isdir(os.path.join(PH, 'models'))


def pbr(name, asset, tile, tint=None, rot90=False, rough_mul=1.0, normal=1.0, bump_disp=0.0, world=False):
    """An image-textured material from a Poly Haven texture set, box-projected
    on object coordinates (our meshes are built in real units), so it needs no
    UVs. `tile` is how many scene units one repeat of the texture covers.
    world=True projects in world space instead, for walls built from scaled
    or rotated pieces, whose object space would stretch the texture."""
    key = (name, asset, tile, tint, rot90, world)
    if key in _MATS: return _MATS[key]
    d = os.path.join(PH, 'tex', asset)
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    s = 1.0 / tile
    mp.inputs['Scale'].default_value = (s, s, s)
    if rot90: mp.inputs['Rotation'].default_value = (0, 0, 0)
    if world:
        geo = n.new('ShaderNodeNewGeometry'); l.new(geo.outputs['Position'], mp.inputs['Vector'])
    else:
        l.new(tc.outputs['Object'], mp.inputs['Vector'])
    def img(file, srgb):
        t = n.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(os.path.join(d, file), check_existing=True)
        t.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        t.projection = 'BOX'; t.projection_blend = 0.25
        vec = mp.outputs['Vector']
        if rot90:   # run the texture's rows up the wall (vertical boards)
            sw = n.new('ShaderNodeSeparateXYZ'); cb = n.new('ShaderNodeCombineXYZ')
            l.new(mp.outputs['Vector'], sw.inputs['Vector'])
            l.new(sw.outputs['Z'], cb.inputs['X']); l.new(sw.outputs['Y'], cb.inputs['Y']); l.new(sw.outputs['X'], cb.inputs['Z'])
            vec = cb.outputs['Vector']
        l.new(vec, t.inputs['Vector'])
        return t
    col = img('diff.jpg', True)
    c_out = col.outputs['Color']
    if tint:
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        l.new(c_out, mx.inputs['A']); mx.inputs['B'].default_value = (*tint, 1)
        c_out = mx.outputs['Result']
    l.new(c_out, b.inputs['Base Color'])
    rg = img('rough.jpg', False)
    if rough_mul != 1.0:
        mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul; mm.use_clamp = True
        l.new(rg.outputs['Color'], mm.inputs[0]); l.new(mm.outputs['Value'], b.inputs['Roughness'])
    else:
        l.new(rg.outputs['Color'], b.inputs['Roughness'])
    nm = img('nor.jpg', False)
    nmap = n.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = normal
    l.new(nm.outputs['Color'], nmap.inputs['Color']); l.new(nmap.outputs['Normal'], b.inputs['Normal'])
    _MATS[key] = m
    return m


def _load(asset):
    if asset in _MODELS: return _MODELS[asset]
    f = glob.glob(os.path.join(PH, 'models', asset, '*.blend'))[0]
    with bpy.data.libraries.load(f, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o and o.type == 'MESH']
    for o in objs:
        o.parent = None; o.matrix_world = Matrix.Identity(4)
    _MODELS[asset] = objs
    return objs


def _bounds(meshes):
    cs = []
    for me in meshes:
        cs += [v.co.copy() for v in me.vertices]
    lo = Vector([min(c[i] for c in cs) for i in range(3)]); hi = Vector([max(c[i] for c in cs) for i in range(3)])
    return lo, hi


def place(asset, name, M, size=None, scale=None, pick=None, anchor='bottom'):
    """Put a copy of a scanned model into the scene. Its mesh is centred
    (x, y) and sat on z=0 (or centred, anchor='centre'), then scaled to `size`
    (x, y, z in scene units; None keeps the axis in proportion) or by `scale`,
    then moved by the 4x4 matrix M. Returns the new objects."""
    src = _load(asset)
    if pick: src = [o for o in src if pick(o.name)]
    lo, hi = _bounds([o.data for o in src])
    c = (lo + hi) / 2
    off = Vector((c.x, c.y, lo.z if anchor == 'bottom' else c.z))
    ext = hi - lo
    if size:
        ks = [size[i] / ext[i] if size[i] else None for i in range(3)]
        known = [k for k in ks if k]
        ks = [k if k else sum(known) / len(known) for k in ks]
    else:
        ks = [scale] * 3
    S = Matrix.Diagonal((*ks, 1.0)) @ Matrix.Translation(-off)
    out = []
    for o in src:
        o2 = o.copy()   # shares the mesh and its materials
        o2.name = name
        bpy.context.scene.collection.objects.link(o2)
        o2.matrix_world = M @ S
        out.append(o2)
    return out


def frame(o, d, s_, up=Vector((0, 0, 1))):
    """A 4x4 matrix at point o with local x along d, y along s_, z up."""
    R = Matrix((d, s_, up)).transposed()
    return Matrix.Translation(o) @ R.to_4x4()


def rope_curve(name, pts, r, mat):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts): q.co = (*p, 1)
    sp.use_endpoint_u = True; sp.order_u = 3
    cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat)
    return o


def rope_mat():
    """Old hemp rope: brown, fibrous, a little uneven."""
    if 'bk_rope' in _MATS: return _MATS['bk_rope']
    from kit import varied
    m = varied('bk_rope', (0.2, 0.14, 0.08), 0.08, 0.92, bump=0.8, bump_scale=900)
    _MATS['bk_rope'] = m
    return m


def soil_mat():
    if 'bk_soil' in _MATS: return _MATS['bk_soil']
    m = bpy.data.materials.new('bk_soil'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300; nz.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.05, 0.035, 0.025, 1); cr.color_ramp.elements[1].color = (0.16, 0.11, 0.07, 1)
    l.new(nz.outputs['Fac'], cr.inputs['Fac']); l.new(cr.outputs['Color'], b.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9
    l.new(nz.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.95
    _MATS['bk_soil'] = m
    return m


def brass_mat():
    if 'bk_brass' in _MATS: return _MATS['bk_brass']
    m = bpy.data.materials.new('bk_brass'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.72, 0.5, 0.22, 1); b.inputs['Metallic'].default_value = 1.0
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 400
    l.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.22; mr.inputs['To Max'].default_value = 0.45
    l.new(nz.outputs['Fac'], mr.inputs['Value']); l.new(mr.outputs['Result'], b.inputs['Roughness'])
    _MATS['bk_brass'] = m
    return m


def planted_box(M, w, dep, h, seed):
    """A weathered wooden planter (scanned) under a window, filled with soil and
    planted with periwinkle trailing over its front and a little sorrel, all
    scanned plants. M is the box's frame (x along it, y outward, z up) at the
    middle of its bottom."""
    from kit import box
    rr = random.Random(seed)
    objs = place('planter_box_01', 'win_box', M, size=(w, dep, h))
    # soil just under the rim
    sb = box('win_box', M @ Vector((0, 0, h * 0.86)), (w * 0.9, dep * 0.8, 0.006), soil_mat(), bevel=0)
    sb.matrix_world = M @ Matrix.Translation((0, 0, h * 0.86))
    # periwinkle: six variants, each a whole little plant
    names = sorted({o.name.rsplit('_LOD', 1)[0] for o in _load('periwinkle_plant') if o.name.endswith('LOD0')})
    k = 0
    n_ = max(6, int(w / 0.019))
    for j in range(n_):
        x = -w / 2 + w * (j + 0.5) / n_ + rr.uniform(-0.01, 0.01)
        nm = names[(j * 5 + seed) % len(names)]
        yaw = rr.uniform(0, 2 * math.pi)
        sc_ = rr.uniform(0.26, 0.34)
        T = M @ Matrix.Translation((x, (-dep * 0.2 if j % 2 else dep * 0.15) + rr.uniform(-0.008, 0.008), h * 0.86)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(rr.uniform(-0.25, 0.25), 4, 'X')
        objs += place('periwinkle_plant', 'wb_flower', T, scale=sc_, pick=lambda s, nm=nm: s == nm + '_LOD0')
    # trailing runners over the front edge: plants tipped forward and down
    for j in range(5):
        x = -w / 2 + w * (j + 0.5) / 5 + rr.uniform(-0.01, 0.01)
        nm = names[(j * 2 + seed + 1) % len(names)]
        T = M @ Matrix.Translation((x, dep * 0.47, h * 0.92)) @ Matrix.Rotation(rr.uniform(1.8, 2.3), 4, 'X') @ Matrix.Rotation(rr.uniform(0, 6.3), 4, 'Z')
        objs += place('periwinkle_plant', 'wb_flower', T, scale=rr.uniform(0.3, 0.38), pick=lambda s, nm=nm: s == nm + '_LOD0')
    return objs
