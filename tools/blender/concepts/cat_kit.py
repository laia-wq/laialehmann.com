"""A cat sitting side-on, as one smooth body (metaballs, so the haunch,
chest, neck and head flow into each other), with pointed ears, front legs
and a tail wrapped round the paws."""
import bpy, math
from mathutils import Vector


def sitting_cat(base, along, into, fur, scale=1.0, name='cat'):
    """base: the point on the sill under the cat; along: the way it faces
    (unit, horizontal); into: horizontal unit across its body."""
    t, d, up = Vector(along).normalized(), Vector(into).normalized(), Vector((0, 0, 1))
    s = scale
    mb = bpy.data.metaballs.new(name + '_mb'); mb.resolution = 0.004 * s; mb.render_resolution = 0.0025 * s; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o)
    o.location = base
    rot = lambda v: v                     # elements are placed in world-aligned local space
    def ball(p, r, sz=(1, 1, 1), stiff=2.0):
        e = mb.elements.new(); e.type = 'ELLIPSOID'; e.co = p * s; e.radius = r * s; e.stiffness = stiff
        # ellipsoid sizes are along local axes: build them from along/into/up
        e.size_x, e.size_y, e.size_z = sz
        return e
    def cap(a, b, r, stiff=2.0):
        n = max(2, int((b - a).length / (r * 0.6)))
        for k in range(n + 1):
            e = mb.elements.new(); e.type = 'BALL'; e.co = a.lerp(b, k / n) * s; e.radius = r * s; e.stiffness = stiff
    P = lambda a, b, c: t * a + d * b + up * c
    # haunch: a broad rounded rump, sitting low
    for sd in (-0.013, 0.013): ball(P(-0.016, sd, 0.036), 0.045, (1, 1, 1))
    # chest: full and upright, straight into the head (cats have hardly any neck to see)
    cap(P(-0.008, 0, 0.046), P(0.012, 0, 0.088), 0.034)
    # the scruff: a short thick neck, set back so the head sits forward of it
    ball(P(0.014, 0, 0.106), 0.024, (1, 1, 1))
    ball(P(0.02, 0, 0.12), 0.02, (1, 1, 1))
    # head: big and round, a small muzzle barely out from it, cheeks
    ball(P(0.03, 0, 0.138), 0.031, (1, 1, 1), 3.0)
    ball(P(0.054, 0, 0.13), 0.011, (1, 1, 1), 3.0)
    for sd in (-0.012, 0.012): ball(P(0.042, sd, 0.128), 0.012, (1, 1, 1), 3.0)
    # front legs, straight down to neat round paws
    for sd in (-0.011, 0.011):
        cap(P(0.026, sd, 0.08), P(0.03, sd, 0.008), 0.009, 2.5)
        ball(P(0.035, sd, 0.006), 0.0105, (1, 1, 1), 2.5)
    # back foot showing in front of the haunch
    ball(P(0.006, 0.018, 0.007), 0.012, (1, 1, 1))
    # tail: from the rump round the front of the paws
    pts = [P(-0.05, 0.0, 0.014), P(-0.045, 0.026, 0.008), P(-0.015, 0.042, 0.007), P(0.02, 0.04, 0.007), P(0.05, 0.026, 0.009)]
    for a, b in zip(pts, pts[1:]): cap(a, b, 0.0085, 2.5)
    mb.materials.append(fur)
    # ears: two pointed cones on top of the head, tipped slightly forward and apart
    import bmesh
    parts = [o]
    for sd in (-1, 1):
        me = bpy.data.meshes.new(name + '_ear'); bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.0115 * s, radius2=0.0008 * s, depth=0.019 * s)
        bm.to_mesh(me); bm.free(); me.materials.append(fur)
        e = bpy.data.objects.new(name + '_ear', me); bpy.context.scene.collection.objects.link(e)
        e.location = Vector(base) + P(0.027, sd * 0.016, 0.156) * s
        ax = (up + t * 0.08 + d * sd * 0.38).normalized()
        e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax)
        parts.append(e)
    return parts
