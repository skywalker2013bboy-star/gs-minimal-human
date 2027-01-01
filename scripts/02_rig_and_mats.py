"""Phase 2: Smooth 3D Stylized Mannequin Shader + Bold Sharp Black Silhouette Outline + 56-Bone Mixamo/Unity Rig + QA Renders."""
import bpy, math, json
from mathutils import Vector

ROOT = "/workspace/characters/gs-minimal-human"
WIP = ROOT + "/wip"

bpy.ops.wm.open_mainfile(filepath=WIP + "/01_mesh.blend")
scene = bpy.context.scene

body = bpy.data.objects["GS_Minimal_Human_Body"]
head = bpy.data.objects["GS_Minimal_Human_Head"]
face_v1 = bpy.data.objects["Face_V1_Line"]
face_v2 = bpy.data.objects["Face_V2_Almonds"]

with open(WIP + "/landmarks.json") as f:
    LM = json.load(f)["landmarks"]

def lm_avg(fid, side="L"):
    return Vector(LM[f"{fid}_{side}"]["avg"])

# ------------------------------------------------------------------ 1. Smooth 3D Sculptural Mannequin Shader + Bold Sharp Outline
def make_smooth_3d_mannequin():
    mat = bpy.data.materials.new("Mannequin_OffWhite_3D")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (920, 0)

    # Principled BSDF with soft glossy spec -> ShaderToRGB -> stylized smooth-gradient cel ramp!
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled"); bsdf.location = (-320, 120)
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.55

    s2r = nt.nodes.new("ShaderNodeShaderToRGB"); s2r.location = (0, 120)
    nt.links.new(bsdf.outputs["BSDF"], s2r.inputs["Shader"])

    # Clean light/shadow split WITH subtle smooth gradient + soft specular highlight (sculptural 3D!)
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (220, 120)
    cr = ramp.color_ramp
    cr.interpolation = 'EASE'
    cr.elements[0].position = 0.08
    cr.elements[0].color = (0.56, 0.59, 0.67, 1.0)    # crisp cool-neutral 3D shadow
    cr.elements[1].position = 0.34
    cr.elements[1].color = (0.79, 0.805, 0.845, 1.0)  # subtle shadow-to-mid gradient
    e2 = cr.elements.new(0.46)
    e2.color = (0.955, 0.948, 0.938, 1.0)             # clean off-white mannequin lit plane
    e3 = cr.elements.new(0.84)
    e3.color = (1.0, 0.998, 0.992, 1.0)               # soft specular highlight
    nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    # Subtle Fresnel rim highlight so the 3D sculptural silhouette pops cleanly
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.location = (220, -160)
    lw.inputs["Blend"].default_value = 0.25
    rim_ramp = nt.nodes.new("ShaderNodeValToRGB"); rim_ramp.location = (430, -160)
    rim_ramp.color_ramp.interpolation = 'EASE'
    rim_ramp.color_ramp.elements[0].position = 0.58
    rim_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rim_ramp.color_ramp.elements[1].position = 0.92
    rim_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(lw.outputs["Facing"], rim_ramp.inputs["Fac"])

    mix_rim = nt.nodes.new("ShaderNodeMix"); mix_rim.data_type = 'RGBA'; mix_rim.blend_type = 'SCREEN'
    mix_rim.location = (640, 60)
    mix_rim.inputs["Factor"].default_value = 0.16
    nt.links.new(ramp.outputs["Color"], mix_rim.inputs["A"])
    nt.links.new(rim_ramp.outputs["Color"], mix_rim.inputs["B"])

    emit = nt.nodes.new("ShaderNodeEmission"); emit.location = (780, 60)
    nt.links.new(mix_rim.outputs["Result"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = (0.955, 0.948, 0.938, 1.0)
    return mat

def make_ink_black(name="Ink_Black", shadow_transparent=False, backface_cull=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (400, 0)
    emit = nt.nodes.new("ShaderNodeEmission"); emit.location = (0, 60)
    emit.inputs["Color"].default_value = (0.006, 0.006, 0.010, 1.0)
    if shadow_transparent:
        lp = nt.nodes.new("ShaderNodeLightPath"); lp.location = (-200, 200)
        trans = nt.nodes.new("ShaderNodeBsdfTransparent"); trans.location = (0, -80)
        mix = nt.nodes.new("ShaderNodeMixShader"); mix.location = (220, 0)
        nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
        nt.links.new(emit.outputs["Emission"], mix.inputs[1])
        nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.diffuse_color = (0.01, 0.01, 0.015, 1.0)
    mat.use_backface_culling = backface_cull
    return mat

M_SKIN = make_smooth_3d_mannequin()
M_INK = make_ink_black("Ink_Black", shadow_transparent=False, backface_cull=False)
M_OUTLINE = make_ink_black("Outline_Black", shadow_transparent=True, backface_cull=True)

for ob, mat in [(body, M_SKIN), (head, M_SKIN), (face_v1, M_INK), (face_v2, M_INK)]:
    ob.data.materials.clear()
    ob.data.materials.append(mat)

# Bold, sharp uniform black silhouette outline on body/head (tapered lightly ONLY on thin fingers so fingers stay crisp!)
vg_ol = body.vertex_groups.new(name="Outline_Weight")
for v in body.data.vertices:
    if abs(v.co.x) > 0.35 and v.co.z < 0.85:
        w = 0.38  # fingers
    elif abs(v.co.x) > 0.35 and v.co.z < 0.93:
        w = 0.68  # palm
    else:
        w = 1.0   # bold uniform silhouette across head, torso, arms, legs, feet!
    vg_ol.add([v.index], w, 'REPLACE')

body.data.materials.append(M_OUTLINE)
ol = body.modifiers.new("Outline", 'SOLIDIFY')
ol.thickness = 0.0085
ol.offset = 1.0
ol.use_flip_normals = True
ol.use_rim = False
ol.material_offset = 1
ol.material_offset_rim = 1
ol.use_quality_normals = True
ol.vertex_group = "Outline_Weight"
ol.thickness_vertex_group = 0.35

head.data.materials.append(M_OUTLINE)
ol_h = head.modifiers.new("Outline", 'SOLIDIFY')
ol_h.thickness = 0.0085
ol_h.offset = 1.0
ol_h.use_flip_normals = True
ol_h.use_rim = False
ol_h.material_offset = 1
ol_h.material_offset_rim = 1
ol_h.use_quality_normals = True

# ------------------------------------------------------------------ 2. 56-Bone Mixamo / Unity-Humanoid Rig (1.796m adult male)
arm_data = bpy.data.armatures.new("GS_Minimal_Human_Rig")
arm = bpy.data.objects.new("GS_Minimal_Human_Rig", arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones

def add_bone(name, head_pt, tail_pt, parent=None, connect=False, deform=True):
    b = eb.new(name)
    b.head = Vector(head_pt); b.tail = Vector(tail_pt)
    b.use_deform = deform
    if parent:
        b.parent = eb[parent]; b.use_connect = connect
    return b

# Core spine & head
add_bone("Hips",   (0.0, -0.015, 0.910), (0.0, -0.015, 1.030))
add_bone("Spine",  (0.0, -0.015, 1.030), (0.0, -0.012, 1.155), "Hips", True)
add_bone("Spine1", (0.0, -0.012, 1.155), (0.0, -0.010, 1.285), "Spine", True)
add_bone("Spine2", (0.0, -0.010, 1.285), (0.0, -0.012, 1.405), "Spine1", True)
add_bone("Neck",   (0.0, -0.012, 1.405), (0.0, -0.012, 1.505), "Spine2", True)
add_bone("Head",   (0.0, -0.012, 1.505), (0.0, -0.012, 1.795), "Neck", True)

for side_name, sx in [("Left", 1.0), ("Right", -1.0)]:
    def pt(x, y, z): return (sx * x, y, z)
    sh = Vector(pt(0.195, 0.025, 1.355))
    el = Vector(pt(0.325, 0.026, 1.145))
    wr = Vector(pt(0.412, 0.010, 0.930))
    ht = Vector(pt(0.426, -0.006, 0.835))

    add_bone(f"{side_name}Shoulder",     pt(0.045, 0.012, 1.365), sh, "Spine2", False)
    add_bone(f"{side_name}Arm",          sh, el, f"{side_name}Shoulder", True)
    add_bone(f"{side_name}ArmTwist",     sh.lerp(el, 0.5), el, f"{side_name}Arm", False)
    add_bone(f"{side_name}ForeArm",      el, wr, f"{side_name}Arm", True)
    add_bone(f"{side_name}ForeArmTwist", el.lerp(wr, 0.5), wr, f"{side_name}ForeArm", False)
    add_bone(f"{side_name}Hand",         wr, ht, f"{side_name}ForeArm", True)

    # 5 Fingers x 3 joints each (placed directly from face set landmarks!)
    f_fs = {
        "Thumb":  (359, 285, 284),
        "Index":  (278, 283, 282),
        "Middle": (277, 279, 272),
        "Ring":   (280, 274, 275),
        "Pinky":  (281, 286, 276),
    }
    s_key = "L" if sx > 0 else "R"
    for fname, (f1, f2, f3) in f_fs.items():
        p1 = lm_avg(f1, s_key)
        p2 = lm_avg(f2, s_key)
        p3 = lm_avg(f3, s_key)
        d12 = (p2 - p1)
        d23 = (p3 - p2)
        j0 = p1 - d12 * 0.45
        j1 = 0.5 * (p1 + p2)
        j2 = 0.5 * (p2 + p3)
        j3 = p3 + d23 * 0.55
        add_bone(f"{side_name}Hand{fname}1", j0, j1, f"{side_name}Hand", False)
        add_bone(f"{side_name}Hand{fname}2", j1, j2, f"{side_name}Hand{fname}1", True)
        add_bone(f"{side_name}Hand{fname}3", j2, j3, f"{side_name}Hand{fname}2", True)

    # Legs & Smooth Feet
    add_bone(f"{side_name}UpLeg",   pt(0.092, -0.012, 0.860), pt(0.098, -0.018, 0.490), "Hips", False)
    add_bone(f"{side_name}Leg",     pt(0.098, -0.018, 0.490), pt(0.104,  0.010, 0.095), f"{side_name}UpLeg", True)
    add_bone(f"{side_name}Foot",    pt(0.104,  0.010, 0.095), pt(0.125, -0.105, 0.028), f"{side_name}Leg", True)
    add_bone(f"{side_name}ToeBase", pt(0.125, -0.105, 0.028), pt(0.132, -0.180, 0.015), f"{side_name}Foot", True)

bpy.ops.armature.select_all(action='SELECT')
bpy.ops.armature.calculate_roll(type='GLOBAL_POS_Y')
bpy.ops.object.mode_set(mode='OBJECT')
print(f"GS_Minimal_Human_Rig created: {len(arm_data.bones)} bones")

# ------------------------------------------------------------------ 3. Clean Skinning
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

arm_mod = [m for m in body.modifiers if m.type == 'ARMATURE'][0]
arm_mod.use_deform_preserve_volume = True
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_move_to_index(modifier=arm_mod.name, index=0)

bpy.ops.object.mode_set(mode='WEIGHT_PAINT')
bpy.ops.object.vertex_group_smooth(group_select_mode='BONE_DEFORM', factor=0.35, repeat=2)
bpy.ops.object.vertex_group_limit_total(group_select_mode='BONE_DEFORM', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='BONE_DEFORM', lock_active=False)
bpy.ops.object.mode_set(mode='OBJECT')

deform_names = {b.name for b in arm_data.bones if b.use_deform}
deform_indices = {vg.index for vg in body.vertex_groups if vg.name in deform_names}
unweighted = sum(1 for v in body.data.vertices if sum(g.weight for g in v.groups if g.group in deform_indices) < 0.01)
print(f"GS_Minimal_Human_Body unweighted vertices: {unweighted}")

# Rigid Head skinning on V1 Line & V2 Almonds
for ob in (head, face_v1, face_v2):
    vg = ob.vertex_groups.new(name="Head")
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    ob.parent = arm
    am = ob.modifiers.new("Armature", 'ARMATURE')
    am.object = arm
    am.use_deform_preserve_volume = True
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_move_to_index(modifier=am.name, index=0)

bpy.ops.wm.save_as_mainfile(filepath=WIP + "/02_rigged.blend")
print("SAVED wip/02_rigged.blend")

# ------------------------------------------------------------------ 4. Studio Lighting + QA Renders (Head Close-Up Front/3-4/Side + Full 4-View)
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.view_settings.view_transform = 'Standard'
scene.render.film_transparent = False

world = bpy.data.worlds.new("SculptStudioWorld")
scene.world = world; world.use_nodes = True
wnt = world.node_tree; wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld"); lp = wnt.nodes.new("ShaderNodeLightPath")
bc = wnt.nodes.new("ShaderNodeBackground"); bc.inputs[0].default_value = (0.935, 0.942, 0.958, 1.0); bc.inputs[1].default_value = 1.0
ba = wnt.nodes.new("ShaderNodeBackground"); ba.inputs[0].default_value = (0.72, 0.78, 0.90, 1.0); ba.inputs[1].default_value = 0.16
wm = wnt.nodes.new("ShaderNodeMixShader")
wnt.links.new(lp.outputs["Is Camera Ray"], wm.inputs["Fac"])
wnt.links.new(ba.outputs["Background"], wm.inputs[1]); wnt.links.new(bc.outputs["Background"], wm.inputs[2])
wnt.links.new(wm.outputs["Shader"], wout.inputs["Surface"])

def add_sun(name, rot_deg, energy):
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = energy
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)

add_sun("Key",  (40, 18, -36), 2.3)
add_sun("Fill", (65, 0,  140), 0.35)

cd = bpy.data.cameras.new("Cam"); cd.lens = 65
cam = bpy.data.objects.new("Cam", cd); scene.collection.objects.link(cam); scene.camera = cam

def look_at(obj, loc, target):
    obj.location = Vector(loc)
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

# Head close-ups: V1 Front, V2 Front, V2 3/4, V2 Side (check NO ears, NO mouth, NO nose detail, flush almonds!)
scene.render.resolution_x = 420; scene.render.resolution_y = 420
cd.lens = 80
face_v1.hide_render = False; face_v2.hide_render = True
look_at(cam, (0.0, -0.92, 1.63), (0.0, -0.02, 1.63))
scene.render.filepath = WIP + "/qa_h_v1.png"; bpy.ops.render.render(write_still=True)

face_v1.hide_render = True; face_v2.hide_render = False
look_at(cam, (0.0, -0.92, 1.63), (0.0, -0.02, 1.63))
scene.render.filepath = WIP + "/qa_h_v2f.png"; bpy.ops.render.render(write_still=True)

look_at(cam, (0.52, -0.76, 1.65), (0.0, -0.02, 1.63))
scene.render.filepath = WIP + "/qa_h_v234.png"; bpy.ops.render.render(write_still=True)

look_at(cam, (0.92, -0.02, 1.63), (0.0, -0.02, 1.63))
scene.render.filepath = WIP + "/qa_h_v2s.png"; bpy.ops.render.render(write_still=True)

# Full body 4 views
cd.lens = 58
scene.render.resolution_x = 480; scene.render.resolution_y = 720
for vn, cp in [("front", (0.0, -3.55, 0.92)), ("34", (2.05, -2.90, 0.96)), ("side", (3.55, 0.0, 0.92)), ("back", (0.0, 3.55, 0.92))]:
    look_at(cam, cp, (0.0, 0.0, 0.90))
    scene.render.filepath = f"{WIP}/qa_b_{vn}.png"
    bpy.ops.render.render(write_still=True)

print("PHASE 2 QA DONE")
