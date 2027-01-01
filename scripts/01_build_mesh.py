"""Phase 1: Build GS Minimal Human (v2) — Low-Poly Segmented Articulated Figure.
Clean beveled boxy/faceted segments (chest, waist, pelvis, slim tapered limbs, boxy hands & shoe blocks),
dark ball joints at every seam, clean sphere head on short neck, flush V1 horizontal line & V2 horizontal almonds (8 expressions).
No muscles, no anatomy, no ears, no mouth, no nose, no toes.
"""
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

ROOT = "/workspace/characters/gs-minimal-human"
WIP = ROOT + "/wip"
os.makedirs(WIP, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ==============================================================================
# PROPORTIONS (~1.78m total, ~7.1 heads tall, head slightly larger for readability)
# ==============================================================================
HEAD_R = 0.125
HEAD_C = Vector((0.0, 0.0, 1.650))     # top = 1.775m, chin = 1.525m
NECK_BOT = 1.445
NECK_TOP = 1.535

# Torso segments (crisp beveled blocks with clean ~1.4cm joint gaps)
CHEST_BOT = 1.135
CHEST_TOP = 1.440
WAIST_BOT = 1.015
WAIST_TOP = 1.118
PELVIS_BOT = 0.858
PELVIS_TOP = 0.998

# Joint centers (in A-pose: arms angled ~34 deg down from horizontal)
SHOULDER_L = Vector((0.194, 0.0, 1.378))
ARM_DIR_L = Vector((math.cos(math.radians(-42)), 0.0, math.sin(math.radians(-42)))).normalized()
UPPER_ARM_LEN = 0.275
FOREARM_LEN = 0.255
ELBOW_L = SHOULDER_L + ARM_DIR_L * UPPER_ARM_LEN
WRIST_L = ELBOW_L + ARM_DIR_L * FOREARM_LEN

HIP_L = Vector((0.095, 0.0, 0.865))
KNEE_L = Vector((0.098, -0.008, 0.470))
ANKLE_L = Vector((0.098, 0.0, 0.088))

def mir(v): return Vector((-v.x, v.y, v.z))

# Collect parts as (mesh_obj, bone_name, is_joint, is_finger)
PARTS = []

def new_obj(name, bm, bone_name, is_joint=False, is_finger=False, smooth=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    obj = bpy.data.objects.new(name, me)
    scene.collection.objects.link(obj)
    for p in me.polygons:
        p.use_smooth = smooth
    PARTS.append((obj, bone_name, is_joint, is_finger))
    return obj

def make_beveled_taper_box(name, z0, z1, wx0, wy0, wx1, wy1, bone_name, bevel_w=0.014, bevel_segs=2, y_off0=0.0, y_off1=0.0, mid_z=None, mid_wx=None, mid_wy=None):
    """Build a crisp, sculptural beveled low-poly box segment along Z."""
    bm = bmesh.new()
    if mid_z is not None:
        rings = [
            (z0, wx0, wy0, y_off0),
            (mid_z, mid_wx, mid_wy, (y_off0 + y_off1) * 0.5),
            (z1, wx1, wy1, y_off1),
        ]
    else:
        rings = [(z0, wx0, wy0, y_off0), (z1, wx1, wy1, y_off1)]

    # 8-point chamfered octagon cross-section (boxy with subtle corner chamfers)
    def ring_verts(z, wx, wy, yo):
        c = 0.72  # boxy corner factor
        pts = [
            ( wx,      wy*c), ( wx*c,  wy),
            (-wx*c,    wy),   (-wx,    wy*c),
            (-wx,     -wy*c), (-wx*c, -wy),
            ( wx*c,   -wy),   ( wx,   -wy*c),
        ]
        return [bm.verts.new(Vector((px, py + yo, z))) for px, py in pts]

    vrings = [ring_verts(*r) for r in rings]
    n = len(vrings[0])
    for ri in range(len(vrings) - 1):
        r0, r1 = vrings[ri], vrings[ri+1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(vrings[0])))
    bm.faces.new(vrings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel_w, segments=bevel_segs, affect='EDGES', clamp_overlap=True)
    return new_obj(name, bm, bone_name, smooth=False)

def make_limb_segment(name, p0, p1, r0, r1, bone_name, sides=8, inset=0.022, bevel_w=0.008, scale_y=1.0, is_finger=False):
    """Build a slim, tapered, crisp low-poly chamfered limb segment between p0 and p1."""
    axis = (p1 - p0)
    L = axis.length
    d = axis.normalized()
    a0 = p0 + d * inset
    a1 = p1 - d * inset
    seg_len = max(0.01, (a1 - a0).length)

    # Local orthonormal basis
    ref = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u).normalized()

    bm = bmesh.new()
    # Slight mid-ring taper for sleek graphic silhouette (not a raw straight pipe!)
    rm = (r0 * 0.52 + r1 * 0.48) * 1.04
    stations = [(0.0, r0), (0.45, rm), (1.0, r1)]
    rings = []
    for t, rad in stations:
        c = a0.lerp(a1, t)
        ring = []
        for i in range(sides):
            ang = (i + 0.5) / sides * 2.0 * math.pi  # rotated so flat faces align to front/side!
            pt = c + u * (math.cos(ang) * rad) + v * (math.sin(ang) * rad * scale_y)
            ring.append(bm.verts.new(pt))
        rings.append(ring)

    for ri in range(len(rings) - 1):
        rA, rB = rings[ri], rings[ri+1]
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((rA[i], rA[j], rB[j], rB[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Bevel the end cap rims so each segment reads as a machined/designed low-poly piece
    cap_edges = [e for e in bm.edges if any(len(f.verts) == sides for f in e.link_faces)]
    if cap_edges and bevel_w > 0:
        bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel_w, segments=1, affect='EDGES', clamp_overlap=True)
    return new_obj(name, bm, bone_name, is_finger=is_finger, smooth=False)

def make_joint_ball(name, center, radius, bone_name, segs=12, rings=8):
    """Dark low-poly sphere joint nested cleanly between segments."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius, matrix=Matrix.Translation(center))
    return new_obj(name, bm, bone_name, is_joint=True, smooth=True)

# ==============================================================================
# 1. TORSO BLOCKS (Chest, Waist, Pelvis) & NECK
# ==============================================================================
# Chest block: broad shoulders tapering cleanly to ribcage (balanced, zero muscles)
make_beveled_taper_box(
    "Seg_Chest", CHEST_BOT, CHEST_TOP,
    wx0=0.112, wy0=0.072,
    wx1=0.156, wy1=0.086,
    bone_name="Spine2",
    bevel_w=0.016, bevel_segs=2,
    mid_z=1.345, mid_wx=0.166, mid_wy=0.090
)
# Waist / Abdomen block: compact clean articulated midsection
make_beveled_taper_box(
    "Seg_Waist", WAIST_BOT, WAIST_TOP,
    wx0=0.102, wy0=0.068,
    wx1=0.106, wy1=0.070,
    bone_name="Spine",
    bevel_w=0.012, bevel_segs=2
)
# Pelvis block: clean tapered hip block (narrower than shoulders)
make_beveled_taper_box(
    "Seg_Pelvis", PELVIS_BOT, PELVIS_TOP,
    wx0=0.088, wy0=0.068,
    wx1=0.124, wy1=0.076,
    bone_name="Hips",
    bevel_w=0.014, bevel_segs=2,
    mid_z=0.925, mid_wx=0.122, mid_wy=0.078
)
# Short clean neck segment
make_limb_segment("Seg_Neck", Vector((0, 0, NECK_BOT)), Vector((0, 0, NECK_TOP)),
                  r0=0.044, r1=0.040, bone_name="Neck", sides=10, inset=0.005, bevel_w=0.006)

# Torso joint cores (dark charcoal articulated spacers)
make_joint_ball("Joint_WaistTop", Vector((0, 0, (CHEST_BOT + WAIST_TOP)*0.5)), 0.062, "Spine1")
make_joint_ball("Joint_WaistBot", Vector((0, 0, (WAIST_BOT + PELVIS_TOP)*0.5)), 0.062, "Spine")
make_joint_ball("Joint_NeckBase", Vector((0, 0, NECK_BOT + 0.004)), 0.042, "Neck")

# ==============================================================================
# 2. LIMBS (Slim, Long, Tapered Low-Poly Segments + Dark Ball Joints)
# ==============================================================================
for side, sg in [("Left", 1.0), ("Right", -1.0)]:
    sh = Vector((SHOULDER_L.x * sg, SHOULDER_L.y, SHOULDER_L.z))
    el = Vector((ELBOW_L.x * sg, ELBOW_L.y, ELBOW_L.z))
    wr = Vector((WRIST_L.x * sg, WRIST_L.y, WRIST_L.z))
    hp = Vector((HIP_L.x * sg, HIP_L.y, HIP_L.z))
    kn = Vector((KNEE_L.x * sg, KNEE_L.y, KNEE_L.z))
    an = Vector((ANKLE_L.x * sg, ANKLE_L.y, ANKLE_L.z))

    # Joints
    make_joint_ball(f"Joint_{side}Shoulder", sh, 0.043, f"{side}Arm")
    make_joint_ball(f"Joint_{side}Elbow", el, 0.035, f"{side}ForeArm")
    make_joint_ball(f"Joint_{side}Wrist", wr, 0.026, f"{side}Hand")
    make_joint_ball(f"Joint_{side}Hip", hp, 0.052, f"{side}UpLeg")
    make_joint_ball(f"Joint_{side}Knee", kn, 0.041, f"{side}Leg")
    make_joint_ball(f"Joint_{side}Ankle", an, 0.031, f"{side}Foot")

    # Arm segments (slim, tapered, 8-sided crisp facets)
    make_limb_segment(f"Seg_{side}UpperArm", sh, el, 0.046, 0.035, f"{side}Arm", sides=8, inset=0.022, bevel_w=0.007)
    make_limb_segment(f"Seg_{side}ForeArm", el, wr, 0.035, 0.026, f"{side}ForeArm", sides=8, inset=0.020, bevel_w=0.006)

    # Leg segments (slim, long, tapered, 8-sided crisp facets)
    make_limb_segment(f"Seg_{side}Thigh", hp, kn, 0.062, 0.043, f"{side}UpLeg", sides=8, inset=0.024, bevel_w=0.009)
    make_limb_segment(f"Seg_{side}Shin", kn, an, 0.042, 0.030, f"{side}Leg", sides=8, inset=0.022, bevel_w=0.007)

    # Simple boxy shoe-block foot (no toes, grounded flat at Z = 0.0)
    bm_f = bmesh.new()
    # Shoe silhouette: heel at y=+0.055, toe box at y=-0.165, Z=0.000..0.072
    fx0, fx1 = an.x - 0.042, an.x + 0.042
    # Bottom ring (Z=0.000) and top ring (sloping down toward toe box)
    v_b = [
        bm_f.verts.new(Vector((fx0,  0.055, 0.000))),
        bm_f.verts.new(Vector((fx1,  0.055, 0.000))),
        bm_f.verts.new(Vector((fx1 - 0.004, -0.155, 0.000))),
        bm_f.verts.new(Vector((fx0 + 0.004, -0.155, 0.000))),
    ]
    v_t = [
        bm_f.verts.new(Vector((fx0 + 0.005,  0.048, 0.074))),
        bm_f.verts.new(Vector((fx1 - 0.005,  0.048, 0.074))),
        bm_f.verts.new(Vector((fx1 - 0.008, -0.148, 0.042))),
        bm_f.verts.new(Vector((fx0 + 0.008, -0.148, 0.042))),
    ]
    bm_f.faces.new(list(reversed(v_b)))
    bm_f.faces.new(v_t)
    for i in range(4):
        j = (i + 1) % 4
        bm_f.faces.new((v_b[i], v_b[j], v_t[j], v_t[i]))
    bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
    bmesh.ops.bevel(bm_f, geom=list(bm_f.edges), offset=0.010, segments=2, affect='EDGES', clamp_overlap=True)
    # Clamp bottom exactly to Z = 0.0
    min_fz = min(v.co.z for v in bm_f.verts)
    for v in bm_f.verts: v.co.z -= min_fz
    new_obj(f"Seg_{side}Foot", bm_f, f"{side}Foot", smooth=False)

    # Simplified Segmented Low-Poly Hand (boxy palm + 4 segmented fingers + segmented thumb)
    # Hand local frame: h_dir along forearm, h_fwd = -Y (thumb side), h_up = normal pointing outward/back of hand
    h_dir = (wr - el).normalized()
    h_fwd = Vector((0.0, -1.0, 0.0))
    h_out = h_dir.cross(h_fwd).normalized() * sg
    if h_out.z < 0: h_out = -h_out

    # Boxy beveled palm block
    palm_len = 0.078
    palm_w = 0.076
    palm_t = 0.028
    p_c0 = wr + h_dir * 0.012
    p_c1 = wr + h_dir * (0.012 + palm_len)
    bm_p = bmesh.new()
    def p_quad(c, w, t):
        return [
            bm_p.verts.new(c - h_fwd*(w*0.5) - h_out*(t*0.5)),
            bm_p.verts.new(c + h_fwd*(w*0.5) - h_out*(t*0.5)),
            bm_p.verts.new(c + h_fwd*(w*0.5) + h_out*(t*0.5)),
            bm_p.verts.new(c - h_fwd*(w*0.5) + h_out*(t*0.5)),
        ]
    q0 = p_quad(p_c0, palm_w * 0.78, palm_t * 0.95)
    q1 = p_quad(p_c1, palm_w, palm_t * 0.85)
    bm_p.faces.new(list(reversed(q0)))
    bm_p.faces.new(q1)
    for i in range(4):
        j = (i + 1) % 4
        bm_p.faces.new((q0[i], q0[j], q1[j], q1[i]))
    bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
    bmesh.ops.bevel(bm_p, geom=list(bm_p.edges), offset=0.005, segments=1, affect='EDGES', clamp_overlap=True)
    new_obj(f"Seg_{side}Palm", bm_p, f"{side}Hand", is_finger=True, smooth=False)

    # 4 Segmented Low-Poly Fingers (Index, Middle, Ring, Pinky) — 3 phalanges each
    f_specs = [
        ("Index",   0.025, [0.032, 0.022, 0.018], 0.0075),
        ("Middle",  0.008, [0.035, 0.025, 0.019], 0.0078),
        ("Ring",   -0.009, [0.032, 0.022, 0.018], 0.0073),
        ("Pinky",  -0.025, [0.025, 0.018, 0.015], 0.0065),
    ]
    for fname, fy, lens, rad in f_specs:
        cur = p_c1 + h_fwd * fy
        for pi, fl in enumerate(lens):
            nxt = cur + h_dir * fl
            make_limb_segment(
                f"Seg_{side}{fname}{pi+1}", cur, nxt,
                rad * (1.0 - 0.12*pi), rad * (0.88 - 0.14*pi),
                f"{side}Hand{fname}{pi+1}", sides=6, inset=0.001, bevel_w=0.0018, is_finger=True
            )
            cur = nxt

    # Segmented Low-Poly Thumb (3 phalanges angling forward/down)
    t_dir = (h_dir * 0.58 + h_fwd * 0.80 - h_out * 0.15).normalized()
    t_cur = p_c0 + h_dir * 0.024 + h_fwd * (palm_w * 0.44) - h_out * 0.004
    for pi, tl in enumerate([0.028, 0.024, 0.020]):
        t_nxt = t_cur + t_dir * tl
        make_limb_segment(
            f"Seg_{side}Thumb{pi+1}", t_cur, t_nxt,
            0.0095 * (1.0 - 0.12*pi), 0.0082 * (1.0 - 0.14*pi),
            f"{side}HandThumb{pi+1}", sides=6, inset=0.001, bevel_w=0.002, is_finger=True
        )
        t_cur = t_nxt

# ==============================================================================
# 3. CLEAN SPHERE HEAD (Blue Scarf Stickman iconic silhouette — zero ears/mouth/nose!)
# ==============================================================================
bm_h = bmesh.new()
bmesh.ops.create_uvsphere(bm_h, u_segments=32, v_segments=20, radius=HEAD_R, matrix=Matrix.Translation(HEAD_C))
bmesh.ops.recalc_face_normals(bm_h, faces=bm_h.faces)
me_h = bpy.data.meshes.new("GS_Minimal_Human_Head")
bm_h.to_mesh(me_h); bm_h.free()
head_obj = bpy.data.objects.new("GS_Minimal_Human_Head", me_h)
scene.collection.objects.link(head_obj)
for p in me_h.polygons: p.use_smooth = True

# Build BVHTree on Head for 100% flush face projection
bm_bvh = bmesh.new(); bm_bvh.from_mesh(me_h)
bvh_head = BVHTree.FromBMesh(bm_bvh)
bm_bvh.free()

def proj_to_head(pt, offset=0.0022):
    """Project a point on the front (-Y) onto the sphere head surface + tiny offset."""
    d = (pt - HEAD_C).normalized()
    surf = HEAD_C + d * (HEAD_R + offset)
    return surf

# ==============================================================================
# 4. V1 FACE: BOLD CRISP HORIZONTAL LINE (Blue Scarf Stickman style, no expressions)
# ==============================================================================
bm_v1 = bmesh.new()
N_U = 40
half_ang = math.radians(35.0)  # bold horizontal span across front of sphere
line_h = 0.0086                # crisp bold stroke half-height
z_eye = HEAD_C.z + 0.002

top_v, bot_v = [], []
for i in range(N_U + 1):
    t = i / N_U
    u = -1.0 + 2.0 * t
    ang = u * half_ang
    # Rounded capsule taper at ends (like Blue Scarf Stickman's clean rounded bar!)
    end_t = max(0.0, 1.0 - (abs(u) - 0.88) / 0.12) if abs(u) > 0.88 else 1.0
    hh = line_h * math.sqrt(max(0.02, end_t))
    x = HEAD_R * math.sin(ang)
    y = -HEAD_R * math.cos(ang)
    p_top = proj_to_head(Vector((x, y, z_eye + hh)), 0.0024)
    p_bot = proj_to_head(Vector((x, y, z_eye - hh)), 0.0024)
    top_v.append(bm_v1.verts.new(p_top))
    bot_v.append(bm_v1.verts.new(p_bot))

for i in range(N_U):
    bm_v1.faces.new((bot_v[i], bot_v[i+1], top_v[i+1], top_v[i]))
bmesh.ops.recalc_face_normals(bm_v1, faces=bm_v1.faces)
# Thin solidify so line never z-fights at grazing angles
me_v1 = bpy.data.meshes.new("Face_V1_Line")
bm_v1.to_mesh(me_v1); bm_v1.free()
v1_obj = bpy.data.objects.new("Face_V1_Line", me_v1)
scene.collection.objects.link(v1_obj)
for p in me_v1.polygons: p.use_smooth = True

# ==============================================================================
# 5. V2 FACE: TWO MINIMALIST FLAT 2D BLACK HORIZONTAL ALMOND EYES (8 EXPRESSIONS)
# ==============================================================================
# Well spaced (~1 eye-width apart): eye width ~0.036m, center-to-center ~0.072m -> cx = ±0.036m
EYE_CX = 0.042
EYE_RX = 0.0220
EYE_RZ = 0.0094
N_RING = 28

def almond_local(theta, expr="Neutral", side=1.0):
    """Return local (dx, dz) on tangent plane for horizontal almond eye + expression."""
    cu, su = math.cos(theta), math.sin(theta)
    almond_z = su * (1.0 - 0.52 * (cu * cu))
    dx = EYE_RX * cu
    dz = EYE_RZ * almond_z

    if expr == "Blink":
        dz *= 0.14
    elif expr == "Happy":
        dz = dz * 0.42 + 0.0072 * (1.0 - cu * cu)
    elif expr == "Focused":
        dz *= 0.56
        dx *= 1.06
        dz += 0.0022 * (cu * side)
    elif expr == "Angry":
        # Outer corner UP, inner corner DOWN (sharp V-knit!)
        dz *= 0.62
        dz += 0.0058 * (cu * side)
    elif expr == "Sad":
        # Outer corner DOWN, inner corner UP (gentle droop!)
        dz *= 0.68
        dz -= 0.0052 * (cu * side)
    elif expr == "Surprised":
        dx *= 1.08
        dz = EYE_RZ * 1.65 * su * (1.0 - 0.25 * (cu * cu))
    elif expr == "Cool":
        if su > 0:
            dz = 0.0015 * (1.0 - 0.3 * cu * cu)
        else:
            dz *= 0.85
    return dx, dz

def eye_pt_3d(cx, dx, dz):
    """Map local eye (dx, dz) smoothly onto the front sphere head surface."""
    x = cx + dx
    z = z_eye + dz
    y = -math.sqrt(max(0.001, HEAD_R * HEAD_R - x * x - (z - HEAD_C.z) ** 2))
    return proj_to_head(Vector((x, y, z)), 0.0025)

bm_v2 = bmesh.new()
eye_meta = []
for side in (-1.0, 1.0):
    cx = side * EYE_CX
    vc = bm_v2.verts.new(eye_pt_3d(cx, 0.0, 0.0))
    eye_meta.append((vc, side, True, 0.0))
    ring = []
    for i in range(N_RING):
        th = (i / N_RING) * 2.0 * math.pi
        dx, dz = almond_local(th, "Neutral", side)
        v = bm_v2.verts.new(eye_pt_3d(cx, dx, dz))
        ring.append(v)
        eye_meta.append((v, side, False, th))
    for i in range(N_RING):
        j = (i + 1) % N_RING
        bm_v2.faces.new((vc, ring[i], ring[j]))

bmesh.ops.recalc_face_normals(bm_v2, faces=bm_v2.faces)
for f in bm_v2.faces:
    if f.normal.y > 0: f.normal_flip()

bm_v2.verts.index_update()
bm_v2.verts.ensure_lookup_table()
vert_specs = [(v.index, side, is_c, th) for (v, side, is_c, th) in eye_meta]

me_v2 = bpy.data.meshes.new("Face_V2_Almonds")
bm_v2.to_mesh(me_v2); bm_v2.free()
v2_obj = bpy.data.objects.new("Face_V2_Almonds", me_v2)
scene.collection.objects.link(v2_obj)
for p in me_v2.polygons: p.use_smooth = True

v2_obj.shape_key_add(name="Basis", from_mix=False)
for expr in ["Blink", "Happy", "Focused", "Angry", "Sad", "Surprised", "Cool"]:
    sk = v2_obj.shape_key_add(name=expr, from_mix=False)
    for vi, side, is_c, th in vert_specs:
        cx = side * EYE_CX
        if is_c:
            _, dz_t = almond_local(math.pi * 0.5, expr, side)
            _, dz_b = almond_local(-math.pi * 0.5, expr, side)
            sk.data[vi].co = eye_pt_3d(cx, 0.0, (dz_t + dz_b) * 0.5)
        else:
            dx, dz = almond_local(th, expr, side)
            sk.data[vi].co = eye_pt_3d(cx, dx, dz)

# Merge body segments into two clean meshes (White Segments + Dark Joints) with rigid per-segment vertex groups
white_objs, joint_objs = [], []
for obj, bone_name, is_joint, is_finger in PARTS:
    vg = obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    vg_out = obj.vertex_groups.new(name="OutlineScale")
    vg_out.add(list(range(len(obj.data.vertices))), 0.44 if is_finger else 1.0, 'REPLACE')
    (joint_objs if is_joint else white_objs).append(obj)

def join_list(objs, final_name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    res = bpy.context.active_object
    res.name = final_name; res.data.name = final_name
    return res

body_obj = join_list(white_objs, "GS_Minimal_Human_Body")
joints_obj = join_list(joint_objs, "GS_Minimal_Human_Joints")

for ho in [head_obj, v1_obj, v2_obj]:
    vg = ho.vertex_groups.new(name="Head")
    vg.add(list(range(len(ho.data.vertices))), 1.0, 'REPLACE')

landmarks = {
    "head_center": list(HEAD_C), "head_r": HEAD_R,
    "neck_bot": NECK_BOT, "neck_top": NECK_TOP,
    "chest_bot": CHEST_BOT, "chest_top": CHEST_TOP,
    "waist_bot": WAIST_BOT, "waist_top": WAIST_TOP,
    "pelvis_bot": PELVIS_BOT, "pelvis_top": PELVIS_TOP,
    "shoulder_l": list(SHOULDER_L), "elbow_l": list(ELBOW_L), "wrist_l": list(WRIST_L),
    "hip_l": list(HIP_L), "knee_l": list(KNEE_L), "ankle_l": list(ANKLE_L),
}
with open(WIP + "/landmarks.json", "w") as f:
    json.dump(landmarks, f, indent=2)

bpy.ops.wm.save_as_mainfile(filepath=WIP + "/01_mesh.blend")
print(f"PHASE 1 v2 (LOW-POLY SEGMENTED) SAVED: Body={len(body_obj.data.polygons)}p Joints={len(joints_obj.data.polygons)}p Head={len(head_obj.data.polygons)}p V1={len(v1_obj.data.polygons)}p V2={len(v2_obj.data.polygons)}p")
