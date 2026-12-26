"""The window zooms past the first two (the shop, the design teams): which
windows each one looks into, and the thing that sits on each sill.

Each window is found by the street's glass nearest a point, so the specs
don't depend on object names. A zoom has one or more windows; the camera
swings from the street's angle round to face them (for the bay, at an angle
that shows its front and its side together).

  firsts     houseboat cabin, 3 windows: forest loss, physics lab, Signwise
  robot      tall house, 3rd floor middle window: a glass of water
  watif      cream shop, 2nd floor: a little flip calendar
  saas       cream shop, top floor: a mug and a pad of sticky notes
  lilies     the red bay's front and side (rain) and the casement beside it (fire); nothing outside
  community  bakery shopfront: a soup pot and a ladle
  swarm      blue-shuttered house, 2nd floor: a clear test pipe with a little 3D-printed robot rolling out of it
"""
import math
import bpy
from mathutils import Vector, Matrix
from kit import solid, varied, node_mat, box, cyl, sphere, link
from canal_extras import limb

ZOOMS = {
    'firsts':    {'glass': [(0.14, -1.45, 0.45), (0.55, -1.3, 0.45), (0.96, -1.15, 0.45)], 'frame': False, 'frost_out': 0.002, 'W0': 2.2, 'W1': 1.25, 'elev': 0.2,
                  'teams': ['forest-loss', 'physics-engine', 'signwise']},
    'robot':     {'glass': [(-3.45, 1.33, 3.16)], 'sill_out': 0.055, 'prop_scale': 1.3, 'arch': True, 'clip_keep': 0.172, 'clear_front': 0.15, 'W0': 1.55, 'W1': 1.2, 'elev': 0.1, 'lens': 20, 'arc': 0.6, 'teams': ['brita-robot']},   # the bakery stands close in front: a wide lens from the gap
    'watif':     {'glass': [(0.21, 2.33, 2.08)], 'frame': False, 'frost_out': 0.002, 'keep_mull': [True],   # its own street window, not the generic sash
                  'prop_scale': 1.35, 'W0': 1.55, 'W1': 1.25, 'elev': 0.12, 'teams': ['watif']},
    # the red bay's front and side glass (rain) and the casement to its right (fire)
    'lilies':    {'glass': [(3.49, -0.14, 1.97), (3.79, 0.01, 1.97), (4.26, 0.28, 1.95)], 'frame': False, 'frost_out': 0.002, 'keep_mull': [False, False, True],
                  'W0': 2.3, 'W1': 1.95, 'elev': 0.16, 'side': 0.45,
                  'teams': ['lily-and-rain', 'lily-and-rain', 'lily-and-fire']},
    # the bakery's canal side, two windows: North Vancouver (soup) and the WUSA committee
    'community': {'glass': [(-2.93, -2.42, 0.83), (-2.93, -1.47, 0.83)], 'prop_scale': 1.55, 'W0': 2.2, 'W1': 2.05, 'elev': 0.22,
                  'teams': ['community', 'wusa'],
                  },   # the bike now leans clear of the WUSA window, so the zoom shows what falls in frame   # the bike that hid the WUSA window (the poster now sits between the windows)   # the bakery's canal side: open water in front
    # the blue-shuttered house, middle floor, the window under the wall lamp: the pipe robots
    'swarm':     {'glass': [(4.57, 2.51, 1.95)], 'prop_scale': 1.6, 'W0': 1.55, 'W1': 1.25, 'elev': 0.12, 'teams': ['pipe-swarm']},
}
GLASS_NAMES = ('pane', 'bay_glass', 'win_glass', 'shop_glass')
PROP_AT = {}     # where each zoom's sill thing stands (for the browser's steam etc.)


def HAVE_MODELS():
    import boat_kit as BK
    return BK.available()


def _bb(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(c[i] for c in cs) for i in range(3)]), Vector([max(c[i] for c in cs) for i in range(3)])


def find_glass(sc, p):
    p = Vector(p)
    best = None
    for o in sc.objects:
        if o.type != 'MESH' or o.name.split('.')[0] not in GLASS_NAMES: continue
        lo, hi = _bb(o); d = ((lo + hi) / 2 - p).length
        if best is None or d < best[0]: best = (d, o)
    return best[1] if best and best[0] < 0.25 else None


def frame_of(o, toward):
    """The glass's centre, its width direction t, outward normal n (facing
    `toward`), and its width and height."""
    lo, hi = _bb(o); c = (lo + hi) / 2
    M = o.matrix_world.to_3x3()
    dims = [(M.col[i].length * (max(v.co[i] for v in o.data.vertices) - min(v.co[i] for v in o.data.vertices)), i) for i in range(3)]
    thin = min(dims)[1]
    n = M.col[thin].normalized()
    if n.dot(Vector(toward)) < 0: n = -n
    n.z = 0; n.normalize()
    t = Vector((-n.y, n.x, 0))
    thick = min(dims)[0]
    w = abs(t.x) * (hi.x - lo.x) + abs(t.y) * (hi.y - lo.y) - thick * (abs(n.x) * abs(t.x) + abs(n.y) * abs(t.y)) * 2
    h = hi.z - lo.z
    return c, t, n, w, h


# ---------------------------------------------------------------- sill things
def lathe(name, prof, mat, loc, verts=48, smooth=True):
    """A solid of revolution: prof is [(radius, height), ...] going round the
    outline from the axis, out and up the outside, back down the inside, to
    the axis again. Spun into one closed, manifold surface."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for (r, z) in prof]
    es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=verts, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    if smooth:
        for f in me.polygons: f.use_smooth = True
    o = link(bpy.data.objects.new(name, me)); o.location = loc
    if mat: o.data.materials.append(mat)
    return o


def _clear_glass(name, ior=1.5, tint=(0.96, 0.98, 1.0), alpha=0.12):
    """See-through glass that doesn't depend on light bounces (the street's
    render keeps those few): mostly transparent, with a clear-coat sheen and
    sharp highlights, faintly tinted."""
    m = solid(name, tint, 0.02)
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Alpha'].default_value = alpha; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = 0.02
    b.inputs['Specular IOR Level'].default_value = 0.8
    return m


def _edge_glass(name, tint, a_centre, a_edge, ior=1.5):
    """Glass seen as glass: nearly clear where you look straight through it,
    denser toward the silhouette (as real walls are, seen edge-on)."""
    m = _clear_glass(name, ior, tint, a_centre)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = a_centre; mr.inputs['To Max'].default_value = a_edge
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], b.inputs['Alpha'])
    return m


def glass_of_water(p):
    """A heavy tumbler, three-quarters full: thick base, real wall thickness,
    water with a meniscus, so it refracts the window behind it like the real thing."""
    g = _edge_glass('zp_glass2', (0.8, 0.9, 0.88), 0.08, 0.75)
    water = _edge_glass('zp_water2', (0.32, 0.52, 0.62), 0.16, 0.6, 1.333)
    R0, R1, H = 0.024, 0.028, 0.095     # base and rim radius, height
    wall = 0.0022
    prof = [(0.0, 0.0), (R0 - 0.002, 0.0), (R0, 0.002), (R0 + (R1 - R0) * 0.5, H * 0.5), (R1, H), (R1 - wall, H),
            (R1 - wall - (R1 - R0) * 0.5, H * 0.5), (R0 - wall, 0.012), (0.0, 0.012)]
    o = lathe('zp_glass', prof, g, p)
    lvl = H * 0.74
    rt = R0 - wall + (R1 - R0) * (lvl - 0.012) / (H - 0.012) - 0.0003
    wprof = [(0.0, 0.0121), (R0 - wall - 0.0003, 0.0121), (rt, lvl - 0.0015), (rt - 0.0006, lvl), (rt * 0.7, lvl - 0.0004), (0.0, lvl - 0.0005)]
    lathe('zp_water', wprof, water, p)
    # a visible rim: a thin, less transparent lip, and the water's surface as a brighter line
    rim = _clear_glass('zp_glass_rim', 1.5, (0.85, 0.92, 0.9), 0.6)
    t_ = bpy.data.objects.new('zp_glass_lip', bpy.data.meshes.new('zp_glass_lip'))
    import bmesh as _bm
    bm_ = _bm.new(); _bm.ops.create_circle(bm_, cap_ends=False, segments=48, radius=R1 - wall / 2)
    bm_.to_mesh(t_.data); bm_.free(); link(t_); t_.location = p + Vector((0, 0, H))
    sk = t_.modifiers.new('sk', 'SKIN')
    for v in t_.data.skin_vertices[0].data: v.radius = (0.0014, 0.0014)
    t_.data.materials.append(rim); t_.modifiers.new('sub', 'SUBSURF').levels = 1
    surf = _clear_glass('zp_water_top', 1.333, (0.55, 0.75, 0.88), 0.5)
    cyl('zp_water_top', p + Vector((0, 0, lvl - 0.0004)), rt - 0.0002, 0.0008, surf, verts=48)
    # a small light on it so the glass catches a highlight
    L = bpy.data.lights.new('zp_glint', 'POINT'); L.energy = 0.25; L.color = (1.0, 0.9, 0.75); L.shadow_soft_size = 0.01
    link(bpy.data.objects.new('zp_glint', L)).location = p + Vector((0.06, -0.12, 0.16))
    return o


def flip_calendar(p, yaw):
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z))
    paper = varied('zp_paper', (0.92, 0.9, 0.84), 0.03, 0.8)
    red = solid('zp_red', (0.7, 0.1, 0.08), 0.5)
    ink = solid('zp_ink', (0.08, 0.08, 0.1), 0.6)
    for sg in (-1, 1):   # an A-frame stand
        b_ = box('zp_cal', P(0, sg * 0.012, 0.035), (0.09, 0.004, 0.075), paper, bevel=0.002); b_.rotation_euler = (R @ Matrix.Rotation(sg * 0.3, 3, 'X')).to_euler()
    b_ = box('zp_cal_top', P(0, -0.024, 0.066), (0.09, 0.006, 0.014), red, bevel=0.002); b_.rotation_euler = (R @ Matrix.Rotation(-0.3, 3, 'X')).to_euler()
    for k in range(4):   # wire rings
        c = cyl('zp_ring', P(-0.03 + k * 0.02, -0.022, 0.073), 0.004, 0.003, solid('zp_wire', (0.6, 0.6, 0.62), 0.3, metal=1), verts=10)
        c.rotation_euler = (R @ Matrix.Rotation(math.pi / 2, 3, 'Y')).to_euler()
    for r in range(3):   # a little grid of days, one circled
        for k in range(5):
            b_ = box('zp_day', P(-0.032 + k * 0.016, -0.026, 0.045 - r * 0.014), (0.01, 0.001, 0.008), ink if (r, k) != (1, 3) else red, bevel=0)
            b_.rotation_euler = (R @ Matrix.Rotation(-0.3, 3, 'X')).to_euler()
    limb(P(0.06, -0.01, 0.002), P(0.075, -0.05, 0.004), 0.003, solid('zp_pencil', (0.9, 0.7, 0.1), 0.5))



def _screen_mat(name, path, strength=1.4):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m, n, l, b = node_mat(name)
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    l.new(t.outputs['Color'], b.inputs['Base Color']); l.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = strength; b.inputs['Roughness'].default_value = 0.15
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.05
    return m


def _uv_box(name, loc, size, mat, M):
    """A thin box whose top face carries the whole image (u along x, v along y)."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (0.5 - lp.vert.co.x / size[0], lp.vert.co.y / size[1] + 0.5)
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = link(bpy.data.objects.new(name, me)); o.matrix_world = Matrix.Translation(loc) @ M.to_4x4()
    return o


def watif_set(p, yaw):
    """WatIf on the sill: one laptop, open on the degree planner (four years
    side by side, terms of courses, a "what if" switch, progress towards
    graduation). Aluminium unibody with softened edges, a recessed keyboard
    with a full set of keys, a glass trackpad, a barrel hinge, a thin lid
    with a black bezel, a camera and rubber feet."""
    import os
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z))
    alu = varied('zp_lap_alu', (0.62, 0.63, 0.65), 0.02, 0.3); alu.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    dark = solid('zp_lap_well', (0.025, 0.025, 0.03), 0.55)
    cap = solid('zp_keycap', (0.06, 0.06, 0.07), 0.5)
    glass = solid('zp_pad', (0.58, 0.59, 0.61), 0.18, metal=0.7)
    rubber = solid('zp_lap_feet', (0.02, 0.02, 0.02), 0.8)
    Q = R @ Matrix.Rotation(-0.12, 3, 'Z'); o = P(0.0, -0.022, 0.0)
    Pq = lambda x, y, z: o + Q @ Vector((x, y, z))
    E = Q.to_euler()
    def bx(name, at, size, mat, bev):
        b_ = box(name, Pq(*at), size, mat, bevel=bev); b_.rotation_euler = E; return b_
    lw, ld, th = 0.13, 0.088, 0.0075
    for fx in (-0.055, 0.055):
        for fy in (-0.035, 0.035):
            c_ = cyl('zp_lap_foot', Pq(fx, fy, 0.0006), 0.0035, 0.0012, rubber, verts=12)
    bx('zp_lap_base', (0, 0, 0.0012 + th / 2), (lw, ld, th), alu, 0.0028)
    top = 0.0012 + th
    # recessed keyboard well, then keys: a short function row, four full rows, the space bar row
    bx('zp_lap_kb', (0, 0.012, top - 0.0003), (lw * 0.88, ld * 0.44, 0.0008), dark, 0)
    kw, kg = 0.0072, 0.0012
    rows = [(0.0315, 14, 0.0032), (0.0255, 14, 0.0062), (0.0185, 14, 0.0062), (0.0115, 13, 0.0062), (0.0045, 12, 0.0062)]
    for (ry, n_, kh) in rows:
        span = n_ * (kw + kg) - kg
        for k in range(n_):
            x = -span / 2 + kw / 2 + k * (kw + kg)
            bx('zp_lap_key', (x, ry, top + 0.0002), (kw, kh, 0.0009), cap, 0.0006)
    # bottom row: modifier keys either side of a long space bar, arrows at the right
    for x, w_ in ((-0.051, 0.008), (-0.042, 0.008), (-0.033, 0.008), (0.0, 0.05), (0.031, 0.008)):
        bx('zp_lap_key', (x, -0.0025, top + 0.0002), (w_, 0.0062, 0.0009), cap, 0.0006)
    for dx, dy in ((0.041, -0.0042), (0.049, -0.0042), (0.057, -0.0042), (0.049, -0.0008)):
        bx('zp_lap_key', (dx, dy, top + 0.0002), (0.0068, 0.003, 0.0009), cap, 0.0005)
    # trackpad, and the notch for lifting the lid
    bx('zp_lap_pad', (0, -0.0265, top - 0.00005), (0.058, 0.03, 0.0004), glass, 0.0012)
    bx('zp_lap_notch', (0, -ld / 2 + 0.0006, top - 0.0009), (0.022, 0.0016, 0.0016), dark, 0.0005)
    # the hinge barrel along the back edge
    hg = cyl('zp_lap_hinge', Pq(0, ld / 2 - 0.002, top + 0.0015), 0.0035, lw * 0.8, dark, verts=16)
    hg.rotation_euler = (Q @ Matrix.Rotation(math.pi / 2, 3, 'Y')).to_euler()
    # the lid, opened to about 105 degrees, leaning back
    open_ = math.radians(105)
    H = Q @ Matrix.Rotation(open_ - math.pi / 2, 3, 'X') @ Matrix.Rotation(math.pi / 2, 3, 'X')
    hinge = Pq(0, ld / 2 - 0.002, top + 0.0015)
    lid_c = hinge + H @ Vector((0, 0.043, 0.0))
    b_ = box('zp_lap_lid', lid_c - (H @ Vector((0, 0, 0.0028))), (lw, 0.086, 0.0042), alu, bevel=0.0022); b_.rotation_euler = H.to_euler()
    b_ = box('zp_lap_bezel', lid_c + (H @ Vector((0, 0, -0.0004))), (lw * 0.985, 0.0845, 0.0008), dark, bevel=0.0012); b_.rotation_euler = H.to_euler()
    sphere('zp_lap_cam', lid_c + H @ Vector((0, 0.0395, 0.0002)), 0.0011, solid('zp_lap_lens', (0.01, 0.012, 0.02), 0.1), 10)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'watif_screen.png')
    _uv_box('zp_lap_screen', lid_c + (H @ Vector((0, -0.001, 0.0002))), (lw * 0.93, lw * 0.93 * 0.625, 0.0004), _screen_mat('zp_watif_screen', path, 1.6),
            H @ Matrix.Rotation(math.pi, 3, 'X') @ Matrix.Rotation(math.pi, 3, 'Z'))
    return o


def mug_and_notes(p, yaw):
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z))
    mug = varied('zp_mug', (0.2, 0.36, 0.5), 0.04, 0.35)
    o = cyl('zp_mug', P(0, 0, 0.03), 0.022, 0.06, mug, verts=20)
    cyl('zp_coffee', P(0, 0, 0.058), 0.019, 0.003, solid('zp_coffee', (0.12, 0.06, 0.03), 0.2), verts=20)
    h = cyl('zp_handle', P(0.026, 0, 0.032), 0.012, 0.006, mug, verts=16); h.rotation_euler = (R @ Matrix.Rotation(math.pi / 2, 3, 'X')).to_euler()
    for k in range(6):   # a squared-up pad of sticky notes, top one curling
        b_ = box('zp_note', P(-0.06, 0.005, 0.002 + k * 0.002), (0.038, 0.038, 0.002), solid('zp_note', (0.98, 0.85, 0.25), 0.7), bevel=0)
        b_.rotation_euler = (R @ Matrix.Rotation(0.15 * (k % 2), 3, 'Z')).to_euler()
    return o


def _tube(name, a, b, r, wall, mat, verts=48):
    """An open-ended tube from a to b (clear test pipe)."""
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, end_fill_type='NOTHING', location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(mat)
    sm = o.modifiers.new('wall', 'SOLIDIFY'); sm.thickness = wall; sm.offset = 1.0
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = wall * 0.4; bv.segments = 2
    for f in o.data.polygons: f.use_smooth = True
    return o


def crawler(Pq, rot, body, finished=True):
    """One pipe-crawler robot, about 6 cm long, built in its own frame (x
    forward, z up, sitting on z=0): a printed capsule body with a seam and a
    screwed-down hatch, four wheels splayed outward the way crawlers grip a
    pipe wall, knobbly tyres, a camera in the nose ringed with LEDs, side
    vents over the motors, a tether port and stub antenna at the back. An
    unfinished one has its hatch off (board and wires showing), one wheel
    missing and its print supports still on."""
    import design_props as DP
    Y = lambda extra=Matrix.Identity(3): rot(Matrix.Rotation(math.pi / 2, 3, 'Y') @ extra)
    X = lambda extra=Matrix.Identity(3): rot(Matrix.Rotation(math.pi / 2, 3, 'X') @ extra)
    dark = DP._layered('zp_pla_k', (0.06, 0.06, 0.065))
    steel = solid('zp_screw', (0.7, 0.7, 0.72), 0.25, metal=1.0)
    zc, rr, L = 0.02, 0.0135, 0.046
    c = cyl('zp_bot', Pq(0, 0, zc), rr, L, body, verts=40, bevel=0.002); c.rotation_euler = Y()
    sphere('zp_nose', Pq(L / 2, 0, zc), rr, body, 24, (0.55, 1.0, 1.0))
    c = cyl('zp_tail', Pq(-L / 2 - 0.002, 0, zc), rr * 0.96, 0.004, dark, verts=40, bevel=0.0012); c.rotation_euler = Y()
    c = cyl('zp_seam', Pq(0.004, 0, zc), rr + 0.0004, 0.0012, dark, verts=40); c.rotation_euler = Y()
    # wheels: splayed 20 degrees, knobbly tyres, five-spoke printed hubs
    tyre = varied('zp_tyre', (0.03, 0.03, 0.03), 0.02, 0.85, bump=0.9, bump_scale=900)
    hub = DP._layered('zp_hub', (0.92, 0.9, 0.85))
    for i, dx in enumerate((-0.015, 0.015)):
        for sy in (-1, 1):
            if not finished and (i, sy) == (0, 1): continue
            sp = Matrix.Rotation(sy * 0.35, 3, 'X')
            ctr = Pq(dx, sy * 0.0175, 0.0095)
            c = cyl('zp_wheel', ctr, 0.0095, 0.007, tyre, verts=32, bevel=0.0018); c.rotation_euler = rot(sp @ Matrix.Rotation(math.pi / 2, 3, 'X'))
            c = cyl('zp_hub', Pq(dx, sy * 0.0215, 0.0095), 0.0045, 0.0016, hub, verts=20); c.rotation_euler = rot(sp @ Matrix.Rotation(math.pi / 2, 3, 'X'))
            sphere('zp_nut', Pq(dx, sy * 0.0226, 0.0095), 0.0014, steel, 6)
            # the motor pod each wheel hangs off
            b_ = box('zp_pod', Pq(dx, sy * 0.011, 0.012), (0.011, 0.007, 0.008), dark, bevel=0.0015); b_.rotation_euler = rot()
    # side vents over the motors
    for sy in (-1, 1):
        for k in range(3):
            b_ = box('zp_vent', Pq(-0.006 + k * 0.006, sy * (rr - 0.0005), zc + 0.003), (0.0028, 0.0012, 0.006), dark, bevel=0.0004); b_.rotation_euler = rot()
    if finished:
        # the hatch, screwed down at four corners
        b_ = box('zp_hatch', Pq(-0.006, 0, zc + rr - 0.0012), (0.026, 0.016, 0.0028), dark, bevel=0.0012); b_.rotation_euler = rot()
        for hx in (-0.017, 0.005):
            for hy in (-0.006, 0.006):
                c = cyl('zp_screw', Pq(hx, hy, zc + rr + 0.0003), 0.0011, 0.0008, steel, verts=10)
                c.rotation_euler = rot()
        # camera in the nose, a ring of LEDs round it
        c = cyl('zp_cam', Pq(L / 2 + rr * 0.48, 0, zc), 0.0052, 0.004, solid('zp_camk', (0.02, 0.02, 0.025), 0.2), verts=24); c.rotation_euler = Y()
        c = cyl('zp_lens', Pq(L / 2 + rr * 0.48 + 0.0022, 0, zc), 0.0032, 0.0008, solid('zp_lensg', (0.03, 0.05, 0.09), 0.03, coat=1.0), verts=24); c.rotation_euler = Y()
        led = solid('zp_ledw', (1, 0.95, 0.85), 0.3, emit=(1, 0.93, 0.8), strength=6.0)
        for k in range(6):
            a = k * math.pi / 3 + 0.5
            sphere('zp_led', Pq(L / 2 + rr * 0.4, math.cos(a) * 0.0082, zc + math.sin(a) * 0.0082), 0.0013, led, 8)
        sphere('zp_status', Pq(-0.019, 0.007, zc + rr - 0.0005), 0.0011, solid('zp_ledg', (0.2, 1, 0.4), 0.3, emit=(0.2, 1, 0.4), strength=4.0), 6)
        # tether port and a stub antenna at the back
        c = cyl('zp_port', Pq(-L / 2 - 0.005, 0, zc - 0.003), 0.0028, 0.004, steel, verts=16); c.rotation_euler = Y()
        limb(Pq(-L / 2 - 0.004, 0, zc), Pq(-L / 2 - 0.006, 0, zc + 0.024), 0.0009, dark)
        sphere('zp_ant', Pq(-L / 2 - 0.006, 0, zc + 0.0245), 0.0016, dark, 8)
        # the tether itself, coiling off behind it
        tether = solid('zp_tether', (0.85, 0.85, 0.82), 0.5)
        pts = [Pq(-L / 2 - 0.007, 0, zc - 0.003)] + [Pq(-L / 2 - 0.02 - k * 0.012, 0.012 * math.sin(k * 1.3), 0.0015) for k in range(6)]
        pts[1] = Pq(-L / 2 - 0.016, 0.002, 0.008)
        for q0, q1 in zip(pts, pts[1:]): limb(q0, q1, 0.0011, tether)
    else:
        # hatch off: the board and its wires inside, and the print supports underneath
        b_ = box('zp_pcb', Pq(-0.004, 0, zc + rr - 0.004), (0.03, 0.017, 0.0012), DP._pcb(), bevel=0.0003); b_.rotation_euler = rot()
        b_ = box('zp_chip', Pq(-0.002, 0.002, zc + rr - 0.0028), (0.006, 0.006, 0.0012), solid('zp_chipk', (0.03, 0.03, 0.035), 0.4), bevel=0); b_.rotation_euler = rot()
        b_ = box('zp_hole', Pq(-0.004, 0, zc + rr - 0.0008), (0.032, 0.019, 0.0006), solid('zp_holek', (0.01, 0.01, 0.012), 0.9), bevel=0); b_.rotation_euler = rot()
        red, blk = solid('dt_wire_r', (0.7, 0.06, 0.05), 0.4), solid('dt_wire_k', (0.03, 0.03, 0.03), 0.4)
        for m_, dy in ((red, -0.003), (blk, 0.003)):
            limb(Pq(-0.012, dy, zc + rr - 0.003), Pq(-0.016, dy * 2, zc + rr + 0.008), 0.0007, m_)
            limb(Pq(-0.016, dy * 2, zc + rr + 0.008), Pq(-0.03, dy * 3, zc + rr + 0.004), 0.0007, m_)
        for sx in (-0.012, 0.0, 0.012):
            c = cyl('zp_support', Pq(sx, 0, 0.0035), 0.0012, 0.007, body, verts=8); c.rotation_euler = rot()
        # an empty axle where the missing wheel goes
        c = cyl('zp_axle', Pq(-0.015, 0.018, 0.0095), 0.0012, 0.008, steel, verts=10); c.rotation_euler = X()


def pipe_robot(p, yaw):
    """The pipe robots on the sill: a length of clear acrylic test pipe with a
    riser, one finished crawler rolling out of its end (orange PLA), and an
    unfinished grey prototype beside it with its hatch off and a spare wheel."""
    import design_props as DP
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z))
    acr = solid('zp_acrylic', (0.92, 0.95, 0.96), 0.04)
    ab = acr.node_tree.nodes['Principled BSDF']; ab.inputs['Transmission Weight'].default_value = 0.92; ab.inputs['IOR'].default_value = 1.49
    r = 0.022
    x0, x1, xr = -0.125, 0.04, -0.055
    _tube('zp_pipe', P(x0, 0.01, r + 0.002), P(x1, 0.01, r + 0.002), r, 0.002, acr)
    _tube('zp_pipe', P(xr, 0.01, 2 * r), P(xr, 0.01, 0.085), r, 0.002, acr)    # a short riser, the branch going up
    grey = solid('zp_collar', (0.32, 0.33, 0.35), 0.45)
    for x_ in (x0, xr - 0.025, xr + 0.025):    # couplings, and the tee's collar
        c = cyl('zp_collar', P(x_, 0.01, r + 0.002), r + 0.0035, 0.007, grey, verts=40)
        c.rotation_euler = (R @ Matrix.Rotation(math.pi / 2, 3, 'Y')).to_euler()
    cyl('zp_collar', P(xr, 0.01, 2 * r + 0.012), r + 0.0035, 0.007, grey, verts=40); cyl('zp_collar', P(xr, 0.01, 0.082), r + 0.0035, 0.007, grey, verts=40)
    for k in range(7):     # printed distance marks along the test pipe
        box('zp_mark', P(x0 + 0.01 + k * 0.022, 0.01 - r - 0.0004, r + 0.002 - 0.004 + 0.008 * (k % 2 == 0)), (0.0008, 0.0006, 0.008 + 0.006 * (k % 2 == 0)), solid('zp_markk', (0.05, 0.05, 0.05), 0.5), bevel=0).rotation_euler = (0, 0, yaw)
    # the finished robot, nose out of the pipe end, turned a little towards the room
    Q = Matrix.Rotation(yaw - 0.35, 3, 'Z'); o = P(0.072, -0.012, 0.0)
    crawler(lambda x, y, z: o + Q @ Vector((x, y, z)), lambda extra=Matrix.Identity(3): (Q @ extra).to_euler(),
            DP._layered('zp_pla', (0.85, 0.32, 0.08)), True)
    # the grey prototype, sitting square on the sill past the pipe's far end, and its spare wheel
    Q2 = Matrix.Rotation(yaw + 0.25, 3, 'Z'); o2 = P(-0.162, 0.012, 0.0)
    crawler(lambda x, y, z: o2 + Q2 @ Vector((x, y, z)), lambda extra=Matrix.Identity(3): (Q2 @ extra).to_euler(),
            DP._layered('zp_pla_g', (0.55, 0.56, 0.58)), False)
    tyre = varied('zp_tyre', (0.03, 0.03, 0.03), 0.02, 0.85, bump=0.9, bump_scale=900)
    hub = DP._layered('zp_hub', (0.92, 0.9, 0.85))
    cyl('zp_spare', P(-0.1, -0.018, 0.0036), 0.0095, 0.007, tyre, verts=32, bevel=0.0018)
    cyl('zp_sparehub', P(-0.1, -0.018, 0.0075), 0.0045, 0.0016, hub, verts=20)


def potted_lily(p):
    pot = varied('zp_pot', (0.62, 0.34, 0.22), 0.08, 0.85)
    cyl('zp_pot', p + Vector((0, 0, 0.03)), 0.03, 0.06, pot, verts=16, r2=0.036)
    cyl('zp_soil', p + Vector((0, 0, 0.058)), 0.033, 0.004, solid('soil', (0.13, 0.09, 0.06), 0.95), verts=16)
    leaf = solid('zp_leaf', (0.18, 0.36, 0.14), 0.55)
    petal = solid('zp_petal', (0.96, 0.94, 0.88), 0.45)
    for k, (dx, dy, hgt) in enumerate(((0.0, 0.0, 0.2), (0.012, 0.01, 0.16), (-0.012, -0.006, 0.18))):
        base = p + Vector((dx, dy, 0.06)); top = base + Vector((dx * 2, dy * 2, hgt))
        limb(base, top, 0.0025, leaf)
        for j in range(5):   # a trumpet of five petals
            a = j * 2 * math.pi / 5 + k
            tip = top + Vector((math.cos(a) * 0.022, math.sin(a) * 0.022, 0.018))
            pt = cyl('zp_petal', (top + tip) / 2, 0.007, (tip - top).length, petal, verts=6, r2=0.002)
            pt.rotation_euler = (tip - top).to_track_quat('Z', 'Y').to_euler()
    for j in range(5):   # long strap leaves
        a = j * 1.3
        tip = p + Vector((math.cos(a) * 0.06, math.sin(a) * 0.06, 0.13))
        lf = box('zp_leaf', (p + Vector((0, 0, 0.06)) + tip) / 2, (0.008, 0.002, (tip - p).length * 0.9), leaf, bevel=0.001)
        lf.rotation_euler = (tip - p - Vector((0, 0, 0.06))).to_track_quat('Z', 'Y').to_euler()


def soup_pot(p, yaw):
    """A bowl of soup, steaming hot: a glazed stoneware bowl full of tomato
    soup with a swirl of cream, a spoon resting in it, a torn hunk of bread
    beside it on a folded cloth. Unmistakably a meal someone's been given."""
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z))
    glaze = solid('zp_glaze', (0.16, 0.3, 0.42), 0.18, coat=0.6)
    inside = solid('zp_glaze_in', (0.88, 0.84, 0.76), 0.2, coat=0.6)
    soup = solid('zp_soup2', (0.7, 0.16, 0.04), 0.4)
    # cream stirred in: a soft pinkish swirl, mostly sunk, its edges fading into the soup
    cream = solid('zp_cream2', (0.86, 0.6, 0.45), 0.4)
    halo = solid('zp_cream_halo', (0.76, 0.32, 0.14), 0.38)
    cloth = varied('zp_cloth', (0.78, 0.2, 0.16), 0.05, 0.9, bump=0.5, bump_scale=600)
    bread = varied('zp_bread', (0.72, 0.46, 0.2), 0.12, 0.8, bump=1.0, bump_scale=120)
    crumb = varied('zp_crumb', (0.92, 0.84, 0.66), 0.06, 0.9, bump=1.0, bump_scale=400)
    steel = solid('zp_spoon', (0.75, 0.75, 0.77), 0.15, metal=1.0)
    # the cloth, folded square under everything
    box('zp_cloth', P(-0.005, 0.0, 0.002), (0.13, 0.09, 0.004), cloth, bevel=0.002)
    # the bowl: a foot ring, a rounded body, a rolled rim; glazed blue outside, cream inside
    c = P(0.018, 0.0, 0.004)
    lathe('zp_bowl', [(0.0, 0.0), (0.016, 0.0), (0.017, 0.004), (0.022, 0.006), (0.034, 0.016), (0.041, 0.03), (0.043, 0.036),
                      (0.0425, 0.039), (0.04, 0.038), (0.037, 0.03), (0.03, 0.017), (0.016, 0.009), (0.0, 0.008)], glaze, c)
    lathe('zp_soup', [(0.0, 0.026), (0.0352, 0.026), (0.0383, 0.0345), (0.0, 0.0345)], soup, c)
    # a swirl of cream on top
    for k in range(10):
        a_ = k * 0.6; rr = 0.004 + k * 0.0022
        sphere('zp_cream', c + R @ Vector((rr * math.cos(a_), rr * math.sin(a_), 0.0347)), 0.0032, cream, 8, (1.2, 1.2, 0.18))
    # the spoon: bowl in the soup, handle up over the rim
    sphere('zp_spoon_bowl', P(0.01, -0.004, 0.034), 0.009, steel, 14, (1.4, 1.0, 0.25))
    limb(P(0.018, -0.006, 0.035), P(0.07, -0.022, 0.06), 0.0022, steel)
    # a torn hunk of bread: crust round, open crumb on the torn face
    bc = P(-0.05, 0.012, 0.004)
    sphere('zp_bread', bc + R @ Vector((0, 0, 0.014)), 0.026, bread, 18, (1.25, 0.9, 0.62))
    sphere('zp_crumb', bc + R @ Vector((0.022, 0.0, 0.014)), 0.016, crumb, 14, (0.35, 0.85, 0.8))
    for k in range(3):   # score marks across the crust
        b_ = box('zp_score', bc + R @ Vector((-0.012 + k * 0.011, 0, 0.03)), (0.003, 0.03, 0.002), solid('zp_score', (0.42, 0.24, 0.1), 0.85), bevel=0.001)
        b_.rotation_euler = (R @ Matrix.Rotation(0.5, 3, 'Z')).to_euler()
    return c


def _M(p, yaw, extra=None, at=(0, 0, 0)):
    R = Matrix.Rotation(yaw, 4, 'Z')
    M = Matrix.Translation(p + R.to_3x3() @ Vector(at)) @ R
    return M @ extra if extra is not None else M



def carved_spoon(p, yaw, L=0.088):
    """A small carved wooden spoon lying face up: an oval bowl with a real
    dish cut into it, a neck, and a flat handle that thickens towards the
    end, all resting on the surface at p. Light wood, end grain darker."""
    import bmesh
    wood = varied('zp_spoonwood', (0.42, 0.25, 0.12), 0.08, 0.55, bump=0.35, bump_scale=420)
    R = Matrix.Rotation(yaw, 3, 'Z')
    bl, bw, bt = L * 0.32, L * 0.21, 0.0075          # bowl length, width, depth
    # handle: lofted ellipses from the neck to the rounded end
    me = bpy.data.meshes.new('zp_spoon'); bm = bmesh.new()
    rings = []; n = 14; seg = 18
    for i in range(seg + 1):
        t = i / seg
        x = -bl * 0.42 - t * (L - bl * 0.9)
        w = 0.0042 + 0.0028 * t if t < 0.95 else 0.007 * math.sqrt(max(0.0, 1 - (t - 0.95) / 0.05)) + 0.0006
        th = 0.0022 + 0.0008 * t
        ring = [bm.verts.new((x, math.cos(2 * math.pi * k / n) * w, th + math.sin(2 * math.pi * k / n) * th)) for k in range(n)]
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
    bm.faces.new(rings[-1][::-1]); bm.faces.new(rings[0])
    bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    me.materials.append(wood)
    h = link(bpy.data.objects.new('zp_spoon', me))
    h.matrix_world = Matrix.Translation(p) @ R.to_4x4()
    # bowl: a flattened ellipsoid with a shallower one cut out of its top
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=(0, 0, 0))
    b = bpy.context.active_object; b.name = 'zp_spoon_bowl'
    b.scale = (bl / 2, bw / 2, bt / 2); b.location = p + R @ Vector((0, 0, bt / 2))
    b.rotation_euler = (0, 0, yaw)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=(0, 0, 0))
    cut = bpy.context.active_object; cut.name = 'zp_spoon_cut'
    cut.scale = (bl / 2 * 0.86, bw / 2 * 0.82, bt / 2 * 0.8); cut.location = p + R @ Vector((0.0005, 0, bt * 0.82))
    cut.rotation_euler = (0, 0, yaw)
    md = b.modifiers.new('dish', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cut; md.solver = 'EXACT'
    cut.hide_render = True; cut.hide_viewport = True
    b.data.materials.append(wood)
    for f in b.data.polygons: f.use_smooth = True
    return b


def soup_bowl(p, yaw):
    """A bowl of soup someone's been given: a carved wooden bowl (scanned)
    full of tomato soup with a swirl of cream, a wooden spoon resting in it,
    a bread roll beside it, all on a folded red cloth."""
    import boat_kit as BK
    from mathutils.bvhtree import BVHTree
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z))
    # a checked tea towel, folded, under the bread
    cloth, cn, cl_, cb = node_mat('zp_towel')
    tc_ = cn.new('ShaderNodeTexCoord'); ck = cn.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 260
    ck.inputs['Color1'].default_value = (0.62, 0.1, 0.08, 1); ck.inputs['Color2'].default_value = (0.86, 0.82, 0.74, 1)
    cl_.new(tc_.outputs['Object'], ck.inputs['Vector']); cl_.new(ck.outputs['Color'], cb.inputs['Base Color'])
    cb.inputs['Roughness'].default_value = 0.95
    t_ = box('zp_cloth', P(-0.045, 0.006, 0.003), (0.075, 0.06, 0.005), cloth, bevel=0.0025)
    t_.rotation_euler = (0, 0, yaw + 0.15)
    # the bowl
    c = P(0.02, 0.004, 0.004)
    bowl = BK.place('wooden_bowl_02', 'zp_bowl', _M(c, yaw + 0.4), size=(0.088, None, None))[0]
    bpy.context.view_layer.update()
    lo = Vector([min((bowl.matrix_world @ Vector(q))[i] for q in bowl.bound_box) for i in range(3)])
    hi = Vector([max((bowl.matrix_world @ Vector(q))[i] for q in bowl.bound_box) for i in range(3)])
    # fill it: cast out from the middle at the soup's height to find the inner wall
    dg = bpy.context.evaluated_depsgraph_get()
    tree = BVHTree.FromObject(bowl, dg)
    inv = bowl.matrix_world.inverted()
    zs = lo.z + (hi.z - lo.z) * 0.72; mid = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, zs))
    import bmesh
    me = bpy.data.meshes.new('zp_soup'); bm = bmesh.new()
    ctr = bm.verts.new(mid); ring = []
    for k in range(64):
        a = k / 64 * 2 * math.pi; d = Vector((math.cos(a), math.sin(a), 0))
        loc, nrm_, idx, dist = tree.ray_cast(inv @ mid, (inv.to_3x3() @ d).normalized())
        r = ((bowl.matrix_world @ loc) - mid).length if loc else 0.03
        ring.append(bm.verts.new(mid + d * (r + 0.0008)))
    for a_, b_ in zip(ring, ring[1:] + ring[:1]): bm.faces.new((ctr, a_, b_))
    bm.to_mesh(me); bm.free()
    for f in me.polygons: f.use_smooth = True
    soup = varied('zp_soup3', (0.62, 0.13, 0.03), 0.06, 0.35, bump=0.25, bump_scale=200)
    soup.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.15
    me.materials.append(soup); link(bpy.data.objects.new('zp_soup', me))
    # cream stirred in: a soft pinkish swirl, mostly sunk, its edges fading into the soup
    cream = solid('zp_cream2', (0.86, 0.6, 0.45), 0.4)
    halo = solid('zp_cream_halo', (0.76, 0.32, 0.14), 0.38)
    # a swirl of cream: one continuous spiral, half sunk into the soup
    import random as _r
    rg = _r.Random(7)
    pts = []; ang = 0.4
    for k in range(30):
        rad = 0.002 + k * 0.00062 + rg.uniform(-0.0004, 0.0004)
        ang += 0.36 + rg.uniform(-0.06, 0.06)
        pts.append(mid + Vector((rad * math.cos(ang), rad * math.sin(ang), -0.0003)))
    for k, (q0, q1) in enumerate(zip(pts, pts[1:])):
        wdt = 0.0011 * (1 - k / 34) + 0.0004
        sphere('zp_cream_halo', q1, wdt * 2.4, halo, 10, (1, 1, 0.12))       # the blended edge
        sphere('zp_cream', q1, wdt * 1.1, cream, 10, (1, 1, 0.18))
    # the spoon lies flat on the stone beside the bowl, ready to use
    carved_spoon(P(0.118, 0.02, 0.0), yaw + 0.12)     # beside the bowl, lying along the sill, set back from its edge
    # a bread roll on the cloth
    BK.place('hamburger_buns', 'zp_bread', _M(P(-0.048, 0.008, 0.0055), yaw + 0.5), size=(0.05, None, None), pick=lambda nm: nm.endswith('_01'))
    return mid


def feedback_notes(p, yaw):
    """A committee member's things: a clipboard with a feedback sheet half
    filled in by hand, a pen lying on it, sticky notes, an old stapler."""
    import boat_kit as BK
    import detail_kit as DK
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z))
    rot = -0.12
    cb = BK.place('clipboard', 'zp_clipboard', _M(P(-0.01, 0.0, 0.0), yaw + rot), size=(0.088, None, None))
    bpy.context.view_layer.update()
    top = max((o.matrix_world @ Vector(q)).z for o in cb for q in o.bound_box)
    # the sheet under the clip: printed form, handwriting
    sheet_mat = DK.paper_mat('zp_form', 'form.png', age=0.05, seed=3)
    Rs = Matrix.Rotation(yaw + rot, 3, 'Z')
    me = bpy.data.meshes.new('zp_form')
    w_, h_ = 0.074, 0.105; cz = p.z + 0.0042
    c0 = P(-0.01, -0.006, 0) ; c0.z = cz
    vs = [c0 + Rs @ Vector((x * w_ / 2, y * h_ / 2, 0)) for (x, y) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new()
    for lp, uvv in zip(me.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): uvl.data[lp.index].uv = uvv
    me.materials.append(sheet_mat); link(bpy.data.objects.new('zp_form', me))
    # a pen across the sheet
    BK.place('stationery_supplies', 'zp_pen', _M(P(0.0, -0.02, cz - p.z + 0.001), yaw + 0.5), size=(0.07, None, None), pick=lambda nm: nm.endswith('pen_blue'))
    # sticky notes and the stapler beside
    BK.place('office_notepads', 'zp_sticky', _M(P(0.07, -0.025, 0.0), yaw - 0.3), size=(0.03, None, None), pick=lambda nm: nm.endswith('sticky_stack'))
    BK.place('vintage_stapler', 'zp_stapler', _M(P(0.075, 0.02, 0.0), yaw + 0.25), size=(0.06, None, None))
    return p


def committee_papers(p, yaw):
    """A committee member's things: the meeting papers squared up in a stack
    with a black binder clip, the top sheet printed (lines of text and a small
    green leaf, the sustainability position), a pen across it, and a folded
    name card standing beside."""
    R = Matrix.Rotation(yaw, 3, 'Z'); P = lambda x, y, z: p + R @ Vector((x, y, z)); rot = lambda m=Matrix.Identity(3): (R @ m).to_euler()
    paper = varied('zp_paper2', (0.93, 0.92, 0.88), 0.02, 0.8)
    ink = solid('zp_ink2', (0.12, 0.12, 0.14), 0.6)
    for k in range(9):   # the stack, a little ragged
        b_ = box('zp_sheet', P(0.004 * math.sin(k * 2.1), 0.003 * math.cos(k * 1.7), 0.0015 + k * 0.0022), (0.085, 0.11, 0.0018), paper, bevel=0)
        b_.rotation_euler = rot(Matrix.Rotation(0.03 * math.sin(k * 1.3), 3, 'Z'))
    ztop = 0.0015 + 9 * 0.0022
    b_ = box('zp_text', P(0.0, 0.042, ztop + 0.0002), (0.05, 0.007, 0.0004), ink, bevel=0); b_.rotation_euler = rot()   # the heading
    for r in range(8):   # lines of text
        L = 0.066 if r % 3 != 2 else 0.042
        b_ = box('zp_text', P(-0.002 - (0.066 - L) / 2, 0.026 - r * 0.0085, ztop + 0.0002), (L, 0.0022, 0.0004), solid('zp_ink_g', (0.35, 0.35, 0.37), 0.6), bevel=0); b_.rotation_euler = rot()
    leaf = solid('zp_leafmark', (0.18, 0.5, 0.2), 0.5)
    sphere('zp_leafmark', P(0.03, 0.043, ztop + 0.0004), 0.006, leaf, 8, (1.6, 0.8, 0.12))
    # a black binder clip on the top edge, its silver arms folded back
    b_ = box('zp_clip', P(0.0, 0.054, ztop - 0.006), (0.03, 0.006, 0.016), solid('zp_clipk', (0.04, 0.04, 0.045), 0.35), bevel=0.002); b_.rotation_euler = rot()
    steel = solid('zp_clipwire', (0.75, 0.75, 0.78), 0.2, metal=1.0)
    for sg in (-1, 1):
        limb(P(sg * 0.012, 0.054, ztop + 0.002), P(sg * 0.012, 0.04, ztop + 0.003), 0.0012, steel)
    # a pen across the stack
    limb(P(-0.035, -0.04, ztop + 0.004), P(0.04, -0.02, ztop + 0.004), 0.0035, solid('zp_pen', (0.08, 0.15, 0.4), 0.3))
    limb(P(0.04, -0.02, ztop + 0.004), P(0.047, -0.018, ztop + 0.004), 0.0022, steel)
    # a folded name card standing beside it: white, with a dark band where a name would be
    for sg in (-1, 1):
        b_ = box('zp_tent', P(0.085, sg * 0.009, 0.017), (0.07, 0.0016, 0.036), paper, bevel=0)
        b_.rotation_euler = rot(Matrix.Rotation(sg * 0.42, 3, 'X'))
    b_ = box('zp_tent_band', P(0.085, -0.0175, 0.02), (0.05, 0.0006, 0.008), ink, bevel=0); b_.rotation_euler = rot(Matrix.Rotation(-0.42, 3, 'X'))
    return p


def place_all(sc, toward):
    """Clear each zoom window's sill and reveal, then put its thing there."""
    bpy.context.view_layer.update()
    for zid, spec in ZOOMS.items():
        for k, gp in enumerate(spec['glass']):
            g = find_glass(sc, gp)
            if g is None: print('ZOOM no glass for', zid, gp); continue
            c, t, n, w, h = frame_of(g, toward)
            bottom = c.z - h / 2
            if zid in ('firsts', 'lilies'): continue      # the boat's flower boxes and the bay keep what they have
            for o in list(sc.objects):
                if o.type not in ('MESH', 'CURVE') or o.name.startswith(('zp_', 'dt_', 'plush')): continue
                lo, hi = _bb(o); q = (lo + hi) / 2 - c
                along, out = q.dot(t), q.dot(n)
                if abs(along) < w / 2 + 0.06 and 0.005 < out < 0.25 and bottom - 0.02 < q.z + c.z < bottom + 0.3:
                    if o.name.split('.')[0] not in ('sill', 'shutter', 'louvre', 'voussoir', 'string', 'A', 'B', 'C', 'D', 'mull', 'pane', 'wc', 'wct', 'lintel'):
                        o.hide_render = True
            sp = c + n * spec.get('sill_out', 0.13) + Vector((0, 0, bottom - c.z - 0.005))
            yaw = math.atan2(n.y, n.x) + math.pi / 2
            before = set(bpy.data.objects.keys())
            if zid == 'robot': at = sp + t * (w * 0.2); glass_of_water(at)
            elif zid == 'watif': at = sp + t * (w * 0.04); watif_set(at, yaw)
            elif zid == 'saas': at = sp + t * (w * 0.25); mug_and_notes(at, yaw)
            elif zid == 'swarm': at = sp + t * (w * 0.08); pipe_robot(at, yaw)
            elif zid == 'community' and k == 0:
                at = sp - t * (w * 0.12)
                if HAVE_MODELS(): soup_bowl(at, yaw)
                else: soup_pot(at, yaw)
            elif zid == 'community':
                at = sp + t * (w * 0.05)
                if HAVE_MODELS(): feedback_notes(at, yaw)
                else: committee_papers(at, yaw)
            else: continue
            if zid not in PROP_AT: PROP_AT[zid] = at.copy()
            k_ = spec.get('prop_scale', 1.0)
            if k_ != 1.0:   # scale the whole set about where it stands
                bpy.context.view_layer.update()        # so matrix_world reflects where they were just put
                M = Matrix.Translation(at) @ Matrix.Scale(k_, 4) @ Matrix.Translation(-at)
                for nm in set(bpy.data.objects.keys()) - before:
                    o = bpy.data.objects[nm]
                    if o.parent is None: o.matrix_world = M @ o.matrix_world
                if zid == 'community' and k == 0: PROP_AT[zid] = at + Vector((0, 0, 0.045 * k_))   # the steam rises from the bowl
                if zid == 'robot': PROP_AT[zid] = at + Vector((0, 0, 0.1 * k_))


STREET_DIR = Vector((math.sin(math.radians(45)) * math.sin(math.radians(58)), -math.cos(math.radians(45)) * math.sin(math.radians(58)), math.cos(math.radians(58))))
