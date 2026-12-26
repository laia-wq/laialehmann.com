"""The flat roof of house B: one person's allotment.

Everything up here was carried up the stairs or found: a glasshouse knocked
together from old window sashes that don't match (painted whatever colour
they came in), vegetable beds made of crate boards, a rain barrel under the
glasshouse gutter, a chair from somebody's front room and a fruit crate for a
table. A string of bulbs on two poles ties it together. It is poor and plain,
but looked after: warm light in the glass, tea on the crate, a book left open.
"""
import math, random
import bpy
from mathutils import Euler, Vector, Matrix
from kit import solid, varied, wood, box, cyl, sphere, link
from canal_extras import limb

RG = random.Random(11)
UP = Vector((0, 0, 1))


# ---------------------------------------------------------------- materials
MATS = {}


def _mats():
    M = MATS
    M['timber'] = wood('rg_timber', (0.34, 0.25, 0.17), 7, axis='Z')
    M['plank'] = wood('rg_plank', (0.4, 0.3, 0.2), 7)
    M['crate'] = wood('rg_crate', (0.55, 0.43, 0.3), 9)
    M['grey_wood'] = varied('rg_greywood', (0.36, 0.33, 0.29), 0.12, 0.85)
    M['brick'] = varied('rg_brick', (0.42, 0.2, 0.13), 0.18, 0.9, bump=0.3)
    M['zinc'] = solid('rg_zinc', (0.5, 0.52, 0.53), 0.45, metal=0.8)
    M['iron'] = solid('rg_iron', (0.06, 0.06, 0.06), 0.5, metal=0.6)
    M['soil'] = varied('rg_soil', (0.12, 0.08, 0.05), 0.15, 0.95)
    M['terracotta'] = varied('rg_terracotta', (0.55, 0.26, 0.15), 0.12, 0.8)
    M['leaf'] = varied('rg_leaf', (0.18, 0.32, 0.1), 0.2, 0.7)
    M['leaf_lt'] = varied('rg_leaf_lt', (0.36, 0.52, 0.18), 0.15, 0.7)
    M['leaf_dk'] = varied('rg_leaf_dk', (0.1, 0.2, 0.07), 0.15, 0.7)
    M['bamboo'] = solid('rg_bamboo', (0.62, 0.52, 0.32), 0.6)
    M['twine'] = solid('rg_twine', (0.62, 0.52, 0.36), 0.9)
    M['red'] = solid('rg_tomato', (0.75, 0.1, 0.06), 0.35)
    M['white'] = solid('rg_bloom', (0.92, 0.9, 0.82), 0.6)
    M['geranium'] = solid('rg_geranium', (0.85, 0.12, 0.14), 0.6)
    g = bpy.data.materials.new('rg_glass'); g.use_nodes = True
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.62, 0.68, 0.6, 1); b.inputs['Transmission Weight'].default_value = 0.8
    b.inputs['Roughness'].default_value = 0.5; b.inputs['IOR'].default_value = 1.3   # old glass, grimy and greenish, not shiny
    b.inputs['Specular IOR Level'].default_value = 0.2
    M['glass'] = g
    pt = bpy.data.materials.new('rg_poly'); pt.use_nodes = True
    b = pt.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.78, 0.76, 0.68, 1); b.inputs['Transmission Weight'].default_value = 0.5
    b.inputs['Roughness'].default_value = 0.8; b.inputs['Specular IOR Level'].default_value = 0.1   # cloudy plastic sheet, taped in
    M['poly'] = pt
    M['ply'] = varied('rg_ply', (0.5, 0.4, 0.28), 0.12, 0.9)
    M['bulb'] = solid('rg_bulb', (1.0, 0.62, 0.3), 0.3, emit=(1.0, 0.45, 0.14), strength=6)   # old filament bulbs: amber, not white
    M['bulb_in'] = solid('rg_bulb_in', (1.0, 0.82, 0.55), 0.3, emit=(1.0, 0.7, 0.38), strength=40)
    # salvaged sashes keep the paint they came with
    M['sash'] = [varied('rg_sash_cream', (0.8, 0.76, 0.64), 0.08, 0.7), varied('rg_sash_sage', (0.4, 0.48, 0.38), 0.1, 0.75),
                 varied('rg_sash_blue', (0.45, 0.56, 0.62), 0.1, 0.75), varied('rg_sash_rust', (0.5, 0.25, 0.17), 0.1, 0.8),
                 varied('rg_sash_white', (0.86, 0.85, 0.8), 0.06, 0.7)]
    return M


def _place(M, name, local, size, mat, bev=0.002):
    """A box given in a local frame M (4x4)."""
    o = box(name, M @ Vector(local), size, mat, bevel=bev)
    o.rotation_euler = M.to_3x3().to_euler()
    return o


def _tri(name, pts, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in pts], [], [(0, 1, 2)]); me.update()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(mat)
    return o


def sash(M, w, h, cols, rows, frame, glass, bar=0.022):
    """An old window sash in the local x-z plane of M (centred), y is its thickness."""
    # pane by pane: mostly glass, here and there a pane of cloudy plastic or a bit of plywood
    iw, ih = (w - bar) / cols, (h - bar) / rows
    for i in range(cols):
        for j in range(rows):
            r = RG.random()
            mat = glass if r < 0.74 else (MATS['poly'] if r < 0.9 else MATS['ply'])
            _place(M, 'rg_glass' if mat is glass else 'rg_patch', (-(w - bar) / 2 + iw * (i + 0.5), 0.002 if mat is MATS['ply'] else 0, -(h - bar) / 2 + ih * (j + 0.5)),
                   (iw, 0.004 if mat is not MATS['ply'] else 0.008, ih), mat, 0)
    for sg in (-1, 1):
        _place(M, 'rg_sash', (sg * (w / 2 - bar / 2), 0, 0), (bar, 0.022, h), frame)
        _place(M, 'rg_sash', (0, 0, sg * (h / 2 - bar / 2)), (w, 0.022, bar * (1.3 if sg < 0 else 1)), frame)
    for i in range(1, cols):
        _place(M, 'rg_muntin', (-w / 2 + w * i / cols, 0, 0), (0.009, 0.014, h - bar), frame, 0.001)
    for j in range(1, rows):
        _place(M, 'rg_muntin', (0, 0, -h / 2 + h * j / rows), (w - bar, 0.014, 0.009), frame, 0.001)


def frame_at(origin, x_axis, z_axis):
    x = Vector(x_axis).normalized(); z = Vector(z_axis).normalized(); y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = Vector(origin)
    return m


def catenary(a, b, sag, n):
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t))) for t in [k / n for k in range(n + 1)]]


def bulb_string(a, b, sag, M, spacing=0.17, lights_every=3):
    pts = catenary(a, b, sag, 24)
    for p, q in zip(pts, pts[1:]): limb(p, q, 0.0035, M['iron'])
    L = (Vector(b) - Vector(a)).length; n = max(2, int(L / spacing))
    for k in range(1, n):
        t = k / n; p = Vector(a).lerp(Vector(b), t) + Vector((0, 0, -sag * 4 * t * (1 - t)))
        cyl('rg_socket', p - Vector((0, 0, 0.012)), 0.007, 0.016, M['iron'], verts=8)
        sphere('rg_bulb', p - Vector((0, 0, 0.032)), 0.014, M['bulb'], 10, (1, 1, 1.2))
        if k % lights_every == 0:
            Lt = bpy.data.lights.new('rg_string', 'POINT'); Lt.energy = 0.9; Lt.color = (1.0, 0.68, 0.36); Lt.shadow_soft_size = 0.02
            link(bpy.data.objects.new('rg_string', Lt)).location = p - Vector((0, 0, 0.032))


def leaf_cluster(c, r, n, mats, flat=0.6):
    for _ in range(n):
        d = Vector((RG.uniform(-1, 1), RG.uniform(-1, 1), RG.uniform(-0.3, 0.7))).normalized() * r * RG.uniform(0.2, 1.0)
        sphere('rg_leaf', c + d, r * RG.uniform(0.35, 0.55), RG.choice(mats), 8, (1, 1, flat))


def clay_pot(p, r, h, M):
    p = Vector(p)
    cyl('rg_pot', p + Vector((0, 0, h / 2)), r, h, M['terracotta'], verts=16, r2=r * 0.78)
    cyl('rg_pot_rim', p + Vector((0, 0, h - 0.008)), r * 1.08, 0.016, M['terracotta'], verts=16)
    cyl('rg_pot_soil', p + Vector((0, 0, h - 0.012)), r * 0.95, 0.004, M['soil'], verts=16)
    return p + Vector((0, 0, h))


# ---------------------------------------------------------------- the pieces
def glasshouse(C, F, M):
    """Old sashes on a timber frame: three across the front (the middle one is
    the door, left ajar), three behind, one each end with a glass gable, and a
    pitched roof of sashes with one propped open to let the heat out."""
    L, D = 1.0, 0.52
    x0, x1, yf, yb = C.x - L / 2, C.x + L / 2, C.y - D / 2, C.y + D / 2
    z0 = F + 0.07; ze = F + 0.57; zr = F + 0.84
    # a low wall of old bricks to stand it on
    for (cx, cy, sx, sy) in ((C.x, yf, L, 0.06), (C.x, yb, L, 0.06), (x0, C.y, 0.06, D), (x1, C.y, 0.06, D)):
        box('rg_plinth', (cx, cy, F + 0.035), (sx, sy, 0.07), M['brick'], bevel=0.004)
    sashes = M['sash']
    picks = [0, 1, 0, 4, 2, 0, 1, 3, 0, 4, 1, 0]
    grids = [(2, 2), (2, 3), (3, 2), (2, 2), (1, 2), (2, 2), (3, 3), (2, 2), (2, 2), (2, 3), (2, 2), (3, 2)]
    k = 0
    wh = ze - z0 - 0.02
    # front: left, door (ajar), right
    for i, ax in enumerate((-1, 0, 1)):
        w = L / 3 - 0.012
        cx = C.x + ax * L / 3
        if ax == 0:
            hinge = Vector((cx - w / 2, yf - 0.012, z0 + wh / 2 + 0.01))
            a = -0.62
            m = frame_at(hinge, (math.cos(a), math.sin(a), 0), UP) @ Matrix.Translation((w / 2, 0, 0))
            sash(m, w, wh, 2, 3, sashes[picks[k]], M['glass'])
            _place(m, 'rg_knob', (w / 2 - 0.035, -0.016, -0.02), (0.012, 0.012, 0.012), M['zinc'], 0.003)
            # a tea towel over the top of the door
            _place(m, 'rg_towel', (-0.02, 0.0, wh / 2 - 0.04), (0.1, 0.03, 0.1), varied('rg_towel', (0.72, 0.22, 0.18), 0.05, 0.9), 0.006)
            _place(m, 'rg_towel_stripe', (-0.02, -0.016, wh / 2 - 0.06), (0.101, 0.002, 0.012), solid('rg_towel_w', (0.88, 0.84, 0.74), 0.9), 0)
        else:
            m = frame_at((cx, yf - 0.012, z0 + wh / 2 + 0.01), (1, 0, 0), UP)
            sash(m, w, wh, *grids[k], sashes[picks[k]], M['glass'])
        k += 1
    for ax in (-1, 0, 1):
        m = frame_at((C.x + ax * L / 3, yb + 0.012, z0 + wh / 2 + 0.01), (1, 0, 0), UP)
        sash(m, L / 3 - 0.012, wh, *grids[k], sashes[picks[k]], M['glass']); k += 1
    for sx, xx in ((-1, x0), (1, x1)):
        m = frame_at((xx + sx * 0.012, C.y, z0 + wh / 2 + 0.01), (0, 1, 0), UP)
        sash(m, D - 0.03, wh, *grids[k], sashes[picks[k]], M['glass']); k += 1
        # the glass gable above, its edges in timber
        g0, g1, gt = Vector((xx + sx * 0.012, yf, ze)), Vector((xx + sx * 0.012, yb, ze)), Vector((xx + sx * 0.012, C.y, zr))
        _tri('rg_gable', (g0, g1, gt), M['glass'])
        for p, q in ((g0, gt), (g1, gt), (g0, g1)): limb(p, q, 0.012, M['timber'])
    # the frame: corner posts, eaves, ridge, a middle rafter pair
    for xx in (x0, x1):
        for yy in (yf, yb):
            box('rg_post', (xx, yy, (z0 + ze) / 2), (0.035, 0.035, ze - z0), M['timber'], bevel=0.003)
    for yy in (yf, yb):
        box('rg_eave', (C.x, yy, ze), (L + 0.04, 0.04, 0.035), M['timber'], bevel=0.003)
    box('rg_ridge', (C.x, C.y, zr), (L + 0.08, 0.035, 0.04), M['timber'], bevel=0.003)
    for xx in (C.x - L / 6, C.x + L / 6):
        for yy in (yf, yb):
            limb((xx, yy, ze), (xx, C.y, zr), 0.012, M['timber'])
    # the roof: three sashes a side; the front right one propped open on a stick
    sl = math.hypot(D / 2, zr - ze) + 0.02
    for side, ye in ((-1, yf), (1, yb)):
        d = Vector((0, -side * D / 2, zr - ze)).normalized()
        for i, ax in enumerate((-1, 0, 1)):
            base = Vector((C.x + ax * L / 3, ye, ze)) + d * (sl / 2 - 0.01)
            m = frame_at(base, (1, 0, 0), d)
            nrm = Vector((m[0][1], m[1][1], m[2][1]))
            m = Matrix.Translation(-nrm * 0.02 * (1 if side < 0 else -1)) @ m
            if side < 0 and ax == 1:
                m = m @ Matrix.Translation((0, 0, sl / 2)) @ Matrix.Rotation(-0.42, 4, 'X') @ Matrix.Translation((0, 0, -sl / 2))
                low = m @ Vector((0, 0, -sl / 2 + 0.03))
                limb(low, Vector((low.x, low.y + 0.03, ze + 0.02)), 0.006, M['timber'])
            sash(m, L / 3 - 0.012, sl, *grids[k % len(grids)], sashes[picks[k % len(picks)]], M['glass']); k += 1
    # a zinc gutter along the front eave, down to the rain barrel
    box('rg_gutter', (C.x + 0.02, yf - 0.045, ze - 0.02), (L + 0.06, 0.035, 0.025), M['zinc'], bevel=0.004)
    limb((x1 + 0.04, yf - 0.045, ze - 0.02), (x1 + 0.1, yf - 0.08, ze - 0.1), 0.012, M['zinc'])
    limb((x1 + 0.1, yf - 0.08, ze - 0.1), (x1 + 0.1, yf - 0.08, F + 0.38), 0.012, M['zinc'])
    # inside: a shelf of seed trays and geraniums, a tomato up a string, one bulb
    box('rg_shelf', (C.x, yb - 0.08, F + 0.33), (L - 0.1, 0.12, 0.02), M['plank'], bevel=0.003)
    for xx in (x0 + 0.1, x1 - 0.1):
        box('rg_shelf_leg', (xx, yb - 0.08, F + 0.2), (0.025, 0.1, 0.26), M['plank'], bevel=0.002)
    for i, xx in enumerate((C.x - 0.3, C.x - 0.08)):
        box('rg_tray', (xx, yb - 0.08, F + 0.355), (0.18, 0.1, 0.025), solid('rg_tray', (0.12, 0.12, 0.11), 0.6), bevel=0.002)
        for a in range(5):
            for b in range(3):
                p = Vector((xx - 0.07 + a * 0.035, yb - 0.11 + b * 0.03, F + 0.375))
                sphere('rg_seedling', p, 0.009, M['leaf_lt'], 6, (1, 1, 0.6))
    for xx in (C.x + 0.17, C.x + 0.33):
        top = clay_pot((xx, yb - 0.08, F + 0.34), 0.04, 0.06, M)
        leaf_cluster(top + Vector((0, 0, 0.04)), 0.05, 9, [M['leaf'], M['leaf_dk']])
        for _ in range(5):
            sphere('rg_geranium', top + Vector((RG.uniform(-0.03, 0.03), RG.uniform(-0.03, 0.03), RG.uniform(0.07, 0.1))), 0.014, M['geranium'], 8)
    tp = clay_pot((x1 - 0.14, C.y - 0.06, F + 0.07), 0.07, 0.11, M)
    prev = tp
    for j in range(1, 9):
        q = tp + Vector((0.025 * math.sin(j * 1.3), 0.02 * math.cos(j * 1.1), j * 0.072))
        limb(prev, q, 0.006, M['leaf_dk']); prev = q
        leaf_cluster(q + Vector((0, 0, 0.01)), 0.04, 3, [M['leaf'], M['leaf_dk']])
        if j in (3, 4, 6):
            sphere('rg_tomato', q + Vector((0.03, -0.02, -0.02)), 0.018, M['red'], 10)
            sphere('rg_tomato', q + Vector((0.01, -0.035, -0.04)), 0.015, M['red'], 10)
    limb(tp, Vector((tp.x, tp.y, zr - 0.02)), 0.0015, M['twine'])
    bulb = Vector((C.x - 0.05, C.y, F + 0.6))
    limb(Vector((bulb.x, bulb.y, zr - 0.02)), bulb + Vector((0, 0, 0.03)), 0.003, M['iron'])
    cyl('rg_shade', bulb + Vector((0, 0, 0.035)), 0.05, 0.035, solid('rg_enamel', (0.24, 0.34, 0.28), 0.4), verts=16, r2=0.012)
    sphere('rg_bulb_in', bulb, 0.02, M['bulb_in'], 12, (1, 1, 1.2))
    Lt = bpy.data.lights.new('rg_glasshouse', 'POINT'); Lt.energy = 9; Lt.color = (1.0, 0.66, 0.34); Lt.shadow_soft_size = 0.03
    link(bpy.data.objects.new('rg_glasshouse', Lt)).location = bulb - Vector((0, 0, 0.01))
    return Vector((C.x + 0.25, C.y, zr + 0.02)), Vector((x0 - 0.04, C.y, zr)), Vector((x1 + 0.04, C.y, zr))


def rain_barrel(p, F0, M):
    """Stood on two bricks so a can fits under its tap."""
    p = Vector((p[0], p[1], 0)); F = F0 + 0.1
    for sx in (-1, 1):
        box('rg_barrel_brick', p + Vector((sx * 0.05, 0, F0 + 0.05)), (0.07, 0.2, 0.1), M['brick'], bevel=0.004)
    for k in range(14):
        a = k / 14 * 2 * math.pi
        b_ = box('rg_stave', p + Vector((math.cos(a) * 0.097, math.sin(a) * 0.097, F + 0.13)), (0.044, 0.014, 0.26), M['grey_wood'], bevel=0.002)
        b_.rotation_euler = (0, 0, a + math.pi / 2)
    cyl('rg_barrel_in', p + Vector((0, 0, F + 0.12)), 0.092, 0.24, M['grey_wood'], verts=20)
    cyl('rg_water', p + Vector((0, 0, F + 0.235)), 0.088, 0.004, solid('rg_water', (0.03, 0.04, 0.04), 0.04), verts=20)
    for z in (0.05, 0.21):
        cyl('rg_hoop', p + Vector((0, 0, F + z)), 0.106, 0.016, M['iron'], verts=24)
    # a wooden lid pushed half off, a brass tap low down, the can waiting under it
    lid = cyl('rg_lid', p + Vector((0.05, 0.04, F + 0.265)), 0.1, 0.014, M['plank'], verts=24)
    lid.rotation_euler = (0.05, -0.04, 0)
    box('rg_lid_handle', p + Vector((0.05, 0.04, F + 0.283)), (0.07, 0.015, 0.015), M['plank'], bevel=0.003)
    brass = solid('rg_brass', (0.7, 0.5, 0.22), 0.35, metal=0.9)
    d = Vector((-0.75, -0.66, 0)).normalized()
    t0 = p + d * 0.1 + Vector((0, 0, F + 0.07))
    limb(t0, t0 + d * 0.035, 0.007, brass)
    limb(t0 + d * 0.035, t0 + d * 0.04 - Vector((0, 0, 0.02)), 0.006, brass)
    box('rg_tap_handle', t0 + d * 0.02 + Vector((0, 0, 0.016)), (0.03, 0.006, 0.006), brass, bevel=0.002)
    sphere('rg_drip', t0 + d * 0.04 - Vector((0, 0, 0.034)), 0.004, solid('rg_drip', (0.5, 0.55, 0.6), 0.05), 6, (1, 1, 1.4))
    watering_can(p + d * 0.17, F0, M, yaw=math.atan2(d.y, d.x) + 2.2)

def watering_can(p, F, M, yaw=0.6):
    p = Vector((p[0], p[1], 0)); R = Matrix.Rotation(yaw, 3, 'Z')
    can = solid('rg_can', (0.3, 0.4, 0.36), 0.45, metal=0.5)
    cyl('rg_can_body', p + Vector((0, 0, F + 0.05)), 0.045, 0.1, can, verts=16)
    s0 = p + R @ Vector((0.04, 0, 0.02)) + Vector((0, 0, F)); s1 = p + R @ Vector((0.15, 0, 0.13)) + Vector((0, 0, F))
    limb(s0, s1, 0.008, can)
    cyl('rg_can_rose', s1, 0.016, 0.012, can, verts=12).rotation_euler = (R @ Vector((1, 0, 0.8))).to_track_quat('Z', 'Y').to_euler()
    hs = [p + R @ Vector((-0.04 + 0.08 * t, 0, 0.1 + 0.05 * math.sin(math.pi * t))) + Vector((0, 0, F)) for t in [q / 6 for q in range(7)]]
    for a, b in zip(hs, hs[1:]): limb(a, b, 0.005, can)


def crate_bed(x0, x1, y0, y1, F, h, M):
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    for j in range(2):
        z = F + h * (0.25 + 0.5 * j)
        for sg in (-1, 1):
            box('rg_board', (cx, cy + sg * (d / 2 - 0.01), z), (w, 0.02, h / 2 - 0.008), M['crate'], bevel=0.002)
            box('rg_board', (cx + sg * (w / 2 - 0.01), cy, z), (0.02, d - 0.04, h / 2 - 0.008), M['crate'], bevel=0.002)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box('rg_corner', (cx + sx * (w / 2 - 0.022), cy + sy * (d / 2 - 0.022), F + h / 2), (0.025, 0.025, h), M['plank'], bevel=0.002)
    box('rg_bed_soil', (cx, cy, F + h - 0.02), (w - 0.04, d - 0.04, 0.02), M['soil'], bevel=0)
    return F + h - 0.01


def lettuce(p, r, M):
    p = Vector(p)
    for k in range(7):
        a = k / 7 * 2 * math.pi + RG.uniform(-0.2, 0.2)
        sphere('rg_lettuce', p + Vector((math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, r * 0.25)), r * 0.55, M['leaf_lt'], 8, (1, 1, 0.5)).rotation_euler = (0.4 * math.cos(a), 0.4 * math.sin(a), 0)
    sphere('rg_lettuce_heart', p + Vector((0, 0, r * 0.35)), r * 0.4, varied('rg_heart', (0.52, 0.66, 0.26), 0.1, 0.6), 8, (1, 1, 0.8))


def bean_teepee(c, F, M):
    c = Vector((c[0], c[1], 0))
    cyl('rg_tub', c + Vector((0, 0, F + 0.07)), 0.16, 0.14, M['zinc'], verts=24, r2=0.13)
    cyl('rg_tub_soil', c + Vector((0, 0, F + 0.135)), 0.15, 0.004, M['soil'], verts=24)
    apex = c + Vector((0, 0, F + 0.66))
    for k in range(4):
        a = k / 4 * 2 * math.pi + 0.4
        b = c + Vector((math.cos(a) * 0.12, math.sin(a) * 0.12, F + 0.13))
        limb(b, apex + Vector((math.cos(a) * 0.01, math.sin(a) * 0.01, 0.04)), 0.006, M['bamboo'])
        for j in range(12):
            t = (j + 0.5) / 12
            q = b.lerp(apex, t * 0.95) + Vector((math.cos(a + j * 1.7) * 0.012, math.sin(a + j * 1.7) * 0.012, 0))
            sphere('rg_bean_leaf', q, RG.uniform(0.016, 0.024), RG.choice([M['leaf'], M['leaf_dk'], M['leaf']]), 6, (1, 1, 0.5))
            if j % 4 == 2: sphere('rg_bean_flower', q + Vector((0.012, -0.01, 0)), 0.008, M['white'], 6)
            if j % 5 == 3: limb(q, q + Vector((0, -0.005, -0.05)), 0.003, varied('rg_bean', (0.28, 0.42, 0.14), 0.05, 0.6))
    for k in range(3):   # twine tying the canes at the top
        cyl('rg_tie', apex - Vector((0, 0, 0.01 + k * 0.008)), 0.014, 0.004, M['twine'], verts=10)


def tin_can(p, F, col, M):
    p = Vector((p[0], p[1], 0))
    cyl('rg_tin', p + Vector((0, 0, F + 0.035)), 0.034, 0.07, M['zinc'], verts=14)
    cyl('rg_label', p + Vector((0, 0, F + 0.033)), 0.0345, 0.04, varied('rg_label%.2f' % col[0], col, 0.05, 0.6), verts=14)
    cyl('rg_tin_soil', p + Vector((0, 0, F + 0.066)), 0.031, 0.004, M['soil'], verts=14)
    leaf_cluster(p + Vector((0, 0, F + 0.09)), 0.035, 7, [M['leaf'], M['leaf_lt'], M['leaf_dk']], 0.8)


def armchair(p, F, yaw, M):
    """A white plastic garden chair gone grey, a flat cushion, the knitted
    blanket over its back, a paperback left on the seat."""
    O = Vector((p[0], p[1], F)); m = Matrix.Translation(O) @ Matrix.Rotation(yaw, 4, 'Z')
    plastic = varied('rg_plastic', (0.72, 0.71, 0.66), 0.08, 0.55)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = m @ Vector((sx * 0.15, sy * 0.15, 0.0)); b = m @ Vector((sx * 0.13, sy * 0.12, 0.2))
            limb(a, b, 0.016, plastic)
    _place(m, 'rg_chair_seat', (0, 0, 0.205), (0.32, 0.31, 0.022), plastic, 0.008)
    back = m @ Matrix.Translation((0, 0.15, 0.36)) @ Matrix.Rotation(-0.22, 4, 'X')
    _place(back, 'rg_chair_back', (0, 0, 0), (0.32, 0.018, 0.28), plastic, 0.008)
    for k in range(4):   # the slots moulded in the back
        _place(back, 'rg_chair_slot', (-0.09 + k * 0.06, -0.01, 0.02), (0.02, 0.002, 0.16), solid('rg_slot', (0.12, 0.12, 0.11), 0.8), 0)
    for sx in (-1, 1):
        a = m @ Vector((sx * 0.16, -0.14, 0.215)); b = m @ Vector((sx * 0.16, 0.13, 0.3))
        limb(a, b, 0.012, plastic)
        limb(m @ Vector((sx * 0.16, -0.14, 0.215)), m @ Vector((sx * 0.16, -0.12, 0.3)), 0.01, plastic)
    _place(m, 'rg_cushion', (0, -0.01, 0.228), (0.27, 0.27, 0.025), varied('rg_cushion', (0.36, 0.42, 0.5), 0.08, 0.95), 0.01)
    knit = varied('rg_knit', (0.62, 0.2, 0.15), 0.06, 0.95)
    _place(back, 'rg_blanket', (0.03, -0.02, 0.1), (0.24, 0.02, 0.14), knit, 0.008)
    _place(back, 'rg_blanket', (0.03, -0.03, -0.02), (0.22, 0.015, 0.1), knit, 0.006)
    _place(back, 'rg_blanket_stripe', (0.03, -0.031, 0.06), (0.241, 0.002, 0.014), solid('rg_knit_w', (0.88, 0.83, 0.7), 0.95), 0)
    _place(m, 'rg_book', (-0.06, -0.06, 0.248), (0.07, 0.1, 0.018), solid('rg_book', (0.6, 0.5, 0.3), 0.8), 0.003)


def crate_table(p, F, yaw, M):
    O = Vector((p[0], p[1], F)); m = Matrix.Translation(O) @ Matrix.Rotation(yaw, 4, 'Z')
    w, d, h = 0.32, 0.22, 0.2
    for j in range(3):
        _place(m, 'rg_crate_top', (0, -d / 2 + d * (j + 0.5) / 3, h - 0.006), (w, d / 3 - 0.01, 0.012), M['crate'], 0.002)
    for sg in (-1, 1):
        for j in range(2):
            _place(m, 'rg_crate_side', (0, sg * (d / 2 - 0.006), 0.04 + j * 0.08), (w, 0.012, 0.05), M['crate'], 0.002)
        _place(m, 'rg_crate_end', (sg * (w / 2 - 0.008), 0, h / 2 - 0.006), (0.016, d, h - 0.012), M['crate'], 0.002)
    # stencilled grower's mark on the end
    _place(m, 'rg_stencil', (-w / 2 - 0.0005, 0, 0.11), (0.001, 0.1, 0.04), solid('rg_stencil', (0.26, 0.15, 0.1), 0.9), 0)
    top = h
    cloth = solid('rg_cloth', (0.86, 0.82, 0.72), 0.9)
    _place(m, 'rg_cloth', (0.02, 0.0, top + 0.002), (0.2, 0.18, 0.003), cloth, 0)
    # a dented thermos, two chipped enamel mugs, a candle in a jam jar
    th = m @ Vector((-0.07, 0.03, top))
    cyl('rg_thermos', th + Vector((0, 0, 0.055)), 0.026, 0.11, solid('rg_thermos', (0.25, 0.38, 0.3), 0.5, metal=0.3), verts=14)
    cyl('rg_thermos_cup', th + Vector((0, 0, 0.122)), 0.028, 0.024, solid('rg_thermos_cap', (0.15, 0.15, 0.15), 0.6), verts=14)
    enamel = solid('rg_mug', (0.88, 0.87, 0.82), 0.35)
    for (cx, cy) in ((0.06, -0.04), (0.09, 0.05)):
        c = m @ Vector((cx, cy, top))
        cyl('rg_mug', c + Vector((0, 0, 0.02)), 0.018, 0.04, enamel, verts=14)
        cyl('rg_mug_rim', c + Vector((0, 0, 0.039)), 0.0185, 0.004, solid('rg_mug_rim', (0.15, 0.25, 0.45), 0.4), verts=14)
        cyl('rg_tea', c + Vector((0, 0, 0.036)), 0.016, 0.002, solid('rg_tea', (0.3, 0.14, 0.05), 0.1), verts=14)
        limb(c + Vector((0.018, 0, 0.03)), c + Vector((0.028, 0, 0.02)), 0.003, enamel)
        sphere('rg_chip', c + Vector((-0.012, -0.013, 0.025)), 0.004, solid('rg_chip', (0.05, 0.05, 0.05), 0.6), 6, (1, 0.4, 1))
    j = m @ Vector((-0.01, -0.06, top))
    cyl('rg_jar', j + Vector((0, 0, 0.026)), 0.02, 0.05, bpy.data.materials.get('lamp_clear') or solid('rg_jar', (0.9, 0.9, 0.85), 0.1), verts=14)
    cyl('rg_wax', j + Vector((0, 0, 0.012)), 0.013, 0.022, solid('rg_wax', (0.9, 0.85, 0.75), 0.6), verts=10)
    sphere('rg_flame', j + Vector((0, 0, 0.032)), 0.005, solid('rg_flame', (1, 0.8, 0.4), 0.3, emit=(1.0, 0.68, 0.28), strength=60), 8, (1, 1, 2))
    Lt = bpy.data.lights.new('rg_candle', 'POINT'); Lt.energy = 1.6; Lt.color = (1.0, 0.6, 0.26); Lt.shadow_soft_size = 0.02
    link(bpy.data.objects.new('rg_candle', Lt)).location = j + Vector((0, 0, 0.034))


def rug(c, F, w, d, yaw, M):
    m = Matrix.Translation(Vector((c[0], c[1], F + 0.003))) @ Matrix.Rotation(yaw, 4, 'Z')
    cols = [(0.55, 0.22, 0.15), (0.8, 0.72, 0.56), (0.3, 0.36, 0.44), (0.8, 0.72, 0.56), (0.55, 0.22, 0.15), (0.62, 0.48, 0.24), (0.55, 0.22, 0.15)]
    n = len(cols)
    for i, col in enumerate(cols):
        _place(m, 'rg_rug', (-w / 2 + w * (i + 0.5) / n, 0, 0), (w / n, d, 0.006), varied('rg_rug%d' % i, col, 0.05, 0.95), 0)
    for sg in (-1, 1):
        for k in range(9):
            a = m @ Vector((sg * w / 2, -d / 2 + d * (k + 0.5) / 9, 0.002)); b = m @ Vector((sg * (w / 2 + 0.025), -d / 2 + d * (k + 0.5) / 9, 0.001))
            limb(a, b, 0.0025, solid('rg_fringe', (0.82, 0.76, 0.62), 0.9))


def stool(p, F, M):
    p = Vector((p[0], p[1], 0))
    cyl('rg_stool', p + Vector((0, 0, F + 0.2)), 0.08, 0.03, M['plank'], verts=18, bevel=0.005)
    for k in range(3):
        a = k / 3 * 2 * math.pi
        limb(p + Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, F + 0.19)), p + Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, F)), 0.01, M['plank'])
    # yesterday's paper, folded
    box('rg_paper', p + Vector((0.01, 0, F + 0.22)), (0.09, 0.12, 0.008), solid('rg_paper', (0.8, 0.77, 0.68), 0.9), bevel=0.001).rotation_euler = (0, 0, 0.3)



def bathtub_planter(c, F, M):
    """An old enamel bath on its feet, chipped, full of earth and nasturtiums
    spilling over the rim."""
    c = Vector((c[0], c[1], 0)); L, W, H = 0.52, 0.25, 0.17
    enamel = varied('rg_enamel_bath', (0.84, 0.84, 0.8), 0.04, 0.25)
    outside = varied('rg_bath_out', (0.36, 0.44, 0.4), 0.06, 0.6)
    z0 = F + 0.05
    for sg in (-1, 1):
        box('rg_bath_side', c + Vector((0, sg * (W / 2 - 0.012), z0 + H / 2)), (L - 0.04, 0.024, H), outside, bevel=0.01)
        box('rg_bath_end', c + Vector((sg * (L / 2 - 0.03), 0, z0 + H / 2)), (0.06, W, H), outside, bevel=0.02)
    box('rg_bath_bottom', c + Vector((0, 0, z0 + 0.012)), (L - 0.04, W - 0.02, 0.024), outside, bevel=0.005)
    for sg in (-1, 1):   # the rolled rim, white enamel
        limb(c + Vector((-L / 2 + 0.03, sg * (W / 2 - 0.012), z0 + H)), c + Vector((L / 2 - 0.03, sg * (W / 2 - 0.012), z0 + H)), 0.014, enamel)
        limb(c + Vector((sg * (L / 2 - 0.03), -W / 2 + 0.012, z0 + H)), c + Vector((sg * (L / 2 - 0.03), W / 2 - 0.012, z0 + H)), 0.014, enamel)
    sphere('rg_bath_chip', c + Vector((0.12, -W / 2 + 0.001, z0 + H - 0.03)), 0.012, solid('rg_chip', (0.08, 0.08, 0.08), 0.6), 6, (1, 0.2, 0.7))
    for sx in (-1, 1):
        for sy in (-1, 1):   # claw feet
            sphere('rg_bath_foot', c + Vector((sx * (L / 2 - 0.06), sy * (W / 2 - 0.04), F + 0.025)), 0.022, M['iron'], 8, (1, 1, 1.2))
    box('rg_bath_soil', c + Vector((0, 0, z0 + H - 0.025)), (L - 0.07, W - 0.04, 0.01), M['soil'], bevel=0)
    orange = [solid('rg_nast_o', (0.95, 0.45, 0.08), 0.6), solid('rg_nast_y', (0.95, 0.72, 0.15), 0.6), solid('rg_nast_r', (0.8, 0.18, 0.06), 0.6)]
    pad = varied('rg_nast_leaf', (0.3, 0.48, 0.2), 0.12, 0.6)
    for _ in range(26):
        q = c + Vector((RG.uniform(-L / 2 + 0.06, L / 2 - 0.06), RG.uniform(-W / 2 + 0.04, W / 2 - 0.04), z0 + H + RG.uniform(0.0, 0.05)))
        sphere('rg_nast_leaf', q, RG.uniform(0.02, 0.028), pad, 8, (1, 1, 0.3))
    for _ in range(12):
        q = c + Vector((RG.uniform(-L / 2 + 0.06, L / 2 - 0.06), RG.uniform(-W / 2 + 0.04, W / 2 - 0.04), z0 + H + RG.uniform(0.03, 0.07)))
        sphere('rg_nast', q, 0.012, RG.choice(orange), 6, (1, 1, 0.6))
    # trailing over the front rim and down the side
    for k in range(4):
        a = c + Vector((-0.18 + k * 0.12, -W / 2, z0 + H))
        prev = a
        for j in range(1, 5):
            q = a + Vector((0.01 * math.sin(j + k), -0.025 - 0.006 * j, -0.035 * j))
            limb(prev, q, 0.003, M['leaf_dk']); prev = q
            sphere('rg_nast_leaf', q + Vector((0, -0.01, 0)), 0.018, pad, 8, (1, 0.4, 1))
            if j == 2 and k % 2 == 0: sphere('rg_nast', q + Vector((0.012, -0.015, 0.005)), 0.011, orange[k % 3], 6)


def potting_table(c, F, M, yaw=0.1):
    """An old panelled door laid on two trestles: pots, string, gloves."""
    m = Matrix.Translation(Vector((c[0], c[1], F))) @ Matrix.Rotation(yaw, 4, 'Z')
    door = varied('rg_door_paint', (0.32, 0.42, 0.36), 0.12, 0.85)
    h = 0.24
    _place(m, 'rg_door', (0, 0, h), (0.56, 0.26, 0.025), door, 0.004)
    for sx in (-1, 1):   # the door's two sunk panels, and its old knob hole
        _place(m, 'rg_door_panel', (sx * 0.14, 0, h + 0.0135), (0.2, 0.16, 0.002), varied('rg_door_panel', (0.28, 0.36, 0.31), 0.1, 0.85), 0)
    _place(m, 'rg_door_hole', (0.26, -0.09, h + 0.0135), (0.014, 0.014, 0.002), solid('rg_hole', (0.05, 0.04, 0.03), 0.9), 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = m @ Vector((sx * 0.2, sy * 0.1, h - 0.012)); b = m @ Vector((sx * 0.2 + sy * 0.0, sy * 0.13, 0.0))
            limb(a, b, 0.012, M['plank'])
        _place(m, 'rg_trestle', (sx * 0.2, 0, h - 0.03), (0.03, 0.24, 0.03), M['plank'], 0.003)
    t = h + 0.0125
    for (x, y, r) in ((-0.18, 0.04, 0.035), (-0.1, -0.05, 0.03), (0.0, 0.06, 0.028)):
        top = clay_pot(m @ Vector((x, y, t)), r, r * 1.4, M)
        if x > -0.15: leaf_cluster(top + Vector((0, 0, 0.02)), 0.03, 5, [M['leaf'], M['leaf_lt']], 0.7)
    # three empty ones stacked, a ball of twine, gloves, a seed packet
    for k in range(3):
        cyl('rg_pot_stack', m @ Vector((0.12, -0.02, t + 0.025 + k * 0.018)), 0.035, 0.05, M['terracotta'], verts=14, r2=0.027)
    sphere('rg_twine_ball', m @ Vector((0.2, 0.07, t + 0.022)), 0.022, M['twine'], 10)
    glove = varied('rg_glove', (0.52, 0.4, 0.28), 0.06, 0.95)
    _place(m, 'rg_glove', (0.21, -0.07, t + 0.006), (0.07, 0.045, 0.012), glove, 0.006)
    _place(m, 'rg_seeds', (-0.02, -0.08, t + 0.002), (0.04, 0.055, 0.003), solid('rg_seeds', (0.85, 0.6, 0.25), 0.7), 0)


def deck(x0, x1, y0, y1, F, M):
    """Pallet boards laid on the roof under the tea corner."""
    n = int((y1 - y0) / 0.075)
    for k in range(n):
        y = y0 + (k + 0.5) * (y1 - y0) / n
        box('rg_deck', ((x0 + x1) / 2 + RG.uniform(-0.01, 0.01), y, F + 0.012), (x1 - x0 - RG.uniform(0, 0.04), (y1 - y0) / n - 0.01, 0.024),
            varied('rg_deck%d' % (k % 3), [(0.4, 0.33, 0.25), (0.36, 0.3, 0.23), (0.44, 0.36, 0.27)][k % 3], 0.1, 0.85), bevel=0.003)
    return F + 0.024


def stepping_slabs(pts, F):
    m = varied('rg_slab', (0.5, 0.48, 0.44), 0.1, 0.9)
    for (x, y, a) in pts:
        box('rg_slab', (x, y, F + 0.008), (0.15, 0.15, 0.016), m, bevel=0.004).rotation_euler = (0, 0, a)


def broom(base, top, M):
    base, top = Vector(base), Vector(top)
    limb(base + (top - base) * 0.18, top, 0.008, wood('rg_broom', (0.55, 0.4, 0.24), 6))
    d = (top - base).normalized()
    for k in range(14):
        off = Vector((math.cos(k) * 0.03, math.sin(k * 1.7) * 0.02, 0))
        limb(base + off, base + d * 0.13 + off * 0.4, 0.004, solid('rg_bristle', (0.6, 0.5, 0.3), 0.9))

def veg_bed(x0, x1, y0, y1, F, M):
    """The one vegetable bed, made of crate boards and planted properly: a row
    of lettuces, chard with red stems, carrot tops, marigolds at the end to keep
    the flies off, and a painted stick saying what's what."""
    top = crate_bed(x0, x1, y0, y1, F, 0.2, M)
    cx = (x0 + x1) / 2; L = y1 - y0
    for i in range(7):   # lettuces down one side, full and close together
        lettuce((cx - 0.1, y0 + 0.09 + i * (L - 0.18) / 6, top), 0.075 + RG.uniform(-0.008, 0.008), M)
    stem = solid('rg_chard_stem', (0.7, 0.12, 0.1), 0.5)
    chard = varied('rg_chard', (0.12, 0.24, 0.09), 0.12, 0.55)
    for i in range(4):   # chard down the other
        c = Vector((cx + 0.08, y0 + 0.12 + i * (L - 0.4) / 3, top))
        for k in range(8):
            a = k / 6 * 2 * math.pi + i
            tip = c + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, 0.12 + RG.uniform(0, 0.04)))
            limb(c, c.lerp(tip, 0.6), 0.004, stem)
            sphere('rg_chard_leaf', c.lerp(tip, 0.8), 0.045, chard, 8, (0.7, 0.7, 1.1)).rotation_euler = (0.5 * math.sin(a), -0.5 * math.cos(a), 0)
    for k in range(6):   # carrot tops: feathery tufts at the far end
        c = Vector((cx + 0.08 + RG.uniform(-0.02, 0.02), y1 - 0.2 + k * 0.028, top))
        for j in range(5):
            a = j / 5 * 2 * math.pi
            limb(c, c + Vector((math.cos(a) * 0.02, math.sin(a) * 0.02, 0.07)), 0.0025, M['leaf_lt'])
    gold = [solid('rg_marigold', (0.95, 0.55, 0.08), 0.6), solid('rg_marigold2', (0.9, 0.38, 0.05), 0.6)]
    for k in range(3):
        c = Vector((cx - 0.1 + k * 0.08, y1 - 0.06, top))
        leaf_cluster(c + Vector((0, 0, 0.03)), 0.03, 5, [M['leaf'], M['leaf_dk']], 0.6)
        for j in range(3):
            sphere('rg_marigold', c + Vector((RG.uniform(-0.02, 0.02), RG.uniform(-0.02, 0.02), 0.06)), 0.013, gold[(k + j) % 2], 8, (1, 1, 0.7))
    # the label stick at the front end of the bed
    limb((cx - 0.15, y0 + 0.04, top), (cx - 0.15, y0 + 0.04, top + 0.12), 0.004, M['plank'])
    box('rg_label_board', (cx - 0.15, y0 + 0.035, top + 0.12), (0.06, 0.006, 0.035), solid('rg_label_paint', (0.85, 0.82, 0.7), 0.8), bevel=0.002)



# --- cats -------------------------------------------------------------------
# Each cat is one smooth body: overlapping ellipsoids in one mesh, voxel-remeshed
# and smoothed so the haunch flows into the back, the chest into the neck. Built
# in "cat units" (ear tips at about 0.8) facing +x, then scaled and turned.

def _ellipsoids(bm, parts, T):
    import bmesh
    for (c, size, rot) in parts:
        m = T @ Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1.0, matrix=m)


def fur(name, base, stripe=None, stripe_scale=60, sheen=0.6, rough=0.75):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.4
    b.inputs['Sheen Tint'].default_value = (*[min(1, c * 1.6 + 0.15) for c in base], 1)
    if stripe is None:
        b.inputs['Base Color'].default_value = (*base, 1)
    else:   # tabby: soft distorted bands across the body, broken up by noise
        tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave')
        wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = stripe_scale
        wv.inputs['Distortion'].default_value = 9; wv.inputs['Detail'].default_value = 4; wv.inputs['Detail Scale'].default_value = 2.5
        nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.15; ramp.color_ramp.elements[0].color = (*stripe, 1)
        ramp.color_ramp.elements[1].position = 0.6; ramp.color_ramp.elements[1].color = (*base, 1)
        nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m


def cat(name, pos, yaw, s, coat, bib=None, head_turn=0.0, head_tilt=0.0, tail_side=1, lean=0.0, white=None, tip=False, socks=False):
    """A cat sitting upright, looking out. pos: on the roof (z = surface).
    coat/bib: materials for the body and for a white chest and paws."""
    import bmesh
    T = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1))
    ts = tail_side
    # the head sits on the neck, turned and tilted a little: it has its own frame
    H = Matrix.Translation((0.11, 0, 0.6)) @ Matrix.Rotation(head_turn, 4, 'Z') @ Matrix.Rotation(head_tilt, 4, 'X')
    body = [
        ((-0.08, 0, 0.11), (0.16, 0.145, 0.11), (0, 0, 0)),          # haunches, the broad base it sits on
        ((-0.1, 0.075, 0.09), (0.12, 0.06, 0.09), (0, 0, 0.2)),     # each thigh folded along the side
        ((-0.1, -0.075, 0.09), (0.12, 0.06, 0.09), (0, 0, -0.2)),
        ((0.0, 0, 0.26), (0.1, 0.115, 0.25), (0, 0.42 + lean, 0)),  # the back: one straight slope from the haunch up to the neck
        ((0.075, 0, 0.38), (0.085, 0.09, 0.12), (0, 0.2, 0)),     # chest
        ((0.09, 0, 0.5), (0.065, 0.07, 0.08), (0, 0.4, 0)),     # neck into the head
        ((0.11, 0.045, 0.18), (0.028, 0.028, 0.17), (0, -0.06, 0)),   # front legs, straight down
        ((0.11, -0.045, 0.18), (0.028, 0.028, 0.17), (0, -0.06, 0)),
        ((0.02, 0.1, 0.025), (0.08, 0.04, 0.025), (0, 0, 0.15)),  # back feet, flat beside the haunch
        ((0.02, -0.1, 0.025), (0.08, 0.04, 0.025), (0, 0, -0.15)),
    ]
    head = [
        ((0, 0, 0), (0.1, 0.105, 0.09), (0, 0, 0)),               # skull
        ((0.02, 0.05, -0.025), (0.06, 0.05, 0.05), (0, 0, 0)),    # cheeks
        ((0.02, -0.05, -0.025), (0.06, 0.05, 0.05), (0, 0, 0)),
        ((0.085, 0, -0.03), (0.04, 0.045, 0.035), (0, 0, 0)),     # muzzle
        ((0.075, 0, -0.06), (0.025, 0.03, 0.02), (0, 0, 0)),      # chin
    ]
    # the tail comes out low at the back and wraps round the front feet
    tail = []
    pts = []
    for k in range(18):
        t = k / 17
        ang = math.pi * (1.0 - 0.95 * t)   # from behind, round the outside of the haunch, to the front paws
        pts.append(Vector((-0.07 + 0.25 * math.cos(ang), ts * (0.195 * math.sin(ang) + 0.02 * t), 0.03 + 0.025 * (1 - t) ** 2)))
    for k, q in enumerate(pts):
        rr = 0.034 - 0.012 * k / 17
        tail.append((q, (rr, rr, rr), (0, 0, 0)))
    # the body is built in cat units and placed by its object transform, so the
    # fur's stripes follow the cat, not the world
    I = Matrix.Identity(4)
    bm = bmesh.new()
    _ellipsoids(bm, body + tail, I)
    _ellipsoids(bm, head, H)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(coat); o.matrix_world = T
    rm = o.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.014; rm.use_smooth_shade = True
    sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.8; sm.iterations = 6
    _face(name, T @ H, coat)
    if white is not None and (tip or socks):
        bm = bmesh.new(); parts = []
        if tip:   # the last bit of the tail dipped in white
            for k, q in enumerate(pts[-3:]):
                rr = (0.034 - 0.012 * (15 + k) / 17) * 1.12
                parts.append((q, (rr, rr, rr), (0, 0, 0)))
        if socks:   # white front paws
            for sg in (-1, 1): parts.append(((0.13, sg * 0.045, 0.022), (0.036, 0.031, 0.024), (0, 0, 0)))
        _ellipsoids(bm, parts, T)
        me4 = bpy.data.meshes.new(name + '_white'); bm.to_mesh(me4); bm.free()
        for f in me4.polygons: f.use_smooth = True
        link(bpy.data.objects.new(name + '_white', me4)).data.materials.append(white)
    if bib is not None:   # white chest and paws, sunk into the body so only the front shows
        bm = bmesh.new()
        _ellipsoids(bm, [((0.095, 0, 0.42), (0.05, 0.06, 0.085), (0, 0.25, 0)), ((0.13, 0.045, 0.02), (0.035, 0.03, 0.02), (0, 0, 0)),
                         ((0.13, -0.045, 0.02), (0.035, 0.03, 0.02), (0, 0, 0))], T)
        _ellipsoids(bm, [((0.075, 0, -0.05), (0.04, 0.045, 0.03), (0, 0, 0))], T @ H)
        me3 = bpy.data.meshes.new(name + '_bib'); bm.to_mesh(me3); bm.free()
        for f in me3.polygons: f.use_smooth = True
        link(bpy.data.objects.new(name + '_bib', me3)).data.materials.append(bib)



def _face(name, TH, coat, sleepy=False):
    """Ears, eyes and nose on a head frame TH (cat units, facing +x, up +z)."""
    import bmesh
    inner_m = solid('cat_ear_in', (0.55, 0.34, 0.3), 0.8)
    for sg in (-1, 1):
        # a squat six-sided pyramid: wide at the root, turned a little outward, a soft point
        E = TH @ Matrix.Translation((-0.005, sg * 0.058, 0.07)) @ Matrix.Rotation(sg * -0.25, 4, 'X') @ Matrix.Rotation(sg * 0.35, 4, 'Z')
        h = 0.075
        base = [E @ Vector((0.03 * math.cos(a), 0.038 * math.sin(a), -0.01)) for a in [k / 6 * 2 * math.pi for k in range(6)]]
        apex = E @ Vector((-0.004, 0, h))
        me2 = bpy.data.meshes.new(name + '_ear')
        me2.from_pydata([tuple(p) for p in base] + [tuple(apex)], [], [(i, (i + 1) % 6, 6) for i in range(6)] + [tuple(range(5, -1, -1))])
        me2.update()
        for f in me2.polygons: f.use_smooth = True
        link(bpy.data.objects.new(name + '_ear', me2)).data.materials.append(coat)
        _tri(name + '_ear_in', [E @ Vector((0.016, -0.022, 0.0)), E @ Vector((0.016, 0.022, 0.0)), E @ Vector((0.006, 0, h * 0.8))], inner_m)
    # eyes catch the bulbs; a sleepy cat's are two thin slits
    eye = solid('cat_eye', (0.25, 0.3, 0.08), 0.08, emit=(0.5, 0.45, 0.1), strength=0.6)
    bm = bmesh.new()
    _ellipsoids(bm, [((0.085, sg * 0.038, 0.01), (0.0102, 0.017, 0.0075 if sleepy else 0.0128), (0, 0, sg * -0.25 if sleepy else 0)) for sg in (-1, 1)], TH)
    me = bpy.data.meshes.new(name + '_eyes'); bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    link(bpy.data.objects.new(name + '_eyes', me)).data.materials.append(eye)
    bm = bmesh.new()
    _ellipsoids(bm, [((0.123, 0, -0.022), (0.008, 0.013, 0.009), (0, 0, 0))], TH)
    me = bpy.data.meshes.new(name + '_nose'); bm.to_mesh(me); bm.free()
    link(bpy.data.objects.new(name + '_nose', me)).data.materials.append(solid('cat_nose', (0.35, 0.18, 0.16), 0.5))


def _limb(a, b, r0, r1=None):
    """An ellipsoid stretched from a to b: a leg, a forearm."""
    a, b = Vector(a), Vector(b); d = b - a
    r1 = r0 if r1 is None else r1
    return ((a + b) / 2, (d.length / 2 + min(r0, r1) * 0.5, r0, r1), d.to_track_quat('X', 'Z').to_euler())


def cat_splayed(name, pos, yaw, s, coat, belly=None):
    """A cat flopped on its side, stretched out long on the warm roof: legs
    out in front of it, the top hind leg cocked, the head down on its cheek,
    eyes almost shut, the tail laid out straight behind with a lazy curl.
    Built facing +x along the spine, its back to +y, paws reaching to -y."""
    import bmesh
    T = Matrix.Translation(Vector(pos)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1))
    body = [
        ((0.0, 0.0, 0.085), (0.27, 0.115, 0.085), (0, 0, 0.04)),      # the long body, lying on its side
        ((0.17, -0.005, 0.088), (0.11, 0.105, 0.085), (0, 0, 0)),      # ribcage and shoulder
        ((-0.19, 0.0, 0.092), (0.13, 0.115, 0.092), (0, 0, -0.08)),    # hip
        ((0.0, -0.065, 0.062), (0.2, 0.06, 0.055), (0, 0, 0.05)),      # the soft belly, slumped toward the floor
        ((0.29, 0.005, 0.088), (0.075, 0.075, 0.068), (0, 0, 0.15)),   # neck
        # front legs reaching out ahead: the lower one along the floor, the top one draped over it
        _limb((0.18, -0.07, 0.05), (0.34, -0.19, 0.03), 0.028, 0.024),
        _limb((0.34, -0.19, 0.03), (0.41, -0.2, 0.025), 0.024, 0.022),
        _limb((0.2, -0.06, 0.12), (0.33, -0.15, 0.085), 0.028, 0.024),
        _limb((0.33, -0.15, 0.085), (0.43, -0.13, 0.065), 0.024, 0.021),
        ((0.425, -0.205, 0.022), (0.035, 0.028, 0.02), (0, 0, -0.2)),  # paws
        ((0.445, -0.13, 0.058), (0.033, 0.027, 0.02), (0, 0.3, 0.1)),
        # hind legs: the lower one stretched long behind, the top one cocked forward
        _limb((-0.19, -0.06, 0.07), (-0.25, -0.21, 0.04), 0.065, 0.032),   # thigh
        _limb((-0.25, -0.21, 0.04), (-0.34, -0.27, 0.025), 0.028, 0.022),
        ((-0.36, -0.285, 0.02), (0.042, 0.027, 0.019), (0, 0, -0.5)),
        _limb((-0.16, -0.05, 0.14), (-0.07, -0.18, 0.11), 0.068, 0.034),   # thigh
        _limb((-0.07, -0.18, 0.11), (-0.13, -0.25, 0.075), 0.03, 0.022),
        ((-0.145, -0.265, 0.07), (0.04, 0.027, 0.02), (0, 0.2, -0.7)),
    ]
    # the tail: long, along the floor behind it, then lifting up into a hook,
    # the tip turned back as if it's just been flicked (it's awake, just lazy)
    # straight up off the roof in one big sweep and curled right
    # back over at the tip like a question mark
    pts = []
    A, B = Vector((-0.28, 0.03, 0.05)), Vector((-0.36, 0.01, 0.045))   # only the root of it rests on the roof
    for k in range(3):
        pts.append(A.lerp(B, k / 3))
    R = 0.2; C = B + Vector((0, 0, R))
    for k in range(31):
        ph = 1.22 * math.pi * k / 30
        r = R * (1 - 0.25 * k / 30)   # the curl tightens toward the tip
        pts.append(C + Vector((-math.sin(ph) * r, -0.04 * k / 30, -math.cos(ph) * r + (R - r))))
    n = len(pts) - 1
    tail = [(q, (0.033 - 0.015 * k / n,) * 3, (0, 0, 0)) for k, q in enumerate(pts)]
    # head down on its cheek: its crown along the back (+y), face toward +x, tipped up a little to the sky
    H = Matrix.Translation((0.37, 0.0, 0.1)) @ Matrix.Rotation(-math.pi / 2 + 0.35, 4, 'X') @ Matrix.Rotation(-0.25, 4, 'Z')
    head = [
        ((0, 0, 0), (0.1, 0.105, 0.09), (0, 0, 0)),
        ((0.02, 0.05, -0.025), (0.06, 0.05, 0.05), (0, 0, 0)),
        ((0.02, -0.05, -0.025), (0.06, 0.05, 0.05), (0, 0, 0)),
        ((0.085, 0, -0.03), (0.04, 0.045, 0.035), (0, 0, 0)),
        ((0.075, 0, -0.06), (0.025, 0.03, 0.02), (0, 0, 0)),
    ]
    bm = bmesh.new()
    _ellipsoids(bm, body + tail, Matrix.Identity(4))
    _ellipsoids(bm, head, H)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(coat); o.matrix_world = T
    rm = o.modifiers.new('rm', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.013; rm.use_smooth_shade = True
    sm = o.modifiers.new('sm', 'SMOOTH'); sm.factor = 0.8; sm.iterations = 6
    _face(name, T @ H, coat, sleepy=True)
    if belly is not None:   # a white belly and chest, showing because it's lying on its side
        bm = bmesh.new()
        _ellipsoids(bm, [((0.03, -0.088, 0.06), (0.12, 0.03, 0.04), (0, 0, 0.04)), ((0.19, -0.075, 0.075), (0.06, 0.035, 0.045), (0, 0, 0))], T)
        me3 = bpy.data.meshes.new(name + '_belly'); bm.to_mesh(me3); bm.free()
        for f in me3.polygons: f.use_smooth = True
        link(bpy.data.objects.new(name + '_belly', me3)).data.materials.append(belly)

def three_cats(F):
    """Three cats in a row near the front edge, all looking the same way out
    over the canal, the third sitting a little apart."""
    ginger = fur('cat_ginger', (0.72, 0.36, 0.12), stripe=(0.5, 0.22, 0.07), stripe_scale=9)
    black = fur('cat_black', (0.035, 0.032, 0.034), sheen=0.8, rough=0.78)   # soft, not shiny
    grey = fur('cat_grey', (0.34, 0.34, 0.36), stripe=(0.22, 0.22, 0.24), stripe_scale=11)
    white = fur('cat_white', (0.86, 0.84, 0.8), sheen=0.5)
    look = -1.92   # out past the canal, a little to the left of the camera
    # three black cats: one with a white front and paws, one all black, one with a white tail tip and socks
    cat('catA', (0.1, 2.44, F), look, 0.26, black, bib=white, tail_side=1)
    # the middle one has given up watching and flopped out on its side, belly to the bulbs
    cat_splayed('catB', (0.44, 2.53, F), -0.35, 0.27, black, belly=white)
    cat('catC', (0.84, 2.44, F), look + 0.2, 0.235, black, white=white, tip=True, socks=True, head_tilt=0.12, tail_side=1, lean=0.05)


def wire_pigeon(name, p, face, M, s=1.0, head_turn=0.0):
    """A town pigeon perched on a wire: blue-grey, the green-and-purple sheen
    on its neck, two black bars across each wing, pink feet curled round the
    wire. p: the point on the wire under its feet; face: the way it looks."""
    import bmesh
    T = Matrix.Translation(Vector(p)) @ Matrix.Rotation(face, 4, 'Z') @ Matrix.Diagonal((s, s, s, 1))
    H = Matrix.Translation((0.05, 0, 0.078)) @ Matrix.Rotation(head_turn, 4, 'Z')
    mats = {
        'body': varied('pg2_body', (0.27, 0.28, 0.33), 0.06, 0.6),
        'neck': solid('pg2_neck', (0.22, 0.36, 0.3), 0.35, metal=0.45),
        'wing': varied('pg2_wing', (0.33, 0.34, 0.39), 0.05, 0.65),
        'bar': solid('pg2_bar', (0.06, 0.06, 0.07), 0.7),
        'beak': solid('pg2_beak', (0.15, 0.13, 0.12), 0.5),
        'cere': solid('pg2_cere', (0.85, 0.84, 0.8), 0.6),
        'eye': solid('pg2_eye', (0.85, 0.4, 0.08), 0.2),
        'feet': solid('pg2_feet', (0.72, 0.36, 0.36), 0.5),
    }
    parts = {k: [] for k in mats}
    parts['body'] += [((0.0, 0, 0.034), (0.05, 0.03, 0.028), (0, -0.3, 0)),       # plump body, chest up
                      ((0.026, 0, 0.042), (0.03, 0.027, 0.03), (0, 0, 0)),        # the full breast
                      ((-0.058, 0, 0.026), (0.036, 0.017, 0.006), (0, -0.28, 0)),  # tail, dark-tipped
                      ((0.05, 0, 0.078), (0.018, 0.016, 0.017), (0, 0, 0))]       # placeholder; head is drawn below
    parts['body'].pop()
    parts['neck'] += [((0.038, 0, 0.06), (0.019, 0.019, 0.022), (0, 0.3, 0))]
    for sg in (-1, 1):
        parts['wing'].append(((-0.012, sg * 0.024, 0.042), (0.048, 0.009, 0.021), (sg * 0.15, -0.22, 0)))
        for dx in (-0.006, -0.022):
            parts['bar'].append(((dx, sg * 0.031, 0.036), (0.004, 0.003, 0.014), (sg * 0.15, -0.22, 0)))
        parts['feet'].append(((0.004, sg * 0.008, 0.006), (0.003, 0.003, 0.009), (0, 0, 0)))
        parts['feet'].append(((0.008, sg * 0.008, -0.001), (0.008, 0.0025, 0.0025), (0, 0.5, 0)))   # toes over the wire
    parts['bar'].append(((-0.088, 0, 0.018), (0.008, 0.017, 0.004), (0, -0.28, 0)))   # the black tail band
    head = {'body': [((0, 0, 0), (0.019, 0.017, 0.018), (0, 0, 0))],
            'beak': [((0.023, 0, -0.004), (0.011, 0.0035, 0.0035), (0, 0.2, 0))],
            'cere': [((0.018, 0, 0.0), (0.004, 0.004, 0.003), (0, 0, 0))],
            'eye': [((0.011, sg * 0.013, 0.004), (0.003, 0.002, 0.003), (0, 0, 0)) for sg in (-1, 1)]}
    for k, m in mats.items():
        bm = bmesh.new()
        if parts[k]: _ellipsoids(bm, parts[k], T)
        if k in head: _ellipsoids(bm, head[k], T @ H)
        if not bm.verts: bm.free(); continue
        me = bpy.data.meshes.new(name + '_' + k); bm.to_mesh(me); bm.free()
        for f in me.polygons: f.use_smooth = True
        link(bpy.data.objects.new(name + '_' + k, me)).data.materials.append(m)


def on_string(a, b, sag, t):
    a, b = Vector(a), Vector(b)
    return a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t) + 0.004))

def build(G, F, pigeon):
    """F: the roof's top surface. pigeon: the street's pigeon maker.
    Four things, each done properly, tied together by the bulbs: the
    glasshouse, the vegetable bed, the rain barrel, and a chair to sit in."""
    M = _mats()
    ridge_bird, ridge_w, ridge_e = glasshouse(Vector((0.62, 3.7)), F, M)
    rain_barrel((1.3, 3.32), F, M)
    veg_bed(-0.92, -0.52, 2.5, 3.4, F, M)   # fills the gap from the light pole to the flue's stack
    # a chair and a crate to put the tea on, on a few pallet boards
    Fd = deck(1.1, 2.0, 2.5, 3.22, F, M)
    armchair((1.72, 3.0), Fd, -0.75, M)   # facing the crate and the street
    crate_table((1.4, 2.76), Fd, 0.25, M)
    # two poles, and strings of bulbs from them to the glasshouse
    pL, pR = Vector((-0.88, 2.33, F)), Vector((2.08, 2.36, F))
    for p in (pL, pR):
        box('rg_pole', p + Vector((0, 0, 0.5)), (0.035, 0.035, 1.0), M['timber'], bevel=0.003)
        box('rg_pole_foot', p + Vector((0, 0, 0.04)), (0.1, 0.1, 0.08), M['brick'], bevel=0.004)   # weighted with a brick
        sphere('rg_pole_cap', p + Vector((0, 0, 1.01)), 0.022, M['zinc'], 8)
    tL, tR = pL + Vector((0, 0, 0.97)), pR + Vector((0, 0, 0.97))
    bulb_string(tL, tR, 0.17, M)
    bulb_string(tR, ridge_e, 0.09, M)
    bulb_string(tL, ridge_w, 0.12, M)
    pigeon(ridge_bird.x, ridge_bird.y, ridge_bird.z - 0.01, -1.4)
    three_cats(F)
    # pigeons on the lights: a pair on the long string, side by side but not
    # quite looking the same way, and one alone on the string to the glasshouse
    wire_pigeon('pgw1', on_string(tL, tR, 0.17, 7.5 / 17), -1.75, M, 1.0, head_turn=0.3)
    wire_pigeon('pgw2', on_string(tL, tR, 0.17, 8.5 / 17), -1.45, M, 0.95)
    wire_pigeon('pgw3', on_string(tR, ridge_e, 0.09, 0.45), -2.3, M, 1.0, head_turn=-0.4)
