"""Build Sunvault in Blender. All dimensions below use the same 0.01 scale."""

import json
import math
from math import cos, pi, sin
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Quaternion, Vector

w = work = Path(__file__).parent
if not bpy.app.background:
    raise RuntimeError("Run build.py from a terminal in a separate Blender process")
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.name = "Sunvault Scorpion"
s.view_layers[0].name = "Assembly"
bpy.context.preferences.filepaths.save_version = 0


def collection(n):
    c = bpy.data.collections.new(n)
    s.collection.children.link(c)
    return c


parent = collection("01 · Carapace assembly")
rigcol = collection("02 · Rig")
stage = collection("03 · Render studio")
r = bpy.data.objects.new("Sunvault · Pose Rig", bpy.data.armatures.new("Scorpion skeleton"))
r.data.display_type = "OCTAHEDRAL"
r.show_in_front = False
rigcol.objects.link(r)
sides = [(1, "L"), (-1, "R")]
joints = {}
iks = []


def bone(n, h, t, p="Body", deform=True):
    assert n not in joints
    joints[n] = (Vector(h), Vector(t), p, deform)
    return n


bone("ROOT", (0, 0, 0), (0, -82, 0), None, False)
bone("Body", (0, 60, 128), (0, -76, 128), "ROOT")
bone("Head", (0, -98, 135), (0, -211, 116))
bone("Rump", (0, 106, 135), (0, 218, 136))


def section(name):
    global group
    group = bpy.data.collections.new(name)
    parent.children.link(group)


def P(x, y, z):
    return Vector((x * 0.01, y * 0.01, z * 0.01))


T = "Tide"
D = "Deep"
B = "Ridge"
G = "Sun"
F = "Crown"
OCHRE = "Ochre"
J = "Joint"
K = "Claw"
N = "Socket"
E = "Lumen"
pal = {
    k: tuple((x / 255) ** 2.2 for x in v[:3])
    for k, v in {
        "Tide": (9, 93, 104, 0.4),
        "Deep": (8, 70, 80, 0.47),
        "Ridge": (13, 158, 165, 0.35),
        "Sun": (235, 145, 15, 0.39),
        "Crown": (250, 170, 22, 0.38),
        "Ochre": (174, 91, 9, 0.47),
        "Joint": (32, 30, 31, 0.55),
        "Claw": (49, 49, 53, 0.5),
        "Socket": (16, 14, 16, 0.47),
    }.items()
}
pal[E] = (1.0, 0.28, 0.002)
mat_cache = {}
normal_img = bpy.data.images.load(str(work / "sun-normal.png"), check_existing=True)
normal_img.colorspace_settings.name = "Non-Color"
normal_img.pack()


def mat(role):
    if role in mat_cache:
        return mat_cache[role]
    m = bpy.data.materials.new("Sunvault · " + role)
    m.use_nodes = True
    m.diffuse_color = (*pal[role], 1.0)
    n = m.node_tree.nodes
    link = m.node_tree.links.new
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = m.diffuse_color
    if role == E:
        b.inputs["Roughness"].default_value = 0.40
        b.inputs["Emission Color"].default_value = m.diffuse_color
        b.inputs["Emission Strength"].default_value = 6.9
    else:
        uv = n.new("ShaderNodeUVMap")
        uv.uv_map = "Square stud UV"
        uv.location = (-910, 40)
        for k, role_to_input in enumerate(("color", "roughness", "normal")):
            tex = n.new("ShaderNodeTexImage")
            tex.location = (-680, 100 - 265 * k)
            tex.extension = "REPEAT"
            tex.label = "Original square-stud " + role_to_input
            if role_to_input == "normal":
                tex.image = normal_img
            else:
                tex.image = bpy.data.images.load(
                    str(work / f"sun-{role.replace(' ', '-')}-{role_to_input}.png")
                )
                if role_to_input == "roughness":
                    tex.image.colorspace_settings.name = "Non-Color"
                tex.image.pack()
            link(uv.outputs["UV"], tex.inputs["Vector"])
            if role_to_input == "color":
                link(tex.outputs["Color"], b.inputs["Base Color"])
            elif role_to_input == "roughness":
                link(tex.outputs["Color"], b.inputs["Roughness"])
            else:
                nm = n.new("ShaderNodeNormalMap")
                nm.uv_map = "Square stud UV"
                nm.location = (-335, -390)
                nm.inputs["Strength"].default_value = 1.14
                link(tex.outputs["Color"], nm.inputs["Color"])
                link(nm.outputs["Normal"], b.inputs["Normal"])
        b.inputs["Specular IOR Level"].default_value = 0.155
        if role == T:
            b.inputs["Coat Weight"].default_value = 0.026
            b.inputs["Coat Roughness"].default_value = 0.40
    mat_cache[role] = m
    return m


def make_mesh(name, vv, ff, roles, bone, pitch=12.5):
    co = [P(*v) for v in vv]
    off = sum(co, Vector()) / len(co)
    data = bpy.data.meshes.new(name)
    data.from_pydata([v - off for v in co], [], ff)
    if isinstance(roles, str):
        roles = [roles] * len(ff)
    labels = list(dict.fromkeys(roles))
    for key in labels:
        data.materials.append(mat(key))
    for f, key in zip(data.polygons, roles):
        f.material_index = labels.index(key)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges), name
    assert min(f.calc_area() for f in bm.faces) > 1.0e-9, name
    bm.to_mesh(data)
    bm.free()
    data.update()
    ob = bpy.data.objects.new(name, data)
    group.objects.link(ob)
    ob.parent = r
    ob.location = off
    ob.modifiers.new("Body rig", "ARMATURE").object = r
    for i, pt in enumerate(vv):
        wg = {bone: 1.0} if isinstance(bone, str) else bone(*pt)
        for b, value in wg.items():
            if value > 0:
                (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add(
                    [i], float(value), "REPLACE"
                )
    uv = data.uv_layers.new(name="Square stud UV")
    for f in data.polygons:
        axis = np.argmax(np.abs(f.normal))
        for j in f.loop_indices:
            x, y, z = co[data.loops[j].vertex_index]
            u, t = ((y, z), (x, z), (x, y))[axis]
            uv.data[j].uv = (u * 100 / pitch + 0.5, t * 100 / pitch + 0.5)
    return ob


def loft(name, rings, m, bone, pitch=12.5, caps=None):
    v = sum([list(e) for e in rings], [])
    a = len(rings[0])
    assert all(len(e) == a for e in rings)
    f = []
    colors = []
    for i in range(len(rings) - 1):
        for j in range(a):
            k = (j + 1) % a
            f.append([i * a + j, i * a + k, (i + 1) * a + k, (i + 1) * a + j])
            colors.append(m if isinstance(m, str) else m(i, j))
    f.extend([list(range(a))[::-1], list(range(len(v) - a, len(v)))])
    colors.extend(caps or [colors[0], colors[-1]])
    return make_mesh(name, v, f, colors, bone, pitch)


def ring(n, exp=0.75, off=0):
    def sq(t):
        return math.copysign(abs(t) ** exp, t)

    return [(sq(cos((i + off) * 2 * pi / n)), sq(sin((i + off) * 2 * pi / n))) for i in range(n)]


def Y(name, rows, m, bone, n=12, e=0.75, pitch=13, angle=0):
    return loft(
        name,
        [[(x + a * i, y, z + b * j) for i, j in ring(n, e, angle)] for y, x, z, a, b in rows],
        m,
        bone,
        pitch,
    )


def Z(name, rows, m, bone, n=12, e=0.78, pitch=12, angle=0):
    return loft(
        name,
        [[(x + a * i, y + b * j, z) for i, j in ring(n, e, angle)] for z, x, y, a, b in rows],
        m,
        bone,
        pitch,
    )


V = Vector


def tube(
    n, rows, m, k, count=8, e=0.82, pitch=13, ref=(1, 0, 0), angle=0.5, axes=None, follow=True
):
    centers = [V(p[:3]) for p in rows]
    rings = []
    for i, (p, c) in enumerate(zip(rows, centers)):
        axis = (centers[min(i + 1, len(rows) - 1)] - centers[max(i - 1, 0)]).normalized()
        if axes and axes[i] is not None:
            axis = V(axes[i]).normalized()
        u = axis.cross(V(ref)).normalized()
        assert u.length > 0.1, n
        t = u.cross(axis)
        rings.append([c + t * x * p[3] + u * y * p[-1] for x, y in ring(count, e, angle)])
    ob = loft(n, rings, m, k, pitch)
    if follow:
        # Keep local square rows parallel to the axis of each armored section.
        uv = ob.data.uv_layers.active.data
        for f in ob.data.polygons:
            spans = list(f.vertices)
            if len(spans) != 4:
                continue
            ids = sorted(set(v // count for v in spans))
            if len(ids) != 2:
                continue
            i, j = ids
            a, b = sorted(set(v % count for v in spans))
            if b - a > 1:
                a, b = b, a
            width = ((rings[i][a] - rings[i][b]).length + (rings[j][a] - rings[j][b]).length) * 0.5
            z = sum((centers[h + 1] - centers[h]).length for h in range(i))
            dz = ((rings[i][a] - rings[j][a]).length + (rings[i][b] - rings[j][b]).length) * 0.5
            for loop, v in zip(f.loop_indices, spans):
                uv[loop].uv = (
                    0.5 + (0.5 if v % count == b else -0.5) * width / pitch,
                    0.5 + (z + dz * (v // count - i)) / pitch,
                )
    return ob


def link(n, a, b, rows, m, k, ref=(0, 0, 1), count=8, e=0.77, pitch=13):
    a = V(a)
    b = V(b)
    return tube(n, [(*a.lerp(b, h), *size) for h, *size in rows], m, k, count, e, pitch, ref)


def band(n, a, b, t, rad, wide, k, c=G, ref=(0, 0, 1), count=8, pitch=12):
    u = wide / (V(a) - V(b)).length * 0.5
    link(
        n,
        a,
        b,
        [(t - u, rad * 0.928), (t - 0.73 * u, rad), (t + 0.73 * u, rad), (t + u, rad * 0.93)],
        c,
        k,
        ref,
        count,
        0.8,
        pitch,
    )


def ball(n, at, radius, k, c=J):
    x, y, z = at
    Z(
        n,
        [
            (z + radius * t, x, y, radius * q, radius * q)
            for t, q in [(-0.96, 0.36), (-0.58, 0.85), (0, 1), (0.58, 0.85), (0.96, 0.36)]
        ],
        c,
        k,
        8,
        0.88,
        12,
        0.5,
    )


section("01 · Sternum and body")
Y(
    "Central carapace",
    [
        (-149, 0, 135, 75, 52),
        (-107, 0, 136, 102, 61),
        (-36, 0, 143, 119, 70),
        (68, 0, 144, 126, 68),
        (139, 0, 146, 116, 61),
        (191, 0, 146, 105, 52),
        (223, 0, 147, 75, 45),
    ],
    D,
    "Body",
    12,
    0.7,
    14,
)
Y(
    "Frontal cephalothorax",
    [
        (-236, 0, 102, 20, 20),
        (-212, 0, 113, 61, 38),
        (-170, 0, 120, 84, 50),
        (-120, 0, 131, 98, 52),
        (-98, 0, 133, 80, 43),
    ],
    J,
    "Head",
    12,
    0.62,
    12.5,
)
for i, (a, b, front_width, h) in enumerate(
    [(-140, -48, 77, 98), (-48, 42, 102, 106), (42, 132, 106, 99), (132, 211, 99, 62)]
):
    k = "Body" if i < 3 else "Rump"
    Y(
        "Sternite " + str(i + 1),
        [
            (a, 0, 99, front_width * 0.89, 30),
            (a + 9, 0, 97, front_width, 37),
            ((a + b) / 2, 0, 93, (front_width + h) * 0.51, 41),
            (b - 4, 0, 99, h, 40),
            (b + 3, 0, 109, h * 0.84, 31),
        ],
        lambda i, j: G if j in (6, 7, 8, 9) else OCHRE,
        k,
        10,
        0.67,
        14,
        0.5,
    )
section("02 · Walking limbs")
# Outward spreading stance. Each tip has a small flat contact patch.
for q, side in sides:
    for i, (y, hy, kx, ky, kz, fx, fy) in enumerate(
        [
            (-98, 131, 164, -112, 170, 218, -151),
            (-19, 136, 209, -31, 193, 322, -73),
            (65, 136, 233, 93, 187, 346, 86),
            (151, 134, 248, 224, 180, 349, 247),
        ]
    ):
        a = (q * 92, y, hy)
        b = (q * kx, ky, kz)
        c = (q * fx, fy, 0)

        def between(t, dx=0, dz=0):
            return tuple(V(b).lerp(V(c), t) + V((q * dx, 0, dz)))

        d = between(0.79, 6)
        tag = f"{i + 1:02d}.{side}"
        k = bone("Femur." + tag, a, b)
        tibia = bone("Tibia." + tag, b, d, k)
        foot = bone("Tip." + tag, d, c, tibia)
        ctrl = bone("CTRL.Step." + tag, d, c, "ROOT", False)
        iks.append((k, tibia, foot, ctrl))
        ball("Leg socket " + tag, a, 31, "Body")
        link("Coxa " + tag, a, b, [(-0.03, 23), (0.22, 26), (0.34, 20), (0.46, 19)], J, k)
        link(
            "Upper leg " + tag,
            a,
            b,
            [(0.25, 21), (0.32, 26), (0.73, 28), (0.965, 29), (1.11, 25)],
            T,
            k,
        )
        ball("Knee " + tag, b, 25.5, k, T)
        ps = [
            (*between(t, bx), rr)
            for t, bx, rr in [
                (0.04, 1, 25),
                (0.123, 4, 26),
                (0.32, 11, 27),
                (0.49, 12, 24),
                (0.66, 9, 21),
                (0.80, 6, 18),
            ]
        ]
        tube(
            "Lower leg " + tag, ps, lambda i, j: J if i == 0 else T, tibia, 8, 0.74, 12.5, (0, 1, 0)
        )
        band(
            "Upper fetter " + tag,
            between(0, 0),
            between(0.38, 14),
            0.415,
            29,
            22,
            tibia,
            F,
            ref=(0, 1, 0),
        )
        band(
            "Lower fetter " + tag,
            between(0.43, 13),
            between(0.83, 6),
            0.395,
            24,
            21,
            tibia,
            G,
            ref=(0, 1, 0),
        )
        tip = []
        for t, rr in [(0.74, 14), (0.79, 17), (0.98, 7.7), (1, 6)]:
            x, y, z = between(t, 6 * (1 - t) / 0.21)
            tip.append((z, x, y, rr, rr))
        Z("Walking point " + tag, tip, K, foot, 8, 0.78, 12, 0.5)
section("03 · Pedipalps")
for q, side in sides:
    a = (q * 69, -154, 114)
    b = (q * 143, -187, 112)
    c = (q * 201, -226, 119)
    d = (q * 261, -278, 110)
    k = bone("Arm." + side, a, b, "Body")
    wrist = bone("Wrist." + side, b, c, k)
    p = bone("Pincer." + side, c, d, wrist)
    thumb = bone("Thumb." + side, (q * 239, -260, 109), (q * 164, -303, 82), p)
    ball("Pedipalp socket " + side, a, 32, "Body", N)
    link("Arm hinge " + side, a, b, [(-0.12, 20), (0.33, 26), (0.56, 24), (1.09, 25)], J, k)
    band("Arm torque " + side, a, b, 0.48, 27, 17, k)
    link("Upper pedipalp " + side, a, b, [(0.59, 27), (0.69, 30), (0.94, 32), (1.06, 28)], T, k)
    ball("Arm ball " + side, b, 28, k)
    link("Forearm " + side, b, c, [(-0.03, 27), (0.06, 33), (0.61, 35), (0.71, 31)], T, wrist)
    link("Wrist " + side, b, c, [(0.58, 27), (0.84, 34), (1.33, 33), (1.53, 24)], K, wrist)
    ball("Pincer wrist ball " + side, c, 31, wrist, J)

    def pair(name, rows, col, k, n=10, e=0.76, ang=0.5):
        return tube(
            name + " " + side,
            [(q * x, y, z, r, h) for x, y, z, r, h in rows],
            col,
            k,
            n,
            e,
            13,
            (0, 0, 1),
            ang,
            axes=[
                (q * (b[0] - a[0]), b[1] - a[1], 0)
                for a, b in zip([rows[0]] + rows[:-1], rows[1:] + rows[-1:])
            ],
            follow=False,
        )

    pair(
        "Palm",
        [
            (215, -238, 116, 35, 31),
            (235, -246, 120, 49, 46),
            (265, -259, 115, 53, 58),
            (289, -280, 105, 52, 63),
            (295, -302, 94, 46, 50),
        ],
        G,
        p,
        8,
        0.68,
    )
    pair(
        "Scimitar",
        [
            (288, -278, 89, 40, 46),
            (302, -312, 76, 45, 46),
            (301, -350, 57, 41, 45),
            (283, -383, 45, 38, 40),
            (254, -406, 37, 34, 32),
            (212, -414, 30, 28, 25),
            (177, -412, 23, 19, 18),
            (143, -405, 16, 10, 10),
            (108, -394, 11, 1.5, 1.2),
        ],
        G,
        p,
        10,
        0.75,
        0,
    )
    pair(
        "Movable finger",
        [
            (259, -262, 111, 28, 24),
            (230, -271, 112, 27, 25),
            (201, -282, 107, 21, 19),
            (165, -300, 97, 10, 10),
            (161, -304, 94, 8, 7),
        ],
        G,
        thumb,
        8,
        0.62,
    )
section("04 · Metasoma")
ts = [(0, 208, 149), (0, 379, 250), (0, 340, 352), (0, 183, 445), (0, 22, 462), (0, -37, 450)]
prev = "Rump"
for i, (a, b, rad, bend) in enumerate(
    zip(ts, ts[1:], [63, 55, 49, 43], [(0, 22, -21), (0, 12, 2), (0, 8, 13), (0, 0, 8)])
):
    k = bone("Tail.%02d" % (i + 1), a, b, prev)
    ball("Tail hinge " + str(i + 1), a, rad * 0.75, prev)

    def point(t, rr):
        return (*V(a).lerp(V(b), t) + V(bend) * (4 * t * (1 - t)), rad * rr)

    tube(
        "Dark membranes " + str(i + 1),
        [point(t, rr) for t, rr in [(-0.12, 0.67), (0.04, 0.75), (0.18, 0.76), (0.44, 0.72)]],
        J,
        k,
        10,
        0.85,
        13,
    )
    u = 21 / (V(a) - V(b)).length
    tube(
        "Golden joint " + str(i + 1),
        [
            point(0.105 + t * u, rr)
            for t, rr in [(-0.52, 0.799), (-0.38, 0.86), (0.38, 0.86), (0.52, 0.81)]
        ],
        F,
        k,
        10,
        0.82,
        13,
    )
    tube(
        "Tail armor " + str(i + 1),
        [
            point(t, rr)
            for t, rr in [(0.238, 0.74), (0.291, 1), (0.69, 1.04), (0.877, 0.88), (0.918, 0.75)]
        ],
        T,
        k,
        10,
        0.81,
        13,
    )
    prev = k
k = bone("Telson", ts[4], (0, -142, 421), prev)
tube(
    "Black sting coupling",
    [(0, 45, 459, 27), (0, 11, 458, 29), (0, -12, 456, 36), (0, -39, 448, 38), (0, -56, 439, 28)],
    K,
    k,
    10,
    0.7,
    13,
)
band("Terminal torque", ts[4], ts[5], 0.17, 32, 16, k, F, (1, 0, 0), 10)
tube(
    "Hooked sting",
    [
        (0, -28, 451, 29, 33),
        (0, -56, 444, 43, 45),
        (0, -107, 432, 40, 44),
        (0, -155, 405, 32, 36),
        (0, -179, 382, 22, 24),
        (0, -186, 360, 14, 16),
        (0, -181, 339, 6, 7),
        (0, -168, 320, 1, 1),
    ],
    G,
    k,
    10,
    0.88,
    13,
)

section("05 · Dorsal shields")
for i, (y1, y2, width1, width2, z1, z2) in enumerate(
    [(-141, -27, 105, 118, 214, 219), (-35, 78, 126, 123, 239, 235), (73, 199, 131, 108, 253, 221)]
):
    k = ["Body", "Body", "Rump"][i]
    rows = []
    for t, wf, h in [
        (0, 0.942, -6),
        (0.04, 1, 0),
        (0.54, 0.998, 1),
        (0.92, 0.99, 0),
        (1, 0.912, -14),
    ]:
        y = y1 + (y2 - y1) * t
        width = wf * (width1 + (width2 - width1) * t)
        top = h + z1 + (z2 - z1) * t
        row = []
        for a, b in [
            (0, 0),
            (0.56, -6),
            (0.91, -20),
            (1, -31),
            (0.925, -83),
            (0.71, -101),
            (-0.71, -101),
            (-0.925, -83),
            (-1, -31),
            (-0.91, -20),
            (-0.56, -6),
        ]:
            row.append((a * width, y + abs(a) * 6 - (max(0, -b - 31)) * 0.065, top + b))
        rows.append(row)
    loft(
        "Shield " + str(i + 1),
        rows,
        lambda i, j: B
        if i == 0 and j in (0, 1, 2, 8, 9, 10)
        else (D if j in (4, 5, 6) or i == 3 else T),
        k,
        14,
        [D, D],
    )
section("06 · Visor and mandibles")


def face_y(x):
    return -248 + abs(x) * 0.78


def face_z(x):
    return 110 + abs(x) * 0.72


def wedge(name, profile, color):
    rows = []
    for x in [-85, -67, -39, 0, 39, 67, 85]:
        y = face_y(x)
        z = face_z(x)
        rows.append([(x, yy(x, y, z), zz(x, y, z)) for yy, zz in profile])
    return loft(name, rows, color, "Head", 13)


wedge(
    "Swept forehead",
    [
        (lambda x, y, z: y + 1, lambda x, y, z: z + 24),
        (lambda x, y, z: y * 0.75 - 33, lambda x, y, z: 167 + 0.29 * abs(x)),
        (lambda x, y, z: -154 + 0.14 * abs(x), lambda x, y, z: 200 - 0.062 * abs(x)),
        (lambda x, y, z: -108, lambda x, y, z: 205 - 0.145 * abs(x)),
        (lambda x, y, z: -102, lambda x, y, z: 143),
        (lambda x, y, z: y + 12, lambda x, y, z: z + 4),
    ],
    T,
)
wedge(
    "Sun chevron",
    [
        (lambda x, y, z: y - 4, lambda x, y, z: z - 3),
        (lambda x, y, z: y - 9, lambda x, y, z: z + 17),
        (lambda x, y, z: y - 2, lambda x, y, z: z + 28),
        (lambda x, y, z: y + 17, lambda x, y, z: z + 24),
        (lambda x, y, z: y + 24, lambda x, y, z: z - 3),
    ],
    lambda i, j: F if j in (1, 2) else G,
)
for q, side in sides:

    def gem(n, pts, extr, m, depth):
        cx = sum(a for a, b in pts) / len(pts)
        cz = sum(b for a, b in pts) / len(pts)
        rows = []
        for scale, o in extr:
            sec = []
            for x, z in pts:
                x = cx + (x - cx) * scale
                z = cz + (z - cz) * scale
                sec.append((x * q, face_y(x) + depth + o, z))
            rows.append(sec)
        loft(n + " " + side, rows, m, "Head", 11)

    gem(
        "Cheek",
        [(4, 115), (79, 169), (81, 108), (57, 85), (11, 80)],
        [(0.88, -1), (1, 4), (0.93, 34)],
        J,
        3,
    )
    gem(
        "Black orbit",
        [(10, 116), (71, 158), (64, 120), (52, 109), (22, 102)],
        [(0.86, -5), (1, -1), (0.9, 11)],
        N,
        0,
    )
    gem(
        "Amber eye",
        [(20, 117), (61, 146), (55, 121), (48, 114), (25, 110)],
        [(0.86, -3), (1, 0), (0.96, 6)],
        E,
        -7,
    )
    gem(
        "Upper jaw",
        [(2, 104), (19, 105), (17, 76), (6, 75)],
        [(0.85, -2), (1, 3), (0.93, 22)],
        K,
        10,
    )
    k = bone("Mandible." + side, (q * 39, -201, 94), (q * 20, -254, 55), "Head")
    tube(
        "Fang " + side,
        [
            (q * x, y, z, a, h)
            for x, y, z, a, h in [
                (38, -196, 97, 12, 14),
                (42, -221, 86, 13, 14),
                (43, -233, 74, 12, 12),
                (35, -245, 58, 8, 8),
                (20, -253, 44, 1.3, 1.3),
            ]
        ],
        K,
        k,
        8,
        0.75,
        10,
    )


def edge_finish(m, rd):
    tree = m.node_tree
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")

    def plug(t, name, loc):
        n = tree.nodes.new(t)
        n.label = name
        n.location = loc
        return n

    normal = bs.inputs["Normal"].links[0].from_socket
    # Cycles micro radius for the individual face edges
    bend = plug("ShaderNodeBevel", "Polished chamfer", (-50, -380))
    bend.inputs["Radius"].default_value = rd
    bend.samples = 5
    tree.links.new(normal, bend.inputs["Normal"])
    tree.links.new(bend.outputs["Normal"], bs.inputs["Normal"])
    col = bs.inputs["Base Color"].links[0].from_socket
    ao = plug("ShaderNodeAmbientOcclusion", "Contact occlusion", (-305, 330))
    ao.inputs["Distance"].default_value = 0.225
    ao.samples = 6
    mul = plug("ShaderNodeMixRGB", "Joints and recesses", (-40, 300))
    mul.inputs[0].default_value = 0.78
    mul.blend_type = "MULTIPLY"
    tree.links.new(col, mul.inputs[1])
    tree.links.new(ao.outputs["Color"], mul.inputs[2])
    tree.links.new(mul.outputs[0], bs.inputs["Base Color"])
    bs.location = (235, 30)
    next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").location = (539, 30)


for key in [T, D, B, G, F, OCHRE, J, K, N]:
    edge_finish(mat(key), 0.011)

s.render.engine = "CYCLES"
s.cycles.use_denoising = True
s.cycles.max_bounces = 4
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_mode = "RGBA"
s.view_settings.view_transform = "Standard"
s.view_settings.exposure = -1.25
s.world = bpy.data.worlds.new("White studio")
s.world.use_nodes = True
tree = s.world.node_tree
mix = tree.nodes.new("ShaderNodeMixShader")
back = tree.nodes.new("ShaderNodeBackground")
back.inputs["Strength"].default_value = 45
tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.91, 0.99, 1)
tree.nodes["Background"].inputs["Strength"].default_value = 0.305
lp = tree.nodes.new("ShaderNodeLightPath")
tree.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
tree.links.new(tree.nodes["Background"].outputs[0], mix.inputs[1])
tree.links.new(back.outputs[0], mix.inputs[2])
tree.links.new(mix.outputs[0], tree.nodes["World Output"].inputs[0])


def light(n, co, power, size, col=(1.0, 0.97, 0.955), aim=(0, 0, 1.7)):
    o = bpy.data.objects.new(n, bpy.data.lights.new(n, type="AREA"))
    stage.objects.link(o)
    o.location = co
    o.rotation_euler = (V(aim) - V(co)).to_track_quat("-Z", "Y").to_euler()
    o.data.energy = power
    o.data.size = size
    o.data.color = col


light("Key", (2.4, -4.2, 9), 1350, 3.7)
light("Fill", (-4, -5, 4.3), 340, 4.8)
light("Rim", (-3, 3, 6.5), 880, 4.5, (0.85, 0.93, 1))
light("Underside", (6, 1, 2.1), 223, 5)
light("Claw fill", (-1, -5, 0.75), 82, 5)
light("Soft bounce", (-2, 0, -3.5), 238, 5)


def camera(name, center, dir, sc):
    ob = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    stage.objects.link(ob)
    v = Vector(dir).normalized()
    ob.location = Vector(center) + v * 20
    ob.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler()
    ob.data.type = "ORTHO"
    ob.data.ortho_scale = sc
    return ob


s.camera = camera("Hero", (0, -0.27, 2.14), (0.505, -0.86, 0.176), 9.87)
camera("Left", (0, 0, 2.53), (1, 0, 0), 9.8)
camera("Right", (0, -0.18, 2.48), (-1, 0, 0), 9.8)
camera("Front", (0, 0, 2.48), (0, -1, 0), 8.31)
camera("Back", (0, 0, 2.48), (0, 1, 0), 8.5)
camera("Top", (0, 0, 0), (0, 0, 1), 9.86)
camera("Under", (0, 0, 0), (0, 0, -1), 9.86)
bpy.context.view_layer.update()
print(
    "Total components",
    len(parent.all_objects),
    sum(len(o.data.vertices) for o in parent.all_objects),
    flush=True,
)
# Camera-only contact plane with white ambient occlusion falloff.
meshplane = bpy.data.meshes.new("Soft contact shadow")
meshplane.from_pydata(
    [(-30, -30, -0.001), (30, -30, -0.001), (30, 30, -0.001), (-30, 30, -0.001)], [], [(0, 1, 2, 3)]
)
ground = bpy.data.objects.new("Floor shadow catcher", meshplane)
stage.objects.link(ground)
ground.hide_select = True
ground.visible_diffuse = ground.visible_glossy = ground.visible_shadow = (
    ground.visible_transmission
) = False
ground.display_type = "WIRE"
matfloor = bpy.data.materials.new("Soft shadow on paper")
matfloor.use_nodes = True
fnt = matfloor.node_tree
ao = fnt.nodes.new("ShaderNodeAmbientOcclusion")
ao.samples = 20
ao.inputs["Distance"].default_value = 1.85
light = fnt.nodes.new("ShaderNodeEmission")
light.inputs["Strength"].default_value = 2**-s.view_settings.exposure * 1.007
mathn = fnt.nodes.new("ShaderNodeMath")
mathn.operation = "POWER"
mathn.inputs[1].default_value = 0.91
fnt.links.new(ao.outputs["AO"], mathn.inputs[0])
fnt.links.new(mathn.outputs[0], light.inputs[0])
fnt.links.new(
    light.outputs[0], fnt.nodes.get("World Output", fnt.nodes.get("Material Output")).inputs[0]
)
meshplane.materials.append(matfloor)

# Independent rigid shells, one carrying joint per vertex.
ground.hide_render = True
bpy.context.view_layer.objects.active = r
r.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
for name, (a, b, par, deform) in joints.items():
    bn = r.data.edit_bones.new(name)
    bn.head = P(*a)
    bn.tail = P(*b)
    if par:
        bn.parent = r.data.edit_bones[par]
    bn.use_deform = deform
bpy.ops.object.mode_set(mode="OBJECT")
bins = {
    n: r.data.collections.new(n)
    for n in ("Body and face", "Walk controls", "Leg links", "Pincers", "Tail")
}
for pb in r.pose.bones:
    n = pb.name
    cls = (
        "Walk controls"
        if n.startswith("CTRL")
        else "Leg links"
        if n.startswith(("Femur", "Tibia", "Tip"))
        else "Pincers"
        if n.startswith(("Arm", "Wrist", "Pincer", "Thumb"))
        else "Tail"
        if n.startswith(("Tail", "Telson"))
        else "Body and face"
    )
    bins[cls].assign(pb.bone)
    pb.bone.color.palette = {
        "Body and face": "THEME04",
        "Walk controls": "THEME03",
        "Leg links": "THEME13",
        "Pincers": "THEME09",
        "Tail": "THEME02",
    }[cls]
    pb.ik_stretch = 0
    pb.rotation_mode = "QUATERNION"
for hi, lo, tip, ctrl in iks:
    con = r.pose.bones[lo].constraints.new("IK")
    con.target = r
    con.subtarget = ctrl
    con.chain_count = 2
    con.use_stretch = False
    con.iterations = 100
    con = r.pose.bones[tip].constraints.new("COPY_ROTATION")
    con.target = r
    con.subtarget = ctrl
bpy.context.view_layer.update()
s.render.fps = 24
s.frame_start = 1
s.frame_end = 96
maxerr = max((pb.head - pb.bone.head_local).length for pb in r.pose.bones)
print("Neutral joint deviation", maxerr, flush=True)
assert maxerr < 0.001


def access(n, frame, dx=0, dy=0, dz=0, tx=0, ty=0, tz=0):
    p = r.pose.bones[n]
    rest = p.bone.matrix_local.to_quaternion()
    rot = (
        Quaternion((0, 0, 1), math.radians(dz))
        @ Quaternion((0, 1, 0), math.radians(dy))
        @ Quaternion((1, 0, 0), math.radians(dx))
    )
    p.rotation_quaternion = rest.inverted() @ rot @ rest
    p.keyframe_insert(data_path="rotation_quaternion", frame=frame, group=n)
    if n == "Body":
        p.location = rest.inverted() @ V((tx, ty, tz))
        p.keyframe_insert(data_path="location", frame=frame, group=n)


for frame in (1, 7, 13, 19, 25, 31, 37, 41, 45, 48, 51, 54, 58, 62, 67, 73, 79, 85, 91, 97):
    t = 2 * math.pi * (frame - 1) / 96
    rise = 0.5 - 0.5 * cos(t)
    nod = sin(t) * rise

    def pulse(center, w):
        return 0.5 + 0.5 * cos(pi * min(1, abs((frame - center) / w)))

    unlock = pulse(40, 13)
    snap = pulse(51, 5)
    recoil = pulse(58, 9)
    access(
        "Body", frame, -0.44 * rise, 0.46 * nod, 0.45 * nod, 0.026 * nod, 0.018 * rise, 0.069 * rise
    )
    access("Rump", frame, 0.62 * rise)
    access("Head", frame, -2.9 * rise + 2.1 * snap, 1.3 * nod, -4.2 * nod)
    for q, side in sides:
        access(
            "Arm." + side,
            frame,
            -3.3 * rise + q * 0.9 * nod,
            0,
            q * (3.55 * rise + 1.7 * unlock - 1.4 * snap),
        )
        access("Wrist." + side, frame, -2 * rise + q * 0.7 * nod, q * 1.3 * rise, -q * 0.9 * rise)
        access(
            "Pincer." + side,
            frame,
            2.1 * rise + 0.93 * snap,
            -q * 0.95 * rise,
            -q * (1.8 * unlock + 1.4 * snap),
        )
        access(
            "Thumb." + side,
            frame,
            -4 * unlock + 4 * snap,
            0,
            q * (-7 * unlock + 18 * snap - 3 * recoil),
        )
        access(
            "Mandible." + side,
            frame,
            3 * unlock - 3 * snap,
            0,
            q * (7.2 * unlock - 7 * snap + 3.2 * recoil),
        )
    for i, n in enumerate(["Tail.01", "Tail.02", "Tail.03", "Tail.04", "Telson"]):
        access(
            n,
            frame,
            [-1.65, -1.45, 1.05, 2.5, 1.15][i] * rise + nod * 0.6 - 0.7 * pulse(49 + i * 2, 12),
            [2.25, 1.35, 1.0, -0.6, -0.94][i] * nod,
            (0.85 + i * 0.28) * nod,
        )
action = r.animation_data.action
action.name = "Sunvault · Watchful idle"
action.use_fake_user = True
s.frame_set(1)
bpy.context.view_layer.update()
print("Rigged", len(joints), len(iks), flush=True)


def checks():
    footerror = 0.0
    bendmin = 1.0
    bottom = 0.0
    for f in list(range(1, 98, 2)) + [48, 50, 52, 54]:
        s.frame_set(f)
        bpy.context.view_layer.update()
        for hi, lo, tip, ctrl in iks:
            p = r.pose.bones[tip]
            target = r.pose.bones[ctrl]
            footerror = max(footerror, (p.tail - target.tail).length, (p.head - target.head).length)
            bendmin = min(
                bendmin,
                r.pose.bones[hi]
                .vector.normalized()
                .dot(
                    (
                        r.pose.bones[hi].bone.tail_local - r.pose.bones[hi].bone.head_local
                    ).normalized()
                ),
            )
        for o in parent.all_objects:
            if o.name.startswith("Scimitar"):
                posed = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
                bottom = min(bottom, min((o.matrix_world @ v.co).z for v in posed.data.vertices))
    print("Toe contact, leg direction, pincer bottom", footerror, bendmin, bottom, flush=True)
    assert footerror < 0.0001 and bendmin > 0.95 and bottom >= -0.001
    s.frame_set(1)


checks()
bpy.ops.wm.save_as_mainfile(filepath=str(w / "source.blend"))


# Reuse the source transforms and UVs to construct the skinned game layer.
s = bpy.context.scene
editable = s.view_layers["Assembly"]
bpy.context.window.view_layer = editable
bpy.context.view_layer.update()
components = bpy.data.collections["01 · Carapace assembly"]
rig = s.objects["Sunvault · Pose Rig"]
pos = []
faces = []
source_uv = []
slots = []
material_ids = []
weights = {}
for ob in components.all_objects:
    if ob.type != "MESH":
        continue
    data = ob.data
    offset = len(pos)
    pos.extend(tuple(ob.matrix_world @ v.co) for v in data.vertices)
    uv_layer = data.uv_layers.active
    assert uv_layer is not None, ob.name
    for f in data.polygons:
        mat = data.materials[f.material_index]
        if mat.name not in slots:
            slots.append(mat.name)
        faces.append(tuple(offset + v for v in f.vertices))
        source_uv.append([tuple(uv_layer.data[i].uv) for i in f.loop_indices])
        material_ids.append(slots.index(mat.name))
    for v in data.vertices:
        for vg in v.groups:
            weights.setdefault(ob.vertex_groups[vg.group].name, []).append(
                (v.index + offset, vg.weight)
            )

game_col = bpy.data.collections.new("04 · Atlas game mesh")
s.collection.children.link(game_col)
mesh = bpy.data.meshes.new("Sunvault Scorpion · Single skinned mesh")
mesh.from_pydata(pos, [], faces)
mesh.update()
ob = bpy.data.objects.new("Sunvault Scorpion · Atlas asset", mesh)
game_col.objects.link(ob)
print(slots, flush=True)
for mat in slots:
    mesh.materials.append(bpy.data.materials[mat])
for f, i in zip(mesh.polygons, material_ids):
    f.material_index = i
for name, pairs in weights.items():
    group = ob.vertex_groups.new(name=name)
    for i, w in pairs:
        group.add([i], w, "REPLACE")
ob.parent = rig
ob.modifiers.new("Sunvault skin", "ARMATURE").object = rig
mesh.uv_layers.new(name="Game atlas")
repeat = mesh.uv_layers.new(name="Square study coordinates")
for face, coords in zip(mesh.polygons, source_uv):
    for i, co in zip(face.loop_indices, coords):
        repeat.data[i].uv = co
mesh.uv_layers.active_index = 0
for o in bpy.context.selected_objects:
    o.select_set(False)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(
    angle_limit=1.08, island_margin=0.0025, area_weight=0.12, correct_aspect=True
)
bpy.ops.object.mode_set(mode="OBJECT")
uv = mesh.uv_layers["Game atlas"]
repeat = mesh.uv_layers["Square study coordinates"]
mesh.calc_loop_triangles()
tri = np.asarray([list(t.vertices) for t in mesh.loop_triangles], dtype=np.int32)
tex = np.asarray(
    [[list(uv.data[i].uv) for i in t.loops] for t in mesh.loop_triangles], dtype=np.float64
)
pat = np.asarray(
    [[list(repeat.data[i].uv) for i in t.loops] for t in mesh.loop_triangles], dtype=np.float64
)
idx = np.asarray([material_ids[t.polygon_index] for t in mesh.loop_triangles], dtype=np.int16)
e = tex[:, 1] - tex[:, 0]
f = tex[:, 2] - tex[:, 0]
area = np.sum(np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])) / 2
assert 0.05 < area < 1.0001, area
np.savez_compressed(
    work / "gbx-uv-bake.npz",
    vertices=np.asarray(pos),
    triangles=tri,
    atlas=tex,
    tiles=pat,
    mids=idx,
)
(work / "gbx-uv-slots.json").write_text(json.dumps(slots, ensure_ascii=False), encoding="utf-8")
bpy.context.view_layer.objects.active = rig
ob.select_set(False)
rig.select_set(True)
components.name = "01 · Editable mesh components"
editable.name = "Editable components"
editable.layer_collection.children[game_col.name].exclude = True
game = s.view_layers.new("Game mesh")
game.layer_collection.children[components.name].exclude = True
game.layer_collection.children[game_col.name].exclude = False
bpy.context.window.view_layer = game
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = rig
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(work / "gbx-atlas-target.blend"))
print("Prepared packed UV islands", len(mesh.loop_triangles), area, flush=True)
