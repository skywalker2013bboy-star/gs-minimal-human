"""Phase 1 (v2): GS Minimal Human — Smooth sculptural anatomical male body (~1.80m, ~7.5 heads tall, NO toes) + sleek sculpted minimalist mannequin head (cranium, jaw, chin volume — ZERO ears/mouth/nostrils/sockets!) + flush V1 Line + V2 Horizontal Almond Eyes (8 shape keys)."""
import bpy, bmesh, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = "/workspace/characters/gs-minimal-human"
WIP = ROOT + "/wip"
BUNDLE = "/workspace/characters/blue-scarf-stickman/wip-hands/base-bundle/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

with bpy.data.libraries.load(BUNDLE, link=False) as (df, dt):
    dt.objects = ["GEO-body_male_stylized"]

body = dt.objects[0]
body.name = "GS_Minimal_Human_Body"
scene.collection.objects.link(body)
body.modifiers.clear()
if body.animation_data:
    body.animation_data_clear()
body.location = (0, 0, 0); body.rotation_euler = (0, 0, 0); body.scale = (1, 1, 1)

HEAD_ALL_FS = {44, 37, 28, 27, 29, 45, 47, 48, 46, 49}
NECK_FS = {6}
TOE_FS = {318, 319, 320, 321, 322}
HAND_FS = {273, 359, 285, 284, 278, 283, 282, 277, 279, 272, 280, 274, 275, 281, 286, 276}
BODY_PLANES_FS = {6, 256, 257, 258, 259, 260, 262, 263, 288}

mesh = body.data
fs_attr = mesh.attributes.get(".sculpt_face_set")
poly_fs = [int(fs_attr.data[p.index].value) if fs_attr else 0 for p in mesh.polygons]

bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()

fs_layer = bm.faces.layers.int.new("orig_fs")
for i, f in enumerate(bm.faces):
    f[fs_layer] = poly_fs[i]

# ------------------------------------------------------------------ 1. Remove CC0 Head (ears, mouth, nostrils, sockets) & Cap Neck Top cleanly
del_head = [f for f in bm.faces if f[fs_layer] in HEAD_ALL_FS or (f[fs_layer] in NECK_FS and f.calc_center_median().z > 1.535)]
bmesh.ops.delete(bm, geom=del_head, context='FACES')
bm.edges.ensure_lookup_table()
# Sculpt neck into a sleek, continuous designer-mannequin cylinder flowing cleanly into skull base (zero throat crease or collar lip!)
neck_verts_smooth = [v for v in bm.verts if v.co.z > 1.38 and abs(v.co.x) < 0.11]
for _ in range(8):
    bmesh.ops.smooth_vert(bm, verts=neck_verts_smooth, factor=0.65, use_axis_x=True, use_axis_y=True, use_axis_z=False)
for v in bm.verts:
    if v.co.z > 1.40 and abs(v.co.x) < 0.095:
        t = min(1.0, (v.co.z - 1.40) / 0.12)
        cy = 0.006
        dx, dy = v.co.x, v.co.y - cy
        r = math.hypot(dx, dy)
        if r > 1e-5:
            # Target sleek mannequin neck radius ~0.056m at base tapering gently to 0.052m entering skull
            target_r = 0.058 - 0.006 * t
            blend = 0.85 * t
            new_r = r * (1.0 - blend) + target_r * blend
            v.co.x = dx / r * new_r
            v.co.y = cy + dy / r * new_r
neck_b = [e for e in bm.edges if e.is_boundary and e.verts[0].co.z > 1.40]
if neck_b:
    nvs = list({v for e in neck_b for v in e.verts})
    nc = sum((v.co for v in nvs), Vector()) / len(nvs)
    ext = bmesh.ops.extrude_edge_only(bm, edges=neck_b)
    top_vs = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    top_es = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMEdge) and all(v in top_vs for v in g.verts)]
    for v in top_vs:
        v.co.x = nc.x + (v.co.x - nc.x) * 0.90
        v.co.y = nc.y + (v.co.y - nc.y) * 0.90
        v.co.z += 0.055
    cap = bm.verts.new(Vector((nc.x, nc.y, nc.z + 0.07)))
    for e in top_es:
        try: bm.faces.new((e.verts[0], e.verts[1], cap))
        except ValueError: pass

# ------------------------------------------------------------------ 2. Remove Toes & Cap into Sleek Smooth Sock/Shoe-Like Feet (NO toes!)
toe_faces = [f for f in bm.faces if f[fs_layer] in TOE_FS]
bmesh.ops.delete(bm, geom=toe_faces, context='FACES')
bm.edges.ensure_lookup_table(); bm.verts.ensure_lookup_table()

for sx in (-1.0, 1.0):
    foot_b = [e for e in bm.edges if e.is_boundary and ((e.verts[0].co.x > 0) == (sx > 0)) and e.verts[0].co.z < 0.12]
    if not foot_b: continue
    bvs = list({v for e in foot_b for v in e.verts})
    cx = sum(v.co.x for v in bvs) / len(bvs)
    cy = sum(v.co.y for v in bvs) / len(bvs)
    cz = sum(v.co.z for v in bvs) / len(bvs)
    curr = foot_b
    for sc, dy, zd in [(0.86, -0.022, 0.002), (0.58, -0.042, 0.005), (0.26, -0.056, 0.007)]:
        ext = bmesh.ops.extrude_edge_only(bm, edges=curr)
        nvs = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
        nes = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMEdge) and all(v in nvs for v in g.verts)]
        for v in nvs:
            v.co.x = cx + (v.co.x - cx) * sc
            v.co.y = cy + dy
            v.co.z = max(0.0, cz + (v.co.z - cz) * sc - zd)
            if v.co.z < 0.004: v.co.z = 0.0
        curr = nes
    tip = bm.verts.new(Vector((cx, cy - 0.062, max(0.010, cz * 0.42))))
    for e in curr:
        try: bm.faces.new((e.verts[0], e.verts[1], tip))
        except ValueError: pass

foot_vs = [v for v in bm.verts if v.co.z < 0.095 and v.co.y < -0.02]
sole_vs = {v for v in foot_vs if v.co.z < 0.005}
upper_f = [v for v in foot_vs if v not in sole_vs]
for _ in range(12):
    bmesh.ops.smooth_vert(bm, verts=upper_f, factor=0.50, use_axis_x=True, use_axis_y=True, use_axis_z=True)
for v in sole_vs: v.co.z = 0.0

# ------------------------------------------------------------------ 3. Smooth Body Planes & Hands into Sleek Designer-Mannequin Finish
body_vs, hand_vs = set(), set()
for f in bm.faces:
    fid = f[fs_layer]
    if fid in BODY_PLANES_FS:
        for v in f.verts: body_vs.add(v)
    elif fid in HAND_FS:
        for v in f.verts: hand_vs.add(v)

for _ in range(5):
    bmesh.ops.smooth_vert(bm, verts=list(body_vs), factor=0.42, use_axis_x=True, use_axis_y=True, use_axis_z=True)
for _ in range(3):
    bmesh.ops.smooth_vert(bm, verts=list(hand_vs), factor=0.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)

min_z = min(v.co.z for v in bm.verts)
if abs(min_z) > 1e-5:
    for v in bm.verts: v.co.z = max(0.0, v.co.z - min_z)

bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

# Extract landmarks before saving
lm = {}
for f in bm.faces:
    fid = f[fs_layer]
    c = f.calc_center_median()
    side = "L" if c.x > 0.002 else ("R" if c.x < -0.002 else "C")
    lm.setdefault(f"{fid}_{side}", []).append(c.copy())
landmarks = {k: {"avg": list(sum(pts, Vector()) / len(pts))} for k, pts in lm.items()}

bm.to_mesh(mesh); bm.free()
for p in mesh.polygons: p.use_smooth = True

# ------------------------------------------------------------------ 4. Build Sleek Sculpted Minimalist Human Mannequin Head (All-Quad Subdivided!)
# Adult male head proportions (~0.24 m tall -> 1.795 / 0.24 = 7.48 heads tall!):
# - Smooth ovoid cranium (width ~0.160 m, depth ~0.205 m)
# - Tapered sculptural masculine jawline & smooth chin volume
# - Subtle smooth brow/face curvature, ZERO ears, ZERO mouth, ZERO nostrils, ZERO eye-socket holes!
HEAD_ORIGIN = Vector((0.0, -0.022, 1.650))

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
head = bpy.context.active_object
head.name = "GS_Minimal_Human_Head"
sub = head.modifiers.new("Subdiv", 'SUBSURF')
sub.levels = 4; sub.render_levels = 4
cast = head.modifiers.new("ToSphere", 'CAST')
cast.cast_type = 'SPHERE'; cast.factor = 1.0; cast.radius = 1.0; cast.use_radius_as_size = True

dg = bpy.context.evaluated_depsgraph_get()
hm = bpy.data.meshes.new_from_object(head.evaluated_get(dg), depsgraph=dg)
old_hm = head.data; head.modifiers.clear(); head.data = hm; bpy.data.meshes.remove(old_hm)

# Sculpt unit sphere -> sleek minimalist anatomical adult male mannequin head!
for v in head.data.vertices:
    p = v.co.normalized()  # unit sphere: x in [-1,1], y in [-1,1] (-Y=front, +Y=back), z in [-1,1]
    ux, uy, uz = p.x, p.y, p.z

    # Base cranium ellipsoid: width 0.080m (16cm), depth 0.102m (20.4cm), height 0.122m (24.4cm)
    x = ux * 0.080
    y = uy * 0.100
    z = uz * 0.124

    # Smooth continuous back-of-skull fullness (zero ridge at uz=0!)
    back_skull = max(0.0, uy) * math.exp(-((uz - 0.28) / 0.42) ** 2)
    y += 0.012 * back_skull
    x *= (1.0 + 0.035 * math.exp(-((uz - 0.35) / 0.45) ** 2))

    # Lower face / jaw / chin (uz < 0.0): sleek anatomical taper toward chin & clean jawline!
    if uz < 0.0:
        t = -uz  # 0 at eye/cheek level -> 1 at bottom of chin
        # Taper width smoothly toward chin (front tapers narrower than jaw angle)
        front_fac = max(0.0, -uy)
        back_fac = max(0.0, uy)
        x *= (1.0 - 0.42 * (t ** 1.35) - 0.14 * front_fac * t)
        # Chin projects slightly forward & down cleanly; under-jaw tucks cleanly into neck!
        y -= 0.018 * front_fac * (t ** 0.9) * (1.0 - 0.35 * t)
        y -= 0.042 * back_fac * (t ** 1.1)  # tuck back of lower skull cleanly above nape
        z -= 0.016 * front_fac * (t ** 1.4)  # subtle masculine chin length

    # Very subtle smooth face-plane flattening across front (uy < -0.5) so 2D almond eyes & horizontal line read crisply!
    if uy < -0.45 and -0.45 < uz < 0.45:
        face_w = ((-uy - 0.45) / 0.55) * (1.0 - (uz / 0.45) ** 2)
        y += 0.004 * face_w  # gentle sculptural plane

    v.co = HEAD_ORIGIN + Vector((x, y, z))

for p in head.data.polygons:
    p.use_smooth = True

# Build BVHTree on the sleek sculpted mannequin head so V1 Line & V2 Horizontal Almonds sit 100% FLUSH!
bm_h = bmesh.new()
bm_h.from_mesh(head.data)
bvh_h = BVHTree.FromBMesh(bm_h)
bm_h.free()

FACE_EYE_Z = 1.646  # anatomical eye line on the 1.505..1.775 mannequin head!

def project_face_pt(x, z, normal_offset=0.0014):
    loc, norm, idx, dist = bvh_h.ray_cast(Vector((x, -0.45, z)), Vector((0.0, 1.0, 0.0)))
    if loc is not None:
        return loc + norm.normalized() * normal_offset
    loc2, norm2, _, _ = bvh_h.find_nearest(Vector((x, -0.12, z)))
    return loc2 + norm2.normalized() * normal_offset

# ------------------------------------------------------------------ 5. V1 Face: Single Crisp Horizontal Line Wrapping Face Curvature (NO expressions)
def build_v1_line():
    bm_l = bmesh.new()
    NU, NV = 64, 6
    HALF_W = 0.068
    HALF_H = 0.0032
    FRONT_OFF, BACK_OFF = 0.0014, -0.0018
    fg, bg = [], []
    for iu in range(NU + 1):
        u = (iu / NU) * 2.0 - 1.0
        x = u * HALF_W
        tip = max(0.0, (abs(u) - 0.88) / 0.12)
        hs = math.sqrt(max(0.05, 1.0 - tip * tip))
        rf, rb = [], []
        for iv in range(NV + 1):
            v = (iv / NV) * 2.0 - 1.0
            z = FACE_EYE_Z + v * HALF_H * hs
            rf.append(bm_l.verts.new(project_face_pt(x, z, FRONT_OFF)))
            rb.append(bm_l.verts.new(project_face_pt(x, z, BACK_OFF)))
        fg.append(rf); bg.append(rb)
    for iu in range(NU):
        for iv in range(NV):
            bm_l.faces.new((fg[iu][iv], fg[iu+1][iv], fg[iu+1][iv+1], fg[iu][iv+1]))
    for iu in range(NU):
        bm_l.faces.new((bg[iu][0], bg[iu+1][0], fg[iu+1][0], fg[iu][0]))
        bm_l.faces.new((fg[iu][NV], fg[iu+1][NV], bg[iu+1][NV], bg[iu][NV]))
    for iv in range(NV):
        bm_l.faces.new((fg[0][iv], fg[0][iv+1], bg[0][iv+1], bg[0][iv]))
        bm_l.faces.new((bg[NU][iv], bg[NU][iv+1], fg[NU][iv+1], fg[NU][iv]))
    bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces[:])
    m = bpy.data.meshes.new("Face_V1_Line_Mesh")
    bm_l.to_mesh(m); bm_l.free()
    for p in m.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("Face_V1_Line", m)
    scene.collection.objects.link(ob)
    return ob

face_v1 = build_v1_line()

# ------------------------------------------------------------------ 6. V2 Face: Minimalist Flat 2D Horizontal Almond Eyes + 8 Expression Shape Keys
V2_EXPRESSIONS = ["Neutral", "Blink", "Happy", "Focused", "Angry", "Sad", "Surprised", "Cool"]

def eval_almond_pt(u, v, side, expr):
    # Eye width = 0.031 m (half_w = 0.0155 m), centers at ±0.0315 m -> inner spacing = 0.032 m (~1 eye-width apart!)
    cx = side * 0.0315
    cz = FACE_EYE_Z
    almond_env = (max(0.0, 1.0 - u * u)) ** 0.78
    rx, ry, rot, dz = 0.0155, 0.0066, 0.0, 0.0

    if expr == "Neutral":
        lx, ly = u * rx, v * ry * almond_env
    elif expr == "Blink":
        lx = u * 0.0165
        ly = v * 0.0015 * ((max(0.0, 1.0 - u * u)) ** 0.45)
        dz = -0.001
    elif expr == "Happy":
        thick = 0.0024 * ((max(0.0, 1.0 - u * u)) ** 0.40)
        lx = u * 0.0160
        ly = (0.0062 * (1.0 - u * u) - 0.0020) + v * thick
        dz = 0.0015
    elif expr == "Focused":
        lx, ly, rot = u * 0.0162, v * 0.0042 * almond_env, side * math.radians(10.0)
    elif expr == "Angry":
        lx, ly, rot, dz = u * 0.0168, v * 0.0040 * almond_env, side * math.radians(20.0), -0.001
    elif expr == "Sad":
        lx, ly, rot, dz = u * 0.0155, v * 0.0052 * almond_env, -side * math.radians(16.0), -0.002
    elif expr == "Surprised":
        lx = u * 0.0165
        ly = v * 0.0102 * ((max(0.0, 1.0 - u * u)) ** 0.62)
        dz = 0.002
    elif expr == "Cool":
        lx = u * 0.0165
        v_c = v if v < 0.0 else v * 0.14
        ly = v_c * 0.0064 * almond_env
        dz = -0.0005

    return cx + (lx * math.cos(rot) - ly * math.sin(rot)), cz + dz + (lx * math.sin(rot) + ly * math.cos(rot))

def build_v2_almonds():
    bm_e = bmesh.new()
    NU, NV = 28, 10
    FRONT_OFF, BACK_OFF = 0.0014, -0.0018
    vert_meta = []
    for side in (-1, 1):
        fg, bg = [], []
        for iu in range(NU + 1):
            u = (iu / NU) * 2.0 - 1.0
            rf, rb = [], []
            for iv in range(NV + 1):
                v = (iv / NV) * 2.0 - 1.0
                x, z = eval_almond_pt(u, v, side, "Neutral")
                rf.append(bm_e.verts.new(project_face_pt(x, z, FRONT_OFF)))
                vert_meta.append((u, v, side, True))
                rb.append(bm_e.verts.new(project_face_pt(x, z, BACK_OFF)))
                vert_meta.append((u, v, side, False))
            fg.append(rf); bg.append(rb)
        for iu in range(NU):
            for iv in range(NV):
                bm_e.faces.new((fg[iu][iv], fg[iu+1][iv], fg[iu+1][iv+1], fg[iu][iv+1]))
        for iu in range(NU):
            bm_e.faces.new((bg[iu][0], bg[iu+1][0], fg[iu+1][0], fg[iu][0]))
            bm_e.faces.new((fg[iu][NV], fg[iu+1][NV], bg[iu+1][NV], bg[iu][NV]))
        for iv in range(NV):
            bm_e.faces.new((fg[0][iv], fg[0][iv+1], bg[0][iv+1], bg[0][iv]))
            bm_e.faces.new((bg[NU][iv], bg[NU][iv+1], fg[NU][iv+1], fg[NU][iv]))
    bmesh.ops.recalc_face_normals(bm_e, faces=bm_e.faces[:])
    m = bpy.data.meshes.new("Face_V2_Almonds_Mesh")
    bm_e.to_mesh(m); bm_e.free()
    for p in m.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("Face_V2_Almonds", m)
    scene.collection.objects.link(ob)
    ob.shape_key_add(name="Basis", from_mix=False)
    for expr in V2_EXPRESSIONS[1:]:
        sk = ob.shape_key_add(name=expr, from_mix=False)
        for vi, (u, v, side, is_front) in enumerate(vert_meta):
            x, z = eval_almond_pt(u, v, side, expr)
            sk.data[vi].co = project_face_pt(x, z, FRONT_OFF if is_front else BACK_OFF)
        sk.value = 0.0
    return ob

face_v2 = build_v2_almonds()

total_h = max(v.co.z for v in head.data.vertices)
with open(WIP + "/landmarks.json", "w") as f:
    json.dump({"total_height": total_h, "eye_z": FACE_EYE_Z, "landmarks": landmarks}, f, indent=2)

bpy.ops.wm.save_as_mainfile(filepath=WIP + "/01_mesh.blend")
print(f"PHASE 1 v2 SAVED: Body={len(body.data.polygons)}p Head={len(head.data.polygons)}p V1={len(face_v1.data.polygons)}p V2={len(face_v2.data.polygons)}p height={total_h:.3f}m")
