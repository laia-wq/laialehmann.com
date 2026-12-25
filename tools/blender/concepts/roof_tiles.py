"""Real roof coverings for the three gabled roofs: each tile is geometry,
laid course by course from the eave up, overlapping the course below and
offset by half a tile, with small random slips so no row is ruler-straight.

  slate   : thin rectangular slates, blue-grey, the tall house
  barrel  : half-round clay tiles, pans and covers, the bakery
  beaver  : plain tiles with rounded tails, dark brown, the half-timbered house

All tiles share a few meshes (linked duplicates) so the count stays cheap;
colour varies per tile through Object Info > Random in the material.
"""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix
from kit import node_mat, link, gable_roof, solid


def _tile_mat(name, cols, rough=0.75, moss=0.0, sheen=0.0):
    """Per-tile colour from a small palette, fine grain, worn edges, and
    optional moss in the hollows (clay) or a faint sheen (slate)."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, n, l, b = node_mat(name)
    oi = n.new('ShaderNodeObjectInfo'); tc = n.new('ShaderNodeTexCoord')
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    els = ramp.color_ramp.elements
    while len(els) < len(cols): els.new(0.5)
    for i, c in enumerate(cols):
        els[i].position = i / len(cols); els[i].color = (*c, 1)
    l.new(oi.outputs['Random'], ramp.inputs['Fac'])
    # grain and blotches across each tile
    gr = n.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 90; gr.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], gr.inputs['Vector'])
    bl = n.new('ShaderNodeTexNoise'); bl.inputs['Scale'].default_value = 14; bl.inputs['Detail'].default_value = 4
    l.new(tc.outputs['Object'], bl.inputs['Vector'])
    gm = n.new('ShaderNodeMapRange'); gm.inputs['To Min'].default_value = 0.72; gm.inputs['To Max'].default_value = 1.2
    l.new(bl.outputs['Fac'], gm.inputs['Value'])
    mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    l.new(ramp.outputs['Color'], mul.inputs['A'])
    cm = n.new('ShaderNodeCombineColor'); l.new(gm.outputs['Result'], cm.inputs[0]); l.new(gm.outputs['Result'], cm.inputs[1]); l.new(gm.outputs['Result'], cm.inputs[2])
    l.new(cm.outputs['Color'], mul.inputs['B'])
    out = mul.outputs['Result']
    if moss:
        mz = n.new('ShaderNodeTexNoise'); mz.inputs['Scale'].default_value = 6; mz.inputs['Detail'].default_value = 6
        l.new(tc.outputs['Generated'], mz.inputs['Vector'])
        mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.58; mr.inputs['From Max'].default_value = 0.7
        mr.inputs['To Max'].default_value = moss
        l.new(mz.outputs['Fac'], mr.inputs['Value'])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        l.new(mr.outputs['Result'], mx.inputs['Factor']); l.new(out, mx.inputs['A'])
        mx.inputs['B'].default_value = (0.09, 0.11, 0.04, 1)
        out = mx.outputs['Result']
    l.new(out, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if sheen:
        b.inputs['Coat Weight'].default_value = sheen; b.inputs['Coat Roughness'].default_value = 0.35
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.002
    l.new(gr.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def _slab(w, L, th, tail=0.0, chip=0.0, seed=0):
    """A flat tile w wide (x), L long (y, down-slope = -y), th thick, origin at
    the top edge centre. tail > 0 rounds the lower end (beaver tail)."""
    R_ = random.Random(seed)
    me = bpy.data.meshes.new('slab'); bm = bmesh.new()
    pts = [(-w / 2, 0), (w / 2, 0)]
    if tail:
        k = 10
        pts.append((w / 2, -(L - tail)))
        for i in range(1, k):
            a = math.pi * i / k
            pts.append((w / 2 * math.cos(a), -(L - tail) - tail * math.sin(a)))
        pts.append((-w / 2, -(L - tail)))
    else:
        c1 = chip * R_.random(); c2 = chip * R_.random()
        pts += [(w / 2, -L + c1), (w / 2 - c1, -L), (-w / 2 + c2, -L), (-w / 2, -L + c2)]
    top = [bm.verts.new((x, y, th)) for x, y in pts]
    bot = [bm.verts.new((x, y, 0)) for x, y in pts]
    bm.faces.new(top); bm.faces.new(bot[::-1])
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    return me


def _barrel(r, L, th, taper=0.85, up=True):
    """Half-round clay tile, L long (origin at the top end, running to -y),
    r radius at the tail tapering to r*taper at the head. up=True is a pan
    (a trough opening upward), False a cover (an arch laid over the joint)."""
    me = bpy.data.meshes.new('barrel'); bm = bmesh.new()
    k = 10
    def arc(rr, y, inset):
        pts = []
        for i in range(k + 1):
            a = math.pi * i / k
            q = rr - inset
            x = q * math.cos(a)
            z = (rr - q * math.sin(a)) if up else q * math.sin(a)
            pts.append(bm.verts.new((x, y, z)))
        return pts
    o0, i0 = arc(r * taper, 0.0, 0.0), arc(r * taper, 0.0, th)
    o1, i1 = arc(r, -L, 0.0), arc(r, -L, th)
    for i in range(k):
        bm.faces.new((o0[i], o0[i + 1], o1[i + 1], o1[i]))
        bm.faces.new((i0[i + 1], i0[i], i1[i], i1[i + 1]))
        bm.faces.new((o0[i + 1], o0[i], i0[i], i0[i + 1]))
        bm.faces.new((o1[i], o1[i + 1], i1[i + 1], i1[i]))
    for e in (0, k):
        bm.faces.new((o0[e], o1[e], i1[e], i0[e]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _frame(cx, cy, hx, hy, z0, rise, sgn):
    """Slope frame for one side: origin at the eave's left end, ex along the
    ridge, ed down the slope, en out of the roof."""
    sl = math.hypot(hy, rise)
    ex = Vector((1, 0, 0))
    ed = Vector((0, sgn * hy, -rise)) / sl
    en = Vector((0, sgn * rise, hy)) / sl
    eave = Vector((cx - hx, cy + sgn * hy, z0))
    return ex, ed, en, eave, sl


def _place(me, mat, M, loc, scale=(1, 1, 1)):
    o = link(bpy.data.objects.new('rooftile', me))
    if not me.materials: me.materials.append(mat)
    o.matrix_world = Matrix.Translation(loc) @ M.to_4x4() @ Matrix.Diagonal((*scale, 1))
    return o


def tiled_gable(name, cx, cy, lx, ly, z0, rise, style, over=0.15, seed=0):
    """Replaces gable_roof's flat striped deck with real tiles on a dark deck."""
    R_ = random.Random(seed)
    deck = solid(name + '_deck', (0.06, 0.05, 0.045), 0.9)
    o = gable_roof(name, cx, cy, lx, ly, z0, rise, deck, over=over)
    rid = bpy.data.objects.get(name + '_ridge')
    if rid: bpy.data.objects.remove(rid, do_unlink=True)
    hx, hy = lx / 2 + over, ly / 2 + over
    if style == 'slate':
        mat = _tile_mat(name + '_slate', [(0.05, 0.055, 0.07), (0.065, 0.07, 0.085), (0.045, 0.05, 0.058),
                                          (0.075, 0.075, 0.08), (0.055, 0.065, 0.075), (0.04, 0.042, 0.05)], 0.55, sheen=0.25)
        w, L, th, expo = 0.105, 0.17, 0.007, 0.07
        meshes = [_slab(w - 0.004, L, th, chip=0.012, seed=s) for s in range(5)]
        ridge_mat = solid(name + '_lead', (0.09, 0.095, 0.1), 0.5, metal=0.6)
    elif style == 'beaver':
        mat = _tile_mat(name + '_beaver', [(0.075, 0.045, 0.032), (0.09, 0.055, 0.038), (0.06, 0.04, 0.03),
                                           (0.1, 0.062, 0.042), (0.07, 0.05, 0.04)], 0.7, moss=0.35)
        w, L, th, expo = 0.085, 0.16, 0.011, 0.06
        meshes = [_slab(w - 0.005, L, th, tail=w * 0.42, seed=s) for s in range(2)]
        ridge_mat = mat
    else:  # barrel
        mat = _tile_mat(name + '_clay', [(0.3, 0.12, 0.06), (0.36, 0.15, 0.075), (0.26, 0.1, 0.055),
                                         (0.4, 0.19, 0.1), (0.32, 0.14, 0.08), (0.22, 0.09, 0.05)], 0.7, moss=0.45)
        w, L, th, expo = 0.11, 0.22, 0.012, 0.16
        pan = _barrel(0.05, L, th, up=True); cover = _barrel(0.036, L, th, up=False)
        ridge_mat = mat
    for sgn in (-1, 1):
        ex, ed, en, eave, sl = _frame(cx, cy, hx, hy, z0, rise, sgn)
        eu = -ed                                   # up-slope
        lift = -math.atan2(th * 1.4, L)            # tail raised: each tile rests on the one below
        svals = []
        while len(svals) * expo < sl - L: svals.append(len(svals) * expo)
        svals.append(sl - L)
        for j, s in enumerate(svals):              # s: the tile's tail, measured up from the eave
            if style == 'barrel':
                ncol = int(2 * hx / w) + 1
                for i in range(ncol):
                    for k, me in ((0, pan), (1, cover)):
                        if k and i == ncol - 1: continue
                        u = (i + 0.5 * k) * w + w * 0.5 + R_.uniform(-0.003, 0.003)
                        tail = eave + ex * u + eu * (s + R_.uniform(-0.004, 0.004))
                        # local: x along ridge, -y down slope, z out of roof
                        M = Matrix((eu.cross(en), eu, en)).transposed() @ Matrix.Rotation(lift * 0.5 + R_.uniform(-0.01, 0.01), 3, 'X')
                        M = M @ Matrix.Rotation(R_.uniform(-0.02, 0.02), 3, 'Z')
                        _place(me, mat, M, tail + eu * L + en * (0.003 + (0.036 if k else 0.0)))
                continue
            off = 0.5 * w if j % 2 else 0.0
            u = -off
            while u < 2 * hx - 0.005:
                a_, b_ = max(u, 0.0), min(u + w, 2 * hx)
                frac = (b_ - a_) / w
                if frac > 0.2:
                    mid = (a_ + b_) / 2 + R_.uniform(-0.002, 0.002)
                    top = eave + ex * mid + eu * (s + L + R_.uniform(-0.003, 0.003))
                    M = Matrix((eu.cross(en), eu, en)).transposed()
                    M = M @ Matrix.Rotation(lift + R_.uniform(-0.01, 0.004), 3, 'X') @ Matrix.Rotation(R_.uniform(-0.025, 0.025), 3, 'Z')
                    me = R_.choice(meshes)
                    _place(me, mat, M, top + en * 0.003, (frac, 1, 1))
                u += w
    # ridge: overlapping half-round cappings along the top
    rz = z0 + rise
    seg = 0.24 if style != 'slate' else 0.5
    nseg = int(2 * hx / seg) + 1
    cap = _barrel(0.055 if style != 'slate' else 0.04, seg + 0.03, 0.01, taper=0.92, up=False)
    for i in range(nseg):
        x = cx - hx + i * (2 * hx / nseg)
        M = Matrix.Rotation(math.pi / 2, 3, 'Z')   # the cap's length (-y) along the ridge (+x)
        _place(cap, ridge_mat, M, Vector((x, cy, rz + 0.012)))
    return o
