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


def louvred_shutter(o, colour, hinge_side, pbr_paint, iron):
    """Replace a street shutter (a slab plus louvre bars) by joinery seen up
    close: two stiles and three rails framing angled slats in two panels,
    painted (chipped, over timber), with strap hinges and a holdback.
    `o` is the shutter slab; its bounding box gives size and facing."""
    from kit import box
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector([min(c[i] for c in cs) for i in range(3)]); hi = Vector([max(c[i] for c in cs) for i in range(3)])
    ext = hi - lo; ctr = (lo + hi) / 2
    ax = 0 if ext.x > ext.y else 1           # the shutter's width runs along x or y
    t = Vector((1, 0, 0)) if ax == 0 else Vector((0, 1, 0))
    nrm = Vector((0, -1, 0)) if ax == 0 else Vector((1, 0, 0))   # the faces the street camera sees
    W_, H_, D_ = ext[ax], ext.z, max(ext[1 - ax], 0.012)
    front = ctr  # slats sit in the middle of the depth
    out = []
    st = W_ * 0.16; rail = H_ * 0.07
    def bx(name, along, z, w, h, d, rot=0.0, mat=pbr_paint, off=0.0):
        size = (w, d, h) if ax == 0 else (d, w, h)
        b_ = box(name, front + t * along + Vector((0, 0, z)) + nrm * off, size, mat, bevel=min(0.0025, d * 0.25))
        if rot: b_.rotation_euler = (rot, 0, 0) if ax == 0 else (0, rot, 0)
        out.append(b_); return b_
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
    # strap hinges on the hinge side, a holdback at the bottom
    hs = hinge_side
    for zf in (-0.33, 0.33):
        bx('zs_hinge', hs * (W_ / 2 - W_ * 0.28), zf * H_, W_ * 0.56, H_ * 0.022, 0.004, mat=iron, off=D_ / 2 + 0.002)
        bx('zs_knuckle', hs * (W_ / 2 + 0.003), zf * H_, 0.008, H_ * 0.05, 0.008, mat=iron, off=0.0)
    bx('zs_dog', -hs * (W_ / 2 - st / 2), -H_ * 0.44, 0.006, H_ * 0.05, 0.006, mat=iron, off=D_ / 2 + 0.003)
    return out


def _bbox(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(c[i] for c in cs) for i in range(3)]), Vector([max(c[i] for c in cs) for i in range(3)])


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
    mot.inputs['Scale'].default_value = 40; mot.inputs['Detail'].default_value = 6
    l.new(tc.outputs['Object'], mot.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB'); l.new(mot.outputs['Fac'], ramp.inputs['Fac'])
    e0, e1 = ramp.color_ramp.elements
    e0.position = 0.35; e0.color = (col[0] * 0.7, col[1] * 0.68, col[2] * 0.7, 1)
    e1.position = 0.7; e1.color = (min(1, col[0] * 1.25), min(1, col[1] * 1.3), min(1, col[2] * 1.25), 1)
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
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.0015
    l.new(h.outputs['Value'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.9
    return m


def dress_closeup(sc, kind, region, windows_u=(), shutter_paint=None):
    """Swap in real textures (and rebuilt shutters) for one close-up.
    kind: 'community' (the bakery's brick, stone sills and lintels),
          'design' (the tall house: brick, arches of brick, shutters),
          'shop' (shutters only). region bounds which objects are touched."""
    import boat_kit as BK
    from kit import solid
    if not BK.available(): return
    import window_closeup as WCU
    stone = BK.pbr('dk_stone', 'concrete_floor_worn_001', 0.6, tint=(2.4, 2.25, 2.0))
    iron = solid('dk_iron', (0.05, 0.05, 0.055), 0.45, metal=0.8)
    objs = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
    base = lambda o: o.name.split('.')[0]
    if kind == 'community':
        swap_material([o for o in objs if base(o) == 'D'], BK.pbr('dk_brick_bakery', 'medieval_red_brick', 0.9, tint=(1.45, 1.22, 0.98)))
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
        swap_material([o for o in objs if base(o) == 'A'], BK.pbr('dk_brick_tall', 'medieval_red_brick', 0.9, tint=(0.95, 0.82, 0.78)))
        swap_material([o for o in objs if base(o) in ('sill', 'string', 'lintel') and _inside(o, region)], stone)
        # the arch bricks: each one cut from clay of a slightly different firing
        R_ = random.Random(5)
        clays = [clay('dk_clay_%d' % k, t, k) for k, t in
                 enumerate(((0.46, 0.2, 0.13), (0.4, 0.17, 0.11), (0.52, 0.25, 0.16), (0.36, 0.16, 0.11)))]
        for o in objs:
            if base(o) == 'voussoir' and _inside(o, region):
                swap_material([o], R_.choice(clays))
                if not any(md.type == 'BEVEL' for md in o.modifiers):
                    md = o.modifiers.new('chip', 'BEVEL'); md.width = 0.004; md.segments = 2
    if kind == 'swarm':
        # the blue house: old lime plaster in the wall's own colour, stone sill and lintel
        walls = [o for o in objs if base(o) == 'C']
        if walls:
            col = _base_colour(walls[0].active_material, (0.55, 0.45, 0.33))
            mean = (0.616, 0.48, 0.338)      # the render texture's average (linear)
            tint = tuple(round(min(4.0, col[i] / mean[i]), 3) for i in range(3))
            swap_material(walls, BK.pbr('dk_plaster_blue', 'concrete_wall_003', 1.2, tint=tint))
        swap_material([o for o in objs if base(o) in ('sill', 'lintel', 'string', 'coping') and _inside(o, region)], stone)
    if kind in ('design', 'shop', 'swarm'):
        shutters = [o for o in objs if base(o) == 'shutter' and _inside(o, region)]
        louvres = [o for o in objs if base(o) == 'louvre']
        for o in shutters:
            lo, hi = _bbox(o); c = (lo + hi) / 2
            ax = 0 if (hi - lo).x > (hi - lo).y else 1
            along = c.x if ax == 0 else c.y
            wu = min(windows_u, key=lambda u: abs(u - along)) if windows_u else along
            hinge = 1 if wu > along else -1
            col = shutter_paint or _base_colour(o.active_material)
            paint = WCU.painted_wood('dk_shutter_%.2f%.2f%.2f' % col, col)
            louvred_shutter(o, col, hinge, paint, iron)
            o.hide_render = True
            for lv in louvres:
                llo, lhi = _bbox(lv); lc = (llo + lhi) / 2
                if lo.x - 0.01 < lc.x < hi.x + 0.01 and lo.y - 0.01 < lc.y < hi.y + 0.01 and lo.z - 0.01 < lc.z < hi.z + 0.01:
                    lv.hide_render = True
    print('DRESSED', kind)
