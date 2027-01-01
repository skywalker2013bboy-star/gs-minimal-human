"""Phase 2: Crisp Cel-Banded Materials, Bold Black Silhouette Outline, and 56-Bone Mixamo Rig (Rigid Per-Segment Weights)."""
import bpy, math, json
from mathutils import Vector, Euler

ROOT = "/workspace/characters/gs-minimal-human"
WIP = ROOT + "/wip"

bpy.ops.wm.open_mainfile(filepath=WIP + "/01_mesh.blend")
scene = bpy.context.scene
with open(WIP + "/landmarks.json") as f:
    LM = json.load(f)

body_obj = bpy.data.objects["GS_Minimal_Human_Body"]
joints_obj = bpy.data.objects["GS_Minimal_Human_Joints"]
head_obj = bpy.data.objects["GS_Minimal_Human_Head"]
v1_obj = bpy.data.objects["Face_V1_Line"]
v2_obj = bpy.data.objects["Face_V2_Almonds"]

# ==============================================================================
# 1. CRISP CEL-BANDED MATERIALS + BOLD UNIFORM BLACK OUTLINE
# ==============================================================================
def make_cel_material(name, shadow_col, mid_col, lit_col, hi_col, pos_s=0.22, pos_m=0.42, pos_h=0.88):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.65
    bsdf.inputs["Specular IOR Level"].default_value = 0.15

    s2rgb = nt.nodes.new("ShaderNodeShaderToRGB")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    # Crisp flat-ish cel bands (like Blue Scarf Stickman!) so every low-poly facet reads sharply
    cr.interpolation = 'LINEAR'
    cr.elements[0].position = pos_s; cr.elements[0].color = shadow_col
    cr.elements[1].position = pos_m + 0.04; cr.elements[1].color = lit_col
    e1 = cr.elements.new(pos_m - 0.02); e1.color = mid_col
    e2 = cr.elements.new(pos_h); e2.color = hi_col

    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Strength"].default_value = 1.0

    nt.links.new(bsdf.outputs["BSDF"], s2rgb.inputs["Shader"])
    nt.links.new(s2rgb.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], emis.inputs["Color"])
    nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])
    return mat

# Clean crisp off-white cel bands (cool blue-grey shadow band + bright crisp white lit face, Blue Scarf Stickman palette!)
mat_white = make_cel_material(
    "Figure_White_Cel",
    shadow_col=(0.68, 0.73, 0.82, 1.0),
    mid_col=(0.82, 0.86, 0.92, 1.0),
    lit_col=(0.98, 0.98, 0.99, 1.0),
    hi_col=(1.00, 1.00, 1.00, 1.0),
    pos_s=0.14, pos_m=0.34, pos_h=0.86
)

# Dark charcoal-slate articulated joint cores
mat_joint = make_cel_material(
    "Joint_Dark_Cel",
    shadow_col=(0.10, 0.12, 0.16, 1.0),
    mid_col=(0.16, 0.19, 0.24, 1.0),
    lit_col=(0.24, 0.27, 0.33, 1.0),
    hi_col=(0.30, 0.33, 0.40, 1.0),
    pos_s=0.15, pos_m=0.38, pos_h=0.88
)

# Bold Shadow-Transparent Black Silhouette Outline
mat_outline = bpy.data.materials.new("Outline_Black")
mat_outline.use_nodes = True
mat_outline.use_backface_culling = True
nt = mat_outline.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
lp = nt.nodes.new("ShaderNodeLightPath")
trans = nt.nodes.new("ShaderNodeBsdfTransparent")
blk = nt.nodes.new("ShaderNodeEmission")
blk.inputs["Color"].default_value = (0.012, 0.014, 0.020, 1.0)
blk.inputs["Strength"].default_value = 1.0
mix = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
nt.links.new(blk.outputs["Emission"], mix.inputs[1])
nt.links.new(trans.outputs["BSDF"], mix.inputs[2])
nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

# Crisp Ink Black for V1 Line & V2 Almonds
mat_ink = bpy.data.materials.new("Ink_Black")
mat_ink.use_nodes = True
nt = mat_ink.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
blk = nt.nodes.new("ShaderNodeEmission")
blk.inputs["Color"].default_value = (0.012, 0.014, 0.020, 1.0)
blk.inputs["Strength"].default_value = 1.0
nt.links.new(blk.outputs["Emission"], out.inputs["Surface"])

# Assign materials & bold even black outline Solidify modifiers
body_obj.data.materials.clear()
body_obj.data.materials.append(mat_white)
body_obj.data.materials.append(mat_outline)
mod_b = body_obj.modifiers.new("Outline", 'SOLIDIFY')
mod_b.thickness = 0.0125
mod_b.offset = 1.0
mod_b.use_flip_normals = True
mod_b.material_offset = 1
mod_b.vertex_group = "OutlineScale"

joints_obj.data.materials.clear()
joints_obj.data.materials.append(mat_joint)
joints_obj.data.materials.append(mat_outline)
mod_j = joints_obj.modifiers.new("Outline", 'SOLIDIFY')
mod_j.thickness = 0.0090
mod_j.offset = 1.0
mod_j.use_flip_normals = True
mod_j.material_offset = 1

head_obj.data.materials.clear()
head_obj.data.materials.append(mat_white)
head_obj.data.materials.append(mat_outline)
mod_h = head_obj.modifiers.new("Outline", 'SOLIDIFY')
mod_h.thickness = 0.0130
mod_h.offset = 1.0
mod_h.use_flip_normals = True
mod_h.material_offset = 1

for fo in [v1_obj, v2_obj]:
    fo.data.materials.clear()
    fo.data.materials.append(mat_ink)

# ==============================================================================
# 2. 56-BONE MIXAMO / UNITY-HUMANOID ARMATURE (GS_Minimal_Human_Rig)
# ==============================================================================
arm_data = bpy.data.armatures.new("GS_Minimal_Human_Rig")
arm_obj = bpy.data.objects.new("GS_Minimal_Human_Rig", arm_data)
scene.collection.objects.link(arm_obj)
bpy.context.view_layer.objects.active = arm_obj
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones

def add_bone(name, head, tail, parent=None, connected=False):
    b = eb.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    if parent:
        b.parent = eb[parent]
        b.use_connect = connected
    return b

hc = Vector(LM["head_center"])
sh_l = Vector(LM["shoulder_l"]); el_l = Vector(LM["elbow_l"]); wr_l = Vector(LM["wrist_l"])
hp_l = Vector(LM["hip_l"]); kn_l = Vector(LM["knee_l"]); an_l = Vector(LM["ankle_l"])

# Spine chain (6 bones)
add_bone("Hips",   (0, 0, 0.925), (0, 0, 1.010))
add_bone("Spine",  (0, 0, 1.010), (0, 0, 1.125), "Hips", True)
add_bone("Spine1", (0, 0, 1.125), (0, 0, 1.285), "Spine", True)
add_bone("Spine2", (0, 0, 1.285), (0, 0, LM["neck_bot"]), "Spine1", True)
add_bone("Neck",   (0, 0, LM["neck_bot"]), (0, 0, LM["neck_top"]), "Spine2", True)
add_bone("Head",   (0, 0, LM["neck_top"]), (0, 0, hc.z + LM["head_r"]), "Neck", True)

# Arms + Twist + 30 Finger bones + Legs (50 bones -> total 56!)
for side, sg in [("Left", 1.0), ("Right", -1.0)]:
    sh = Vector((sh_l.x * sg, sh_l.y, sh_l.z))
    el = Vector((el_l.x * sg, el_l.y, el_l.z))
    wr = Vector((wr_l.x * sg, wr_l.y, wr_l.z))
    h_dir = (wr - el).normalized()
    h_fwd = Vector((0.0, -1.0, 0.0))
    h_out = h_dir.cross(h_fwd).normalized() * sg
    if h_out.z < 0: h_out = -h_out

    add_bone(f"{side}Shoulder", (0.045 * sg, 0, 1.380), sh, "Spine2")
    add_bone(f"{side}Arm", sh, el, f"{side}Shoulder", True)
    add_bone(f"{side}ArmTwist", sh.lerp(el, 0.5), el, f"{side}Arm")
    add_bone(f"{side}ForeArm", el, wr, f"{side}Arm", True)
    add_bone(f"{side}ForeArmTwist", el.lerp(wr, 0.5), wr, f"{side}ForeArm")
    add_bone(f"{side}Hand", wr, wr + h_dir * 0.088, f"{side}ForeArm", True)

    p_c0 = wr + h_dir * 0.012
    p_c1 = wr + h_dir * 0.090
    for fname, fy, lens in [
        ("Index",   0.025, [0.032, 0.022, 0.018]),
        ("Middle",  0.008, [0.035, 0.025, 0.019]),
        ("Ring",   -0.009, [0.032, 0.022, 0.018]),
        ("Pinky",  -0.025, [0.025, 0.018, 0.015]),
    ]:
        cur = p_c1 + h_fwd * fy
        par = f"{side}Hand"
        for pi, fl in enumerate(lens):
            nxt = cur + h_dir * fl
            bn = f"{side}Hand{fname}{pi+1}"
            add_bone(bn, cur, nxt, par, pi > 0)
            par = bn; cur = nxt

    t_dir = (h_dir * 0.58 + h_fwd * 0.80 - h_out * 0.15).normalized()
    t_cur = p_c0 + h_dir * 0.024 + h_fwd * 0.031 - h_out * 0.004
    par = f"{side}Hand"
    for pi, tl in enumerate([0.028, 0.024, 0.020]):
        t_nxt = t_cur + t_dir * tl
        bn = f"{side}HandThumb{pi+1}"
        add_bone(bn, t_cur, t_nxt, par, pi > 0)
        par = bn; t_cur = t_nxt

    hp = Vector((hp_l.x * sg, hp_l.y, hp_l.z))
    kn = Vector((kn_l.x * sg, kn_l.y, kn_l.z))
    an = Vector((an_l.x * sg, an_l.y, an_l.z))
    add_bone(f"{side}UpLeg", hp, kn, "Hips")
    add_bone(f"{side}Leg", kn, an, f"{side}UpLeg", True)
    add_bone(f"{side}Foot", an, Vector((an.x, -0.095, 0.025)), f"{side}Leg", True)
    add_bone(f"{side}ToeBase", Vector((an.x, -0.095, 0.025)), Vector((an.x, -0.155, 0.020)), f"{side}Foot", True)

bpy.ops.object.mode_set(mode='OBJECT')
print(f"GS_Minimal_Human_Rig created: {len(arm_data.bones)} bones")

# Parent & attach Armature modifier to all character meshes (keeping Outline after Armature!)
for mobj in [body_obj, joints_obj, head_obj, v1_obj, v2_obj]:
    mobj.parent = arm_obj
    amod = mobj.modifiers.new("Armature", 'ARMATURE')
    amod.object = arm_obj
    amod.use_deform_preserve_volume = True
    # Move Armature before Outline so Outline solidifies the deformed mesh!
    if "Outline" in mobj.modifiers:
        bpy.context.view_layer.objects.active = mobj
        bpy.ops.object.modifier_move_to_index(modifier="Armature", index=0)

# Verify 0 unweighted vertices on Body
unw = sum(1 for v in body_obj.data.vertices if not any(body_obj.vertex_groups[g.group].name != "OutlineScale" and g.weight > 0 for g in v.groups))
print(f"Body unweighted vertices: {unw}")

bpy.ops.wm.save_as_mainfile(filepath=WIP + "/02_rigged.blend")
print("PHASE 2 COMPLETE")
