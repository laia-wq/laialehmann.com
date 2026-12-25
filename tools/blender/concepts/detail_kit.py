"""Close-up detail shared by the window zooms: old paper posters with printed
art (concepts/poster_art), real textures on walls, sills and arches, and
louvred shutters rebuilt as joinery. The street render only needs the
posters; the rest is swapped in for the close-ups, where it is seen up close.
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix
from kit import node_mat, link

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poster_art')


def _img(path):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = 'sRGB'
    return im


def paper_mat(name, art, tear=0.0, side='bottom', age=0.3, seed=0):
    """Printed paper that has been out in the weather: the art faded and
    yellowed, dirt and rain streaks, ragged edges, and optionally a big piece
    torn away (`tear` 0..1 of the sheet, from `side`)."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, n, l, b = node_mat(name)
    uv = n.new('ShaderNodeTexCoord')
    tex = n.new('ShaderNodeTexImage'); tex.image = _img(os.path.join(ART, art)); tex.extension = 'CLIP'
    l.new(uv.outputs['UV'], tex.inputs['Vector'])
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs['UV'], sep.inputs[0])
    def op(kind, a, bb=None):
        q = n.new('ShaderNodeMath'); q.operation = kind
        for i, v in enumerate((a, bb)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: l.new(v, q.inputs[i])
        return q.outputs[0]
    u, v = sep.outputs['X'], sep.outputs['Y']
    # ragged edge: distance to the nearest edge, roughened with noise
    edge = op('MINIMUM', op('MINIMUM', u, op('SUBTRACT', 1.0, u)), op('MINIMUM', v, op('SUBTRACT', 1.0, v)))
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 6
    nz.noise_dimensions = '4D'; nz.inputs['W'].default_value = seed * 1.7
    l.new(uv.outputs['UV'], nz.inputs['Vector'])
    rough_edge = op('ADD', edge, op('MULTIPLY', op('SUBTRACT', nz.outputs['Fac'], 0.5), 0.05))
    alpha = op('GREATER_THAN', rough_edge, 0.012)
    if tear > 0:   # a piece ripped away: a ragged line across the sheet
        coord = {'bottom': v, 'top': op('SUBTRACT', 1.0, v), 'left': u, 'right': op('SUBTRACT', 1.0, u)}[side]
        other = u if side in ('bottom', 'top') else v
        line = op('ADD', tear, op('ADD', op('MULTIPLY', op('SUBTRACT', nz.outputs['Fac'], 0.5), 0.22), op('MULTIPLY', op('SUBTRACT', other, 0.5), 0.25)))
        alpha = op('MULTIPLY', alpha, op('GREATER_THAN', coord, line))
    l.new(alpha, b.inputs['Alpha'])
    # age: yellow the paper, fade the ink, dirt patches and rain streaks
    yel = n.new('ShaderNodeMix'); yel.data_type = 'RGBA'; yel.inputs['Factor'].default_value = age
    l.new(tex.outputs['Color'], yel.inputs['A']); yel.inputs['B'].default_value = (0.78, 0.7, 0.52, 1)
    dirt = n.new('ShaderNodeTexNoise'); dirt.inputs['Scale'].default_value = 3.5; dirt.inputs['Detail'].default_value = 5
    dirt.noise_dimensions = '4D'; dirt.inputs['W'].default_value = seed * 3.1
    l.new(uv.outputs['UV'], dirt.inputs['Vector'])
    streak_map = n.new('ShaderNodeMapping'); streak_map.inputs['Scale'].default_value = (22, 1.2, 1)
    l.new(uv.outputs['UV'], streak_map.inputs['Vector'])
    streak = n.new('ShaderNodeTexNoise'); streak.inputs['Scale'].default_value = 2.5; streak.inputs['Detail'].default_value = 3
    l.new(streak_map.outputs['Vector'], streak.inputs['Vector'])
    grime = op('ADD', op('MULTIPLY', op('MAXIMUM', op('SUBTRACT', dirt.outputs['Fac'], 0.45), 0.0), 1.1),
               op('MULTIPLY', op('MAXIMUM', op('SUBTRACT', streak.outputs['Fac'], 0.52), 0.0), 1.4))
    dk = n.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'
    l.new(op('MINIMUM', grime, 0.6), dk.inputs['Factor'])
    l.new(yel.outputs['Result'], dk.inputs['A']); dk.inputs['B'].default_value = (0.42, 0.36, 0.28, 1)
    l.new(dk.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.88
    # paper fibre and small creases
    fib = n.new('ShaderNodeTexNoise'); fib.inputs['Scale'].default_value = 180; fib.inputs['Detail'].default_value = 4
    l.new(uv.outputs['UV'], fib.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; bp.inputs['Distance'].default_value = 0.0005
    l.new(fib.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def poster(name, centre, normal, w, h, mat, seed=0, lift=0.0, curl=0.0, angle=0.0):
    """A sheet of paper pasted flat on a wall, a little wrinkled; `lift`
    peels one top corner away from the wall, `curl` bows the bottom out."""
    R_ = random.Random(seed)
    nrm = Vector(normal).normalized()
    up0 = Vector((0, 0, 1)); side = up0.cross(nrm).normalized()
    up = nrm.cross(side).normalized()
    ca, sa = math.cos(angle), math.sin(angle)
    side, up = side * ca + up * sa, up * ca - side * sa
    nx, ny = 14, 20
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    uvl = bm.loops.layers.uv.new()
    ph = [R_.uniform(0, 6.28) for _ in range(4)]
    grid = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u_, v_ = i / nx, j / ny
            off = 0.0006 * (math.sin(u_ * 9 + ph[0]) * math.sin(v_ * 7 + ph[1]) + 0.5 * math.sin(u_ * 23 + v_ * 17 + ph[2]))
            if lift: off += lift * max(0.0, (u_ - 0.6) / 0.4) ** 2 * max(0.0, (v_ - 0.6) / 0.4) ** 2
            if curl: off += curl * max(0.0, (0.25 - v_) / 0.25) ** 2
            p = Vector(centre) + side * (u_ - 0.5) * w + up * (v_ - 0.5) * h + nrm * (0.0015 + abs(off))
            row.append((bm.verts.new(p), u_, v_))
        grid.append(row)
    for j in range(ny):
        for i in range(nx):
            q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
            f = bm.faces.new([t[0] for t in q])
            for lp, t in zip(f.loops, q): lp[uvl].uv = (t[1], t[2])
    bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def poster_wall(W, spots, seed=11):
    """Layers of posters on one face. `spots` = (u, z, w, h, art, tear, side,
    lift, angle); later ones go over earlier ones. Uses its own random
    numbers so the rest of the street is not disturbed."""
    out = []
    for k, (u, z, w, h, art, tear, side, lift, ang) in enumerate(spots):
        mat = paper_mat('wposter_%s_%d' % (art, k), art + '.png', tear=tear, side=side, age=0.22 + 0.05 * (k % 3), seed=seed + k)
        c = W.P(u, 0.004 + k * 0.0012, z + h / 2)
        out.append(poster('wposter', c, W.n, w, h, mat, seed=seed + k, lift=lift, angle=ang))
    return out


# ------------------------------------------------------------------ textures for the close-ups
def swap_material(objs, mat):
    for o in objs:
        if o.type != 'MESH': continue
        if o.data.users > 1: o.data = o.data.copy()
        o.data.materials.clear(); o.data.materials.append(mat)


STREET_SIMPLE = False   # set by dress_street: one calmer level of shutter detail for the whole street view


def louvred_shutter(o, colour, hinge_side, pbr_paint, iron, top_trim=0.0, narrow=0.0):
    """Replace a street shutter (a slab plus louvre bars) by joinery seen up
    close: two stiles and three rails framing angled slats in two panels,
    painted (chipped, over timber), with strap hinges and a holdback.
    `o` is the shutter slab; its bounding box gives size and facing."""
    from kit import box
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(c[i] for c in cs) for i in range(3)]); hi = Vector([max(c[i] for c in cs) for i in range(3)])
    hi.z -= top_trim                          # stop short of whatever sits above (an arch's springer)
    ext = hi - lo; ctr = (lo + hi) / 2
    ax = 0 if ext.x > ext.y else 1           # the shutter's width runs along x or y
    t = Vector((1, 0, 0)) if ax == 0 else Vector((0, 1, 0))
    nrm = Vector((0, -1, 0)) if ax == 0 else Vector((1, 0, 0))   # the faces the street camera sees
    W_, H_, D_ = ext[ax], ext.z, max(ext[1 - ax], 0.012)
    front = ctr.copy()  # slats sit in the middle of the depth
    if narrow > 0:
        # give up some width on the free (outer) edge, keeping the hinge where it is,
        # so a strip of wall shows between this shutter and its neighbour (or a pipe)
        cut = W_ * narrow; W_ -= cut
        front += t * hinge_side * cut / 2
    out = []
    st = W_ * 0.16; rail = H_ * 0.07
    def bx(name, along, z, w, h, d, rot=0.0, mat=pbr_paint, off=0.0):
        size = (w, d, h) if ax == 0 else (d, w, h)
        b_ = box(name, front + t * along + Vector((0, 0, z)) + nrm * off, size, mat, bevel=min(0.0025, d * 0.25))
        if rot: b_.rotation_euler = (rot, 0, 0) if ax == 0 else (0, rot, 0)
        out.append(b_); return b_
    if STREET_SIMPLE:
        # the street's level of detail: a frame, a few broad slats, a backing board; no ironmongery
        st = W_ * 0.14; rail = H_ * 0.06
        for sg in (-1, 1): bx('zs_stile', sg * (W_ - st) / 2, 0, st, H_, D_)
        for zf in (-0.5, 0.5): bx('zs_rail', 0, zf * (H_ - rail), W_ - 2 * st + 0.002, rail, D_ * 0.92)
        pitch = max(0.05, H_ * 0.085); inner = W_ - 2 * st
        z = -H_ / 2 + rail + pitch * 0.6
        while z < H_ / 2 - rail - pitch * 0.3:
            bx('zs_slat', 0, z, inner + 0.001, pitch * 0.9, D_ * 0.25, rot=0.6)
            z += pitch
        bx('zs_back', 0, 0, W_ - st, H_ - rail, max(0.002, D_ * 0.15), off=-D_ * 0.38)
        return out
    for sg in (-1, 1):
        bx('zs_stile', sg * (W_ - st) / 2, 0, st, H_, D_)
    for zf in (-0.5, 0.0, 0.5):
        zz = zf * (H_ - rail)
        bx('zs_rail', 0, zz, W_ - 2 * st + 0.002, rail, D_ * 0.92)
    # slats in two panels, tilted like real louvres
    pitch = H_ * 0.045; inner = W_ - 2 * st
    for (z0, z1) in ((-H_ / 2 + rail, -rail / 2), (rail / 2, H_ / 2 - rail)):
        k = 0; z = z0 + pitch * 0.6
        while z < z1 - pitch * 0.3:
            bx('zs_slat', 0, z, inner + 0.001, pitch * 1.25, D_ * 0.18, rot=0.75)
            z += pitch; k += 1
    # a board behind the slats (the street model's own backing is full width; it is hidden)
    bx('zs_back', 0, 0, W_ - st, H_ - rail, max(0.002, D_ * 0.15), off=-D_ * 0.38)
    # short hinge plates on the hinge stile only, a holdback at the bottom
    hs = hinge_side
    for zf in (-0.33, 0.33):
        bx('zs_hinge', hs * (W_ - st) / 2, zf * H_, st * 0.8, H_ * 0.03, 0.003, mat=iron, off=D_ / 2 + 0.0015)
        bx('zs_knuckle', hs * (W_ / 2 + 0.003), zf * H_, 0.008, H_ * 0.05, 0.008, mat=iron, off=0.0)
    bx('zs_dog', -hs * (W_ / 2 - st / 2), -H_ * 0.44, 0.006, H_ * 0.05, 0.006, mat=iron, off=D_ / 2 + 0.003)
    return out


def _bbox(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(c[i] for c in cs) for i in range(3)]), Vector([max(c[i] for c in cs) for i in range(3)])




def lead(name):
    """Old roofing lead: dark blue-grey, a pale chalky patina in streaks
    running down the slope, soft dents, a dull sheen."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, n, l, b = node_mat(name)
    tc = n.new('ShaderNodeTexCoord')
    st = n.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (30, 30, 3)
    l.new(tc.outputs['Object'], st.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 8
    l.new(st.outputs['Vector'], nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); l.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    e0, e1 = ramp.color_ramp.elements
    e0.position = 0.38; e0.color = (0.09, 0.1, 0.115, 1)
    e1.position = 0.72; e1.color = (0.36, 0.38, 0.38, 1)
    l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0.35; b.inputs['Roughness'].default_value = 0.6
    dn = n.new('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value = 60; dn.inputs['Detail'].default_value = 4
    l.new(tc.outputs['Object'], dn.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; bp.inputs['Distance'].default_value = 0.003
    l.new(dn.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m



def lime(name, col):
    """Old lime plaster, kept up: the wall's own colour with soft, broad
    mottling from repainting, a fine trowelled grain and the odd hairline,
    and no grime: old and lived-in, not falling apart."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, n, l, b = node_mat(name)
    geo = n.new('ShaderNodeNewGeometry')
    broad = n.new('ShaderNodeTexNoise'); broad.inputs['Scale'].default_value = 1.6; broad.inputs['Detail'].default_value = 3
    l.new(geo.outputs['Position'], broad.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); l.new(broad.outputs['Fac'], ramp.inputs['Fac'])
    e0, e1 = ramp.color_ramp.elements
    e0.position = 0.3; e0.color = (col[0] * 0.9, col[1] * 0.9, col[2] * 0.88, 1)
    e1.position = 0.7; e1.color = (min(1, col[0] * 1.08), min(1, col[1] * 1.08), min(1, col[2] * 1.06), 1)
    fine = n.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 40; fine.inputs['Detail'].default_value = 8
    l.new(geo.outputs['Position'], fine.inputs['Vector'])
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'OVERLAY'; mix.inputs['Factor'].default_value = 0.12
    l.new(ramp.outputs['Color'], mix.inputs['A']); l.new(fine.outputs['Color'], mix.inputs['B'])
    l.new(mix.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.88
    grain = n.new('ShaderNodeTexNoise'); grain.inputs['Scale'].default_value = 160; grain.inputs['Detail'].default_value = 6
    l.new(geo.outputs['Position'], grain.inputs['Vector'])
    trowel = n.new('ShaderNodeTexNoise'); trowel.inputs['Scale'].default_value = 7; trowel.inputs['Detail'].default_value = 2
    l.new(geo.outputs['Position'], trowel.inputs['Vector'])
    h = n.new('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; h.inputs[1].default_value = 0.35
    l.new(trowel.outputs['Fac'], h.inputs[0]); l.new(grain.outputs['Fac'], h.inputs[2])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.002
    l.new(h.outputs['Value'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def oak(name, col=(0.24, 0.14, 0.07), axis=0):
    """Old oiled oak: straight grain running along the piece (axis 0/1/2 =
    x/y/z), fine darker lines and broader streaks, a soft sheen."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, n, l, b = node_mat(name)
    tc = n.new('ShaderNodeTexCoord')
    sc_ = [70.0, 70.0, 70.0]; sc_[axis] = 1.2
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = tuple(sc_)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    fine = n.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 1.0; fine.inputs['Detail'].default_value = 8; fine.inputs['Roughness'].default_value = 0.6
    l.new(mp.outputs['Vector'], fine.inputs['Vector'])
    sc2 = [12.0, 12.0, 12.0]; sc2[axis] = 0.6
    mp2 = n.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = tuple(sc2)
    l.new(tc.outputs['Object'], mp2.inputs['Vector'])
    broad = n.new('ShaderNodeTexNoise'); broad.inputs['Scale'].default_value = 1.0; broad.inputs['Detail'].default_value = 3
    l.new(mp2.outputs['Vector'], broad.inputs['Vector'])
    mx = n.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.6
    l.new(fine.outputs['Fac'], mx.inputs[0]); l.new(broad.outputs['Fac'], mx.inputs[2])
    sub = n.new('ShaderNodeMath'); sub.operation = 'MULTIPLY'; sub.inputs[1].default_value = 0.62
    l.new(mx.outputs['Value'], sub.inputs[0])
    ramp = n.new('ShaderNodeValToRGB'); l.new(sub.outputs['Value'], ramp.inputs['Fac'])
    e0, e1 = ramp.color_ramp.elements
    e0.position = 0.35; e0.color = (col[0] * 0.82, col[1] * 0.8, col[2] * 0.8, 1)
    e1.position = 0.65; e1.color = (min(1, col[0] * 1.1), min(1, col[1] * 1.1), min(1, col[2] * 1.08), 1)
    l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.7
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; bp.inputs['Distance'].default_value = 0.001
    l.new(fine.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def oak_swap(objs, col=(0.17, 0.11, 0.07)):
    """Oak with the grain along each piece's longest side."""
    for o in objs:
        d = o.dimensions; ax = max(range(3), key=lambda i: d[i])
        swap_material([o], oak('dk_oak_%d' % ax, col, ax))


def _flat(objs):
    """Walls with window holes cut in them: smooth shading bends the normals
    round the cuts, and a box-projected texture then smears into streaks."""
    for o in objs:
        for p in o.data.polygons: p.use_smooth = False


def _inside(o, region):
    lo, hi = _bbox(o); c = (lo + hi) / 2
    (x0, x1, y0, y1, z0, z1) = region
    return x0 < c.x < x1 and y0 < c.y < y1 and z0 < c.z < z1


def _base_colour(m, default=(0.5, 0.2, 0.15)):
    try:
        b = m.node_tree.nodes['Principled BSDF']
        if not b.inputs['Base Color'].is_linked: return tuple(b.inputs['Base Color'].default_value[:3])
        for nd in m.node_tree.nodes:   # varied()/solid(): the colour sits on a ramp or mix
            if nd.type == 'VALTORGB': return tuple(nd.color_ramp.elements[0].color[:3])
            if nd.type == 'BRICK_TEXTURE': return tuple(nd.inputs['Color1'].default_value[:3])
    except Exception: pass
    return default


def clay(name, col, seed=0):
    """Old fired brick, close up: mottled colour from the kiln, small pits
    and grit, soot settled on the lower faces, and a rough worn surface."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, n, l, b = node_mat(name)
    tc = n.new('ShaderNodeTexCoord'); geo = n.new('ShaderNodeNewGeometry')
    mot = n.new('ShaderNodeTexNoise'); mot.noise_dimensions = '4D'; mot.inputs['W'].default_value = seed * 2.3
    mot.inputs['Scale'].default_value = 28; mot.inputs['Detail'].default_value = 10; mot.inputs['Roughness'].default_value = 0.65
    l.new(tc.outputs['Object'], mot.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); l.new(mot.outputs['Fac'], ramp.inputs['Fac'])
    e0, e1 = ramp.color_ramp.elements
    e0.position = 0.3; e0.color = (col[0] * 0.55, col[1] * 0.5, col[2] * 0.55, 1)
    e1.position = 0.72; e1.color = (min(1, col[0] * 1.45), min(1, col[1] * 1.5), min(1, col[2] * 1.4), 1)
    pits = n.new('ShaderNodeTexVoronoi'); pits.inputs['Scale'].default_value = 260
    l.new(tc.outputs['Object'], pits.inputs['Vector'])
    pm = n.new('ShaderNodeMapRange'); pm.inputs['From Min'].default_value = 0.0; pm.inputs['From Max'].default_value = 0.18
    l.new(pits.outputs['Distance'], pm.inputs['Value'])
    dk = n.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'
    inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; l.new(pm.outputs['Result'], inv.inputs[1])
    l.new(inv.outputs[0], dk.inputs['Factor']); l.new(ramp.outputs['Color'], dk.inputs['A']); dk.inputs['B'].default_value = (0.25, 0.2, 0.18, 1)
    # soot on faces turned down
    sz = n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Normal'], sz.inputs[0])
    soot = n.new('ShaderNodeMapRange'); soot.inputs['From Min'].default_value = 0.2; soot.inputs['From Max'].default_value = -0.8
    soot.inputs['To Max'].default_value = 0.6; l.new(sz.outputs['Z'], soot.inputs['Value'])
    sm = n.new('ShaderNodeMix'); sm.data_type = 'RGBA'; sm.blend_type = 'MULTIPLY'
    l.new(soot.outputs['Result'], sm.inputs['Factor']); l.new(dk.outputs['Result'], sm.inputs['A']); sm.inputs['B'].default_value = (0.3, 0.28, 0.27, 1)
    l.new(sm.outputs['Result'], b.inputs['Base Color'])
    grit = n.new('ShaderNodeTexNoise'); grit.inputs['Scale'].default_value = 300; grit.inputs['Detail'].default_value = 8
    l.new(tc.outputs['Object'], grit.inputs['Vector'])
    h = n.new('ShaderNodeMath'); h.operation = 'ADD'; l.new(grit.outputs['Fac'], h.inputs[0]); l.new(pm.outputs['Result'], h.inputs[1])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.004
    l.new(h.outputs['Value'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.9
    return m


def brick_arch(c, r, n, t, mats, mortar, seed=0, rings=2):
    """A rowlock arch: rings of bricks set on edge, end faces showing, each
    the size of the wall's own bricks, with mortar between. c is the arch
    centre on the wall face, r the opening's radius, n the wall's outward
    normal, t the direction along the wall."""
    from kit import box
    R_ = random.Random(seed)
    up = Vector((0, 0, 1))
    head, thick, gap = 0.036, 0.024, 0.0045
    r0 = r + 0.004
    outer = r0 + rings * (head + gap)
    # the mortar bed behind the bricks: a half ring just proud of the wall
    me = bpy.data.meshes.new('arch_mortar'); bm = bmesh.new()
    N = 40; ring_in, ring_out = [], []
    for i in range(N + 1):
        a = math.pi * i / N; d = t * math.cos(a) + up * math.sin(a)
        ring_in.append(bm.verts.new(c + d * (r0 - 0.002) + n * 0.002))
        ring_out.append(bm.verts.new(c + d * (outer + 0.002) + n * 0.002))
    for i in range(N):
        bm.faces.new((ring_in[i], ring_in[i + 1], ring_out[i + 1], ring_out[i]))
    bm.to_mesh(me); bm.free(); me.materials.append(mortar)
    link(bpy.data.objects.new('arch_mortar', me))
    for k in range(rings):
        rm = r0 + k * (head + gap) + head / 2
        nb = max(9, round(math.pi * rm / (thick + gap)))
        da = math.pi / nb
        tang = 2 * rm * math.sin(da / 2) - gap
        for i in range(nb):
            a = (i + 0.5) * da + R_.uniform(-0.004, 0.004)
            rad = t * math.cos(a) + up * math.sin(a)
            tan = -t * math.sin(a) + up * math.cos(a)
            M = Matrix((tan, n, rad)).transposed()
            M = M @ Matrix.Rotation(R_.uniform(-0.03, 0.03), 3, 'Y')
            out = 0.004 + R_.uniform(-0.0015, 0.002)
            loc = c + rad * (rm + R_.uniform(-0.001, 0.001)) + n * (out - 0.012)
            o = box('arch_brick', loc, (tang * R_.uniform(0.93, 1.0), 0.024, head - R_.uniform(0.001, 0.003)),
                    R_.choice(mats), bevel=0.0018, seg=2, rot=M.to_euler())
    return outer


def dress_closeup(sc, kind, region, windows_u=(), shutter_paint=None, robot=False, neighbour=False):
    """Swap in real textures (and rebuilt shutters) for one close-up.
    kind: 'community' (the bakery's brick, stone sills and lintels),
          'design' (the tall house: brick, arches of brick, shutters),
          'shop' (shutters only). region bounds which objects are touched."""
    import boat_kit as BK
    from kit import solid, box
    if not BK.available(): return
    bpy.context.view_layer.update()      # objects the zoom just made need their world matrices
    import window_closeup as WCU
    stone = BK.pbr('dk_stone', 'concrete_floor_worn_001', 0.6, tint=(2.4, 2.25, 2.0))
    iron = solid('dk_iron', (0.05, 0.05, 0.055), 0.45, metal=0.8)
    objs = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
    base = lambda o: o.name.split('.')[0]
    x0, x1, y0, y1, z0, z1 = region
    if kind == 'community':
        swap_material([o for o in objs if base(o) == 'D'], BK.pbr('dk_brick_bakery', 'medieval_red_brick', 0.9, tint=(1.45, 1.22, 0.98), world=True))
        _flat([o for o in objs if base(o) == 'D'])
        swap_material([o for o in objs if base(o) in ('sill', 'lintel', 'string', 'coping') and _inside(o, region)], stone)
        # the graffiti tag half hidden behind the sill (a text curve, not a mesh)
        for o in sc.objects:
            if base(o) == 'tag' and not o.hide_render and _inside(o, region): print('DRESS hid', o.name); o.hide_render = True
        # loose bits hanging under the sills (leftovers from the street's window clutter)
        for o in objs:
            if base(o) in ('D', 'sill', 'lintel', 'string', 'coping', 'wposter') or o.name.startswith('zp_'): continue
            lo, hi = _bbox(o); c = (lo + hi) / 2
            if -2.95 < c.x < -2.55 and -2.75 < c.y < -1.15 and 0.3 < c.z < 0.53 and max(hi - lo) < 0.15:
                print('DRESS hid', o.name); o.hide_render = True
    if kind == 'design':
        walls = [o for o in objs if base(o) == 'A']
        swap_material(walls, BK.pbr('dk_brick_tall', 'medieval_red_brick', 0.9, tint=(0.95, 0.82, 0.78), world=True))
        _flat(walls)
        swap_material([o for o in objs if base(o) in ('sill', 'string', 'lintel') and _inside(o, region)], stone)
        # the eave: its stone brackets and the cornice they carry
        rx0, rx1, ry0, ry1, rz0, rz1 = region
        eave = [o for o in objs if base(o) in ('bracket', 'cornice') and _inside(o, (rx0, rx1, ry0 - 0.2, ry1 + 1.6, rz0, rz1 + 1.2))]
        swap_material(eave, stone); print('DRESS eave', len(eave))
        # the arch bricks keep their shape; only their clay changes, to the
        # wall's own brick colours (sampled from its texture), on this floor
        # and the one below
        R_ = random.Random(5)
        clays = [clay('dk_clay_%d' % k, t, k) for k, t in
                 enumerate(((0.25, 0.08, 0.042), (0.28, 0.1, 0.05), (0.29, 0.12, 0.072),
                            (0.21, 0.08, 0.055), (0.32, 0.15, 0.1), (0.17, 0.07, 0.05)))]
        x0, x1, y0, y1, z0, z1 = region
        arches = set()
        for o in objs:
            if base(o) == 'voussoir' and _inside(o, (x0, x1, y0, y1, z0 - 1.4, z1)):
                swap_material([o], R_.choice(clays))
                if 'arch' in o.keys(): arches.add(tuple(round(v, 3) for v in o['arch']))
                if not any(md.type == 'BEVEL' for md in o.modifiers):
                    md = o.modifiers.new('chip', 'BEVEL'); md.width = 0.004; md.segments = 2
        print('DRESS arches', len(arches))
        # street cables (lantern strings) run across this wall at shutter
        # height; up close they read as scratches. The drone's own wires are
        # limbs too, but only a few centimetres long.
        for o in objs:
            if base(o) != 'limb' or not _inside(o, (x0, x1, y0, y1, z0 - 1.4, z1)): continue
            lo, hi = _bbox(o)
            if (hi - lo).length > 0.1:
                o.hide_render = True; print('DRESS hid', o.name)
        # the bakery's chimney stands between the camera and this wall: in
        # the fly-in it slides across the frame edge, so leave it out here
        for o in sc.objects:
            if o.hide_render or not (o.name.startswith('ch_') or o.name.startswith('chimney') or o.name.startswith('pigeon')): continue
            lo, hi = _bbox(o); c = (lo + hi) / 2
            if c.x < -2.5 and c.y < 0.4:
                o.hide_render = True; print('DRESS hid', o.name)
    if kind == 'swarm':
        # the blue house: old lime plaster in the wall's own colour, stone sill and lintel
        walls = [o for o in objs if base(o) == 'C']
        if walls:
            col = _base_colour(walls[0].active_material, (0.55, 0.45, 0.33))
            mean = (0.616, 0.48, 0.338)      # the render texture's average (linear)
            tint = tuple(round(min(4.0, col[i] / mean[i]), 3) for i in range(3))
            swap_material(walls, BK.pbr('dk_plaster_blue', 'concrete_wall_003', 1.2, tint=tint, world=True)); _flat(walls)
        swap_material([o for o in objs if base(o) in ('sill', 'lintel', 'string', 'coping') and _inside(o, region)], stone)
    def plaster(base_name, default):
        walls = [o for o in objs if base(o) == base_name]
        if not walls: return
        col = _base_colour(walls[0].active_material, default)
        mean = (0.616, 0.48, 0.338)      # the render texture's average (linear)
        tint = tuple(round(min(4.0, col[i] / mean[i]), 3) for i in range(3))
        swap_material(walls, BK.pbr('dk_plaster_' + base_name, 'concrete_wall_003', 1.2, tint=tint, world=True)); _flat(walls)
    if kind == 'watif':
        # the shop's upstairs: kept-up lime plaster in its own colour, stone sill and lintel
        wallb = [o for o in objs if base(o) == 'B']
        if wallb: swap_material(wallb, lime('dk_lime_B', _base_colour(wallb[0].active_material, (0.5, 0.52, 0.42)))); _flat(wallb)
        swap_material([o for o in objs if base(o) in ('sill', 'lintel', 'string', 'coping') and _inside(o, region)], stone)
        # in the close-up, the neighbours get the same frosted glass and painted frame as the WatIf window
        fg = bpy.data.materials.get('frosted_glow'); zf = bpy.data.materials.get('zoom_frame')
        if neighbour:
            # seen from another zoom: keep its own lit glass, paint its frames over timber in their own colour
            fg = zf = None
            for o in objs:
                if base(o) in ('mull', 'frame', 'wc', 'wct') and _inside(o, region) and o.active_material:
                    col = _base_colour(o.active_material, (0.8, 0.76, 0.68))
                    swap_material([o], WCU.painted_wood('dk_frame_%.2f%.2f%.2f' % col, col))
        if fg:
            nb = [o for o in objs if base(o) == 'pane' and _inside(o, region)]
            swap_material(nb, fg); print('DRESS frosted neighbours', [o.name for o in nb])
        if zf: swap_material([o for o in objs if base(o) in ('mull', 'frame', 'wc', 'wct') and _inside(o, region)], zf)
    if kind == 'lilies':
        wallc = [o for o in objs if base(o) == 'C']
        if wallc:
            swap_material(wallc, lime('dk_lime_C', _base_colour(wallc[0].active_material, (0.55, 0.45, 0.33)))); _flat(wallc)
        # the bay: larger, plainer brick than the tall house's, carried on oak
        bay = [o for o in objs if base(o) in ('bay', 'bay_corbel') and _inside(o, region)]
        swap_material(bay, BK.pbr('dk_bay_brick', 'red_bricks_04', 1.35, tint=(1.1, 0.92, 0.85), world=True)); _flat(bay)
        oak_swap([o for o in objs if base(o) in ('bay_sill', 'bay_cornice', 'bay_dentil', 'lintel') and _inside(o, region)])
        # all the window joinery in one quiet, deep brown paint: bay posts and bars, the casement, the frames below
        joinery = solid('dk_lilies_joinery', (0.11, 0.075, 0.055), 0.62)
        swap_material([o for o in objs if base(o) in ('bay_post', 'bay_mull', 'bay_rail', 'bay_bar') and _inside(o, region)], joinery)
        swap_material([o for o in objs if base(o) in ('bay_roof', 'bay_seam') and _inside(o, region)], lead('dk_lead'))
        swap_material([o for o in objs if base(o) in ('sill', 'string', 'coping') and _inside(o, region)], stone)
        # the pendant drops under the bay and the ball on its roof don't belong to this house
        for o in objs:
            if base(o) in ('bay_drop', 'bay_finial') and _inside(o, region): o.hide_render = True; print('DRESS hid', o.name)
        # the doors and windows below: painted joinery, like the bay
        swap_material([o for o in objs if base(o) in ('door', 'frame', 'mull', 'sash', 'casing') and _inside(o, (x0, x1, y0, y1, z0 - 0.9, z1))], joinery)
        # the door under the bay: its glass becomes a leaded lily panel, lit from the hall
        import zoom_props as ZP_
        tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'lily_transom.png')
        for o in objs:
            if base(o) == 'transom' and _inside(o, (x0, x1, y0, y1, z0 - 0.9, z1)):
                lo, hi = _bbox(o); c = (lo + hi) / 2
                o.hide_render = True
                for bar in objs:
                    if base(bar) == 'door_bar':
                        bc = sum(_bbox(bar), Vector()) / 2
                        if (bc - c).length < 0.25: bar.hide_render = True
                w_, h_ = hi.x - lo.x, hi.z - lo.z
                bpy.ops.mesh.primitive_plane_add(size=1, location=(c.x, lo.y - 0.003, c.z), rotation=(math.pi / 2, 0, 0))
                pl = bpy.context.active_object; pl.name = 'dk_lily_glass'; pl.scale = (w_, h_, 1)
                pl.data.materials.append(ZP_._screen_mat('dk_lily_glass', tex, 1.15))
                # a thin lead surround so the panel sits in the door
                lead_ = solid('dk_came', (0.03, 0.028, 0.026), 0.4, metal=0.6)
                for (dx, dz, sx, sz) in ((0, h_ / 2, w_ + 0.012, 0.012), (0, -h_ / 2, w_ + 0.012, 0.012), (w_ / 2, 0, 0.012, h_), (-w_ / 2, 0, 0.012, h_)):
                    box('dk_lily_came', Vector((c.x + dx, lo.y - 0.005, c.z + dz)), (sx, 0.008, sz), lead_, bevel=0.002)
                print('DRESS lily glass in', o.name)
        # the birdcage in the next window: thin bars that read as a thing floating behind the glass
        for o in objs:
            c = sum((_bbox(o)[0], _bbox(o)[1]), Vector()) / 2
            if base(o) in ('limb', 'bird', 'cage', 'cage_base', 'cage_top', 'cage_hook') and 0.75 < c.x < 1.0 and 2.2 < c.y < 2.36 and 1.85 < c.z < 2.3:
                o.hide_render = True
        # the string course: its top level with the underside of the window sill above it
        sills = [o for o in objs if base(o) == 'sill' and _inside(o, region)]
        for st_ in [o for o in objs if base(o) == 'string' and _inside(o, region)]:
            slo, shi = _bbox(st_)
            above = [sl for sl in sills if 0 < _bbox(sl)[0].z - shi.z < 0.35]
            if above:
                dz = min(_bbox(sl)[0].z for sl in above) - shi.z
                st_.location.z += dz; print('DRESS raised', st_.name, round(dz, 3))
        # ivy sitting in a ball on the bay roof: let it hang down the wall beside the bay instead
        clump = [o for o in sc.objects if base(o) == 'leaf' and not o.hide_render and 2.5 < o.location.x < 3.95 and -0.8 < o.location.y < 0.5 and o.location.z > 2.3]
        if clump:
            for o in clump: o.hide_render = True
            print('DRESS ivy rehung', len(clump))
    x0, x1, y0, y1, z0, z1 = region
    pipes = [o for o in objs if base(o) in ('drain', 'drain_head') and x0 - 0.3 < _bbox(o)[0].x < x1 + 0.3 and y0 - 0.3 < _bbox(o)[0].y < y1 + 0.3]
    if kind in ('design', 'shop', 'swarm', 'watif', 'lilies'):
        shutters = [o for o in objs if base(o) == 'shutter' and _inside(o, region)]
        louvres = [o for o in objs if base(o) == 'louvre']
        # every window near here, so each shutter hinges toward its own window (neighbours' too)
        wus = list(windows_u)
        for pn in objs:
            if base(pn) in ('pane', 'sash_frost0', 'sash_frost1', 'sash_frost2') and _inside(pn, (x0 - 0.8, x1 + 0.8, y0 - 0.3, y1 + 0.3, z0 - 0.5, z1 + 0.5)):
                plo, phi = _bbox(pn); pc = (plo + phi) / 2
                if (phi - plo).z > 0.25: wus.append(pc.x if (phi - plo).x >= (phi - plo).y else pc.y)
        for o in shutters:
            lo, hi = _bbox(o); c = (lo + hi) / 2
            ax = 0 if (hi - lo).x > (hi - lo).y else 1
            along = c.x if ax == 0 else c.y
            wu = min(wus, key=lambda u: abs(u - along)) if wus else along
            hinge = 1 if wu > along else -1
            col = shutter_paint or _base_colour(o.active_material)
            paint = WCU.painted_wood('dk_shutter_%.2f%.2f%.2f' % col, col)
            W0 = (hi - lo)[ax]
            narrow = {'watif': 0.05, 'design': 0.06, 'lilies': 0.1}.get(kind, 0.0) if not robot else 0.05
            # a down pipe running over the free edge: give it room
            for pp in pipes:
                plo, phi = _bbox(pp)
                if phi.z < lo.z or plo.z > hi.z: continue
                pa, pb = (plo.x, phi.x) if ax == 0 else (plo.y, phi.y)
                sa, sb = (lo.x, hi.x) if ax == 0 else (lo.y, hi.y)
                if pb < sa - 0.03 or pa > sb + 0.03: continue
                need = (sb - (pa - 0.035)) if hinge < 0 else ((pb + 0.035) - sa)
                if 0 < need < W0 * 0.3: narrow = max(narrow, need / W0); print('DRESS shutter clears pipe', o.name, round(need, 3))
                elif need > 0:
                    # too much to trim: move the pipe (and its head) clear of the shutter's free edge instead
                    dx = ((sb + 0.03) - pa) if hinge < 0 else ((sa - 0.03) - pb)
                    pc = (plo + phi) / 2
                    for q in pipes:
                        qc = sum(_bbox(q), Vector()) / 2
                        if abs((qc.x - pc.x) if ax == 0 else (qc.y - pc.y)) < 0.08:
                            if ax == 0: q.location.x += dx
                            else: q.location.y += dx
                    bpy.context.view_layer.update()
                    print('DRESS moved pipe clear of', o.name, round(dx, 3))
            louvred_shutter(o, col, hinge, paint, iron, top_trim=0.045 if kind == 'design' else 0.0, narrow=narrow)
            o.hide_render = True
            for bk in sc.objects:
                if bk.hide_render or not bk.name.split('.')[0] in ('zw_shutter_back', 'dw_shutter_back'): continue
                blo, bhi = _bbox(bk); bc = (blo + bhi) / 2
                if lo.x - 0.02 < bc.x < hi.x + 0.02 and lo.y - 0.02 < bc.y < hi.y + 0.02 and lo.z - 0.05 < bc.z < hi.z + 0.05:
                    bk.hide_render = True
            for lv in louvres:
                llo, lhi = _bbox(lv); lc = (llo + lhi) / 2
                if lo.x - 0.01 < lc.x < hi.x + 0.01 and lo.y - 0.01 < lc.y < hi.y + 0.01 and lo.z - 0.01 < lc.z < hi.z + 0.01:
                    lv.hide_render = True
    if kind in ('design', 'swarm', 'watif', 'lilies'):
        # backing boards the zoom laid where it dropped a doubled shutter: the rebuilt
        # shutters carry their own backs, so these only read as flat panels now
        for bk in sc.objects:
            if not bk.hide_render and bk.name.split('.')[0] == 'zw_shutter_back' and _inside(bk, region):
                bk.hide_render = True; print('DRESS hid', bk.name)
        # the window frames the zoom builds: paint over timber in their own colour
        for o in objs:
            if o.name.split('.')[0] in ('zf_stile', 'zf_rail', 'zf_meet', 'zf_head', 'zf_bar', 'zf_transom', 'zf_spoke') and _inside(o, region) and o.active_material:
                if kind == 'lilies': swap_material([o], solid('dk_lilies_joinery', (0.11, 0.075, 0.055), 0.62)); continue
                col = _base_colour(o.active_material, (0.8, 0.76, 0.68))
                swap_material([o], WCU.painted_wood('dk_frame_%.2f%.2f%.2f' % col, col))
    # down pipes up close: held off the wall on iron clips, so they read as pipes, not wall
    for pp in pipes:
        if base(pp) != 'drain': continue
        plo, phi = _bbox(pp); c = (plo + phi) / 2; r = (phi.x - plo.x) / 2
        swap_material([pp], solid('dk_pipe', (0.16, 0.13, 0.11), 0.5, metal=0.6))
        z = max(plo.z, z0 - 0.5) + 0.25
        while z < min(phi.z, z1 + 0.5):
            from kit import box as _box, cyl as _cyl
            _cyl('dk_pipe_band', (c.x, c.y, z), r + 0.004, 0.018, iron, verts=16)
            # the strap back to the wall (the wall lies behind the pipe, away from the camera)
            _box('dk_pipe_clip', (c.x, c.y + r + 0.012, z), (0.012, 0.026, 0.012), iron, bevel=0.002)
            z += 0.45
    print('DRESSED', kind)


def _remap_axis(o, ax, lo_v, hi_v, nl, nh):
    """Squeeze an object's vertices along world axis ax from [lo_v, hi_v] to [nl, nh]."""
    if o.data.users > 1: o.data = o.data.copy()
    M = o.matrix_world; Mi = M.inverted()
    k = (nh - nl) / max(1e-6, hi_v - lo_v)
    for v in o.data.vertices:
        w = M @ v.co
        w[ax] = nl + (w[ax] - lo_v) * k
        v.co = Mi @ w
    o.data.update()


def street_shutters_side_by_side(sc):
    """Neighbouring windows' shutters overlap where they meet (black seams in the
    street): squeeze each overlapping pair, louvres and all, so they stand side by
    side with a thin gap, as the close-ups now show them. Returns the boxes touched."""
    bpy.context.view_layer.update()
    shs = [(o, *_bbox(o)) for o in sc.objects if o.type == 'MESH' and not o.hide_render and o.name.split('.')[0] == 'shutter']
    lvs = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render and o.name.split('.')[0] == 'louvre']
    lvc = {o.name: sum(_bbox(o), Vector()) / 2 for o in lvs}
    cen = [(o, (lo + hi) / 2) for o, lo, hi in shs]
    owner = {}
    for lv in lvs:
        m = lvc[lv.name]
        o_, c_ = min(cen, key=lambda e: (Vector((e[1].x - m.x, e[1].y - m.y, 0)).length, abs(e[1].z - m.z)))
        if Vector((c_.x - m.x, c_.y - m.y, 0)).length < 0.3: owner.setdefault(o_.name, []).append(lv)
    boxes, done = [], set()
    for i, (a_, alo, ahi) in enumerate(shs):
        for b_, blo, bhi in shs[i + 1:]:
            if a_.name in done or b_.name in done: continue
            ox = min(ahi.x, bhi.x) - max(alo.x, blo.x); oy = min(ahi.y, bhi.y) - max(alo.y, blo.y)
            oz = min(ahi.z, bhi.z) - max(alo.z, blo.z)
            if not (oz > 0.1 and ((ox > 0.02 and oy > -0.01) or (oy > 0.02 and ox > -0.01))): continue
            ax = 0 if ox > 0.02 else 1
            mid = (max(alo[ax], blo[ax]) + min(ahi[ax], bhi[ax])) / 2
            if alo[ax] + ahi[ax] < blo[ax] + bhi[ax]: (f, flo, fhi), (s_, slo, shi) = (a_, alo, ahi), (b_, blo, bhi)
            else: (f, flo, fhi), (s_, slo, shi) = (b_, blo, bhi), (a_, alo, ahi)
            if mid - 0.008 - flo[ax] < 0.08 or shi[ax] - (mid + 0.008) < 0.08: continue
            for o_, lo_, hi_, nl, nh in ((f, flo, fhi, flo[ax], mid - 0.008), (s_, slo, shi, mid + 0.008, shi[ax])):
                for q in [o_] + owner.get(o_.name, []):
                    _remap_axis(q, ax, lo_[ax], hi_[ax], nl, nh)
            done.update((a_.name, b_.name))
            lo = Vector([min(alo[j], blo[j]) - 0.06 for j in range(3)]); hi = Vector([max(ahi[j], bhi[j]) + 0.06 for j in range(3)])
            boxes.append((lo.x, hi.x, lo.y, hi.y, lo.z, hi.z))
            print('STREET shutters side by side', f.name, s_.name)
    bpy.context.view_layer.update()
    return boxes


def dress_street(sc):
    """Carry the close-ups' fixes back into the street picture. Returns patch boxes."""
    global STREET_SIMPLE
    STREET_SIMPLE = True
    boxes = street_shutters_side_by_side(sc)
    bpy.context.view_layer.update()
    panes = [_bbox(o) for o in sc.objects if o.type == 'MESH' and not o.hide_render and o.name.split('.')[0] in ('pane', 'sash_frost0', 'sash_frost1', 'sash_frost2')
             and (lambda b: (b[1] - b[0]).z > 0.25)(_bbox(o))]
    # the Lilies building: the same dressing as its close-up (bay brick, joinery,
    # plaster, lead roof, no pendant balls, ivy hanging down, sill string course)
    import window_closeup as WCU
    bpy.context.view_layer.update()
    dress_closeup(sc, 'lilies', (2.9, 4.8, -0.7, 0.6, 0.55, 2.9), windows_u=(3.79, 4.26, 3.3, 4.2))
    cs = [o for o in sc.objects if o.type == 'MESH' and o.name.split('.')[0] == 'C']
    lo = Vector((2.9, -0.7, 0.4)); hi = Vector((4.8, 0.6, 3.1))
    for o in cs:
        a, b = _bbox(o); lo = Vector([min(lo[j], a[j]) for j in range(3)]); hi = Vector([max(hi[j], b[j]) for j in range(3)])
    boxes.append((lo.x - 0.05, hi.x + 0.05, lo.y - 0.05, hi.y + 0.05, max(0.0, lo.z - 0.05), hi.z + 0.4))
    # the WatIf floor: its window and both neighbours dressed alike (frames, shutters, sills, plaster)
    dress_closeup(sc, 'watif', (-1.05, 1.45, 1.9, 2.5, 1.3, 2.9), windows_u=(-0.56, 0.21, 0.99))
    lo = Vector((-1.05, 1.9, 1.3)); hi = Vector((1.45, 2.5, 2.9))
    for o in sc.objects:
        if o.type == 'MESH' and o.name.split('.')[0] == 'B':
            a, b = _bbox(o); lo = Vector([min(lo[j], a[j]) for j in range(3)]); hi = Vector([max(hi[j], b[j]) for j in range(3)])
    boxes.append((lo.x - 0.05, hi.x + 0.05, lo.y - 0.05, hi.y + 0.3, max(0.0, lo.z - 0.05), hi.z + 0.4))
    # every other shutter on the street: the same calm joinery, so none stand apart
    paint_for = {}
    n_ = 0
    for o in [q for q in sc.objects if q.type == 'MESH' and not q.hide_render and q.name.split('.')[0] == 'shutter']:
        lo_, hi_ = _bbox(o); c = (lo_ + hi_) / 2
        ax = 0 if (hi_ - lo_).x > (hi_ - lo_).y else 1
        # hinge toward the nearest window pane on the same wall
        best = None
        for pn in panes:
            plo, phi = pn
            if abs(((plo + phi) / 2).z - c.z) > 0.6: continue
            if ax == 0 and abs(plo.y - lo_.y) > 0.25: continue
            if ax == 1 and abs(plo.x - lo_.x) > 0.25: continue
            pu = ((plo + phi) / 2)[ax]
            if best is None or abs(pu - c[ax]) < abs(best - c[ax]): best = pu
        hinge = 1 if (best if best is not None else c[ax] + 1) > c[ax] else -1
        col = _base_colour(o.active_material)
        paint = paint_for.setdefault(col, WCU.painted_wood('dk_shutter_%.2f%.2f%.2f' % col, col))
        louvred_shutter(o, col, hinge, paint, None)
        o.hide_render = True
        for lv in [q for q in sc.objects if q.name.split('.')[0] == 'louvre' and not q.hide_render]:
            llo, lhi = _bbox(lv); lc = (llo + lhi) / 2
            if lo_.x - 0.01 < lc.x < hi_.x + 0.01 and lo_.y - 0.01 < lc.y < hi_.y + 0.01 and lo_.z - 0.01 < lc.z < hi_.z + 0.01:
                lv.hide_render = True
        n_ += 1
    print('STREET shutters rebuilt', n_)
    # the bread board on the fire window's sill (its close-up has a bare sill)
    for o in sc.objects:
        if o.name.split('.')[0] in ('board', 'loaf', 'cheese') and not o.hide_render:
            c = sum(_bbox(o), Vector()) / 2
            if 4.0 < c.x < 4.55 and 0.05 < c.y < 0.45 and 1.55 < c.z < 1.8:
                o.hide_render = True; print('STREET hid', o.name)
    return boxes


def _ivy_leaf_mesh():
    """A proper ivy leaf: five pointed lobes, cupped a little, a short stalk at the base."""
    if 'dk_ivy_leaf' in bpy.data.meshes: return bpy.data.meshes['dk_ivy_leaf']
    me = bpy.data.meshes.new('dk_ivy_leaf'); bm = bmesh.new()
    # outline (x across, y along the leaf, base at 0): lobes at the sides, the tip at the top
    out = [(0.0, 0.0), (0.006, -0.002), (0.012, 0.002), (0.019, 0.004), (0.015, 0.009), (0.017, 0.016), (0.011, 0.017),
           (0.009, 0.024), (0.004, 0.023), (0.0, 0.032)]
    pts = out + [(-x, y) for (x, y) in reversed(out[1:-1])]
    c = bm.verts.new((0, 0.012, 0.0015))
    ring = [bm.verts.new((x, y, 0.0035 * (x / 0.019) ** 2)) for (x, y) in pts]
    for a, b in zip(ring, ring[1:] + ring[:1]): bm.faces.new((c, a, b))
    bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    from kit import varied
    m = varied('dk_ivy_leaf', (0.07, 0.16, 0.045), 0.3, 0.42, bump=0.15, bump_scale=900)
    b_ = m.node_tree.nodes['Principled BSDF']
    b_.inputs['Subsurface Weight'].default_value = 0.0
    me.materials.append(m)
    return me


def ivy_planter(sc):
    """The tall house's ivy under the drone's window: it hung from nothing. Now it grows
    out of a small iron hayrack planter fixed under the sill, on stems, with real leaves."""
    from kit import box, cyl, solid, varied, link
    from canal_extras import limb
    rnd = random.Random(11)
    for o in sc.objects:
        if o.name.split('.')[0] == 'leaf' and not o.hide_render:
            c = o.matrix_world.translation
            if -4.5 < c.x < -3.95 and 1.0 < c.y < 1.26 and 3.45 < c.z < 3.96: o.hide_render = True
    iron = solid('dk_planter_iron', (0.03, 0.03, 0.032), 0.5, metal=0.7)
    coir = varied('dk_coir', (0.2, 0.12, 0.06), 0.2, 0.95, bump=0.8, bump_scale=600)
    soil = varied('dk_soil', (0.05, 0.035, 0.025), 0.2, 0.95, bump=0.5, bump_scale=400)
    X0, X1, YW, YF, ZT, ZB = -4.34, -4.10, 1.248, 1.185, 3.912, 3.85
    xm = (X0 + X1) / 2
    # a coir liner (a sloped trough) and soil, then the iron cage over it
    import bmesh as _bm
    me = bpy.data.meshes.new('dk_planter_liner'); bm = _bm.new()
    prof = [(YW, ZT), (YF + 0.004, ZT), (YF + 0.014, ZB + 0.012), (YW - 0.02, ZB), (YW, ZB + 0.004)]
    L = [bm.verts.new((X0 + 0.006, y, z)) for (y, z) in prof]; R_ = [bm.verts.new((X1 - 0.006, y, z)) for (y, z) in prof]
    for i in range(len(prof) - 1): bm.faces.new((L[i], L[i + 1], R_[i + 1], R_[i]))
    bm.faces.new(L[::-1]); bm.faces.new(R_)
    bm.to_mesh(me); bm.free(); me.materials.append(coir); link(bpy.data.objects.new('dk_planter_liner', me))
    box('dk_planter_soil', Vector((xm, (YW + YF) / 2 + 0.004, ZT - 0.006)), (X1 - X0 - 0.016, YW - YF - 0.012, 0.006), soil, bevel=0.002)
    limb(Vector((X0, YF, ZT)), Vector((X1, YF, ZT)), 0.0022, iron)                    # the top rim
    limb(Vector((X0, YW - 0.02, ZB)), Vector((X1, YW - 0.02, ZB)), 0.0018, iron)       # the bottom rail
    for k in range(10):                                                                  # the bars, front and round
        x = X0 + (X1 - X0) * k / 9
        limb(Vector((x, YF, ZT)), Vector((x, YF + 0.012, ZB + 0.018)), 0.0014, iron)
        limb(Vector((x, YF + 0.012, ZB + 0.018)), Vector((x, YW - 0.02, ZB)), 0.0014, iron)
    for x in (X0, X1):                                                                   # brackets screwed to the brick
        limb(Vector((x, YF, ZT)), Vector((x, YW, ZT)), 0.002, iron)
        limb(Vector((x, YW - 0.02, ZB)), Vector((x, YW, ZB + 0.01)), 0.002, iron)
        cyl('dk_planter_screw', Vector((x, YW - 0.001, ZT - 0.01)), 0.003, 0.003, iron, verts=8, rot=(math.pi / 2, 0, 0))
    # ivy: strands out over the front rim, draping over the string course below and hanging down
    stem = solid('dk_ivy_stem', (0.08, 0.07, 0.04), 0.7)
    leaf = _ivy_leaf_mesh()
    for s in range(9):
        x = X0 + 0.012 + (X1 - X0 - 0.024) * (s + rnd.uniform(-0.3, 0.3)) / 8
        Ls = rnd.uniform(0.16, 0.42)
        pts = []
        n = int(Ls / 0.012) + 2
        for j in range(n):
            t = j / (n - 1)
            z = ZT + 0.004 - t * Ls
            # out over the rim, then hanging; kept in front of the string course (front ~ y 1.205)
            y = YF - 0.004 - 0.02 * math.sin(min(1, t * 3) * math.pi / 2) - (0.012 if z < 3.79 else 0)
            pts.append(Vector((x + 0.012 * math.sin(t * 5 + s) + rnd.uniform(-0.002, 0.002), y, z)))
        for a, b in zip(pts, pts[1:]): limb(a, b, 0.0012, stem)
        for j, p in enumerate(pts[1:], 1):
            if rnd.random() < 0.85:
                side = 1 if j % 2 else -1
                sc_ = rnd.uniform(0.8, 1.25) * (1 - 0.35 * j / len(pts))
                o = link(bpy.data.objects.new('dk_ivy_leaf', leaf))
                M = (Matrix.Rotation(math.pi + side * rnd.uniform(0.6, 1.3), 3, 'Y') @ Matrix.Rotation(math.pi / 2 + rnd.uniform(-0.35, 0.25), 3, 'X')
                     @ Matrix.Rotation(rnd.uniform(-0.3, 0.3), 3, 'Y'))
                o.matrix_world = Matrix.Translation(p + Vector((side * 0.003, -0.002, 0))) @ M.to_4x4() @ Matrix.Scale(sc_, 4)
        # a few leaves sitting up out of the soil
    for k in range(7):
        x = X0 + 0.02 + (X1 - X0 - 0.04) * k / 6
        o = link(bpy.data.objects.new('dk_ivy_leaf', leaf))
        M = Matrix.Rotation(rnd.uniform(-0.6, 0.6), 3, 'Y') @ Matrix.Rotation(math.pi / 2 - rnd.uniform(0.4, 0.9), 3, 'X')
        o.matrix_world = Matrix.Translation(Vector((x, (YW + YF) / 2 + rnd.uniform(-0.01, 0.01), ZT - 0.004))) @ M.to_4x4() @ Matrix.Scale(rnd.uniform(0.8, 1.1), 4)
    print('DRESS ivy planter')
