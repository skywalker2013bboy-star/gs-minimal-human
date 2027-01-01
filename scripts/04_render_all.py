"""Phase 4: Render Complete Deliverable Suite for GS Minimal Human."""
import bpy, math, os
from mathutils import Vector, Euler

ROOT = "/workspace/characters/gs-minimal-human"
MODELS = ROOT + "/models"
RENDERS = ROOT + "/renders"
SPRITES = ROOT + "/sprites"
WIP = ROOT + "/wip"
TT_DIR = WIP + "/turntable_frames"
os.makedirs(TT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=MODELS + "/gs_minimal_human.blend")
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'

arm = bpy.data.objects["GS_Minimal_Human_Rig"]
face_v1 = bpy.data.objects["Face_V1_Line"]
face_v2 = bpy.data.objects["Face_V2_Almonds"]
pb = arm.pose.bones
REST_M = {b.name: b.bone.matrix_local.to_3x3() for b in pb}

def set_bg(transparent=False):
    scene.render.film_transparent = transparent
    scene.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    nt = scene.world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    lp = nt.nodes.new("ShaderNodeLightPath")
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs[0].default_value = (0.89, 0.91, 0.94, 1.0)
    bg_cam.inputs[1].default_value = 1.0
    bg_env = nt.nodes.new("ShaderNodeBackground")
    bg_env.inputs[0].default_value = (0.14, 0.16, 0.21, 1.0)
    bg_env.inputs[1].default_value = 0.28
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(bg_env.outputs["Background"], mix.inputs[1])
    nt.links.new(bg_cam.outputs["Background"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

def set_face(mode):
    face_v1.hide_render = (mode != "v1"); face_v1.hide_viewport = (mode != "v1")
    face_v2.hide_render = (mode != "v2"); face_v2.hide_viewport = (mode != "v2")

def set_expr(expr_name="Neutral"):
    if face_v2.data.shape_keys:
        for kb in face_v2.data.shape_keys.key_blocks:
            if kb.name != "Basis":
                kb.value = 1.0 if kb.name == expr_name else 0.0

def reset_pose():
    if arm.animation_data: arm.animation_data.action = None
    for b in pb:
        b.location = (0, 0, 0); b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1, 0, 0, 0); b.scale = (1, 1, 1)

def pose_char(name, rx=0.0, ry=0.0, rz=0.0, loc=None):
    b = pb[name]; b.rotation_mode = 'QUATERNION'
    R_char = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()
    M = REST_M[name]
    b.rotation_quaternion = (M.transposed() @ R_char @ M).to_quaternion()
    if loc is not None: b.location = M.transposed() @ Vector(loc)

def curl_fingers(side, amount=0.5):
    sg = 1.0 if side == "Left" else -1.0
    for f in ["Index", "Middle", "Ring", "Pinky"]:
        pose_char(f"{side}Hand{f}1", ry=-sg * 16 * amount)
        pose_char(f"{side}Hand{f}2", ry=-sg * 24 * amount)
        pose_char(f"{side}Hand{f}3", ry=-sg * 18 * amount)
    pose_char(f"{side}HandThumb1", rx=-10 * amount, ry=-sg * 12 * amount)
    pose_char(f"{side}HandThumb2", rx=-12 * amount)

def apply_hero_pose():
    """Confident minimalist athletic / bboy stance showing clean anatomical silhouette."""
    reset_pose()
    pose_char("Hips", rx=-5, ry=3, rz=-14, loc=(0.0, 0.0, -0.055))
    pose_char("Spine", rx=6, rz=8); pose_char("Spine1", rx=4, rz=8)
    pose_char("Head", rx=-4, ry=-3, rz=12)
    pose_char("LeftArm", rx=-16, ry=28, rz=14); pose_char("LeftForeArm", rx=-48, rz=18)
    pose_char("RightArm", rx=-12, ry=-28, rz=-12); pose_char("RightForeArm", rx=-32, rz=-14)
    curl_fingers("Left", 0.55); curl_fingers("Right", 0.40)
    pose_char("LeftUpLeg", rx=-18, ry=-8, rz=-8); pose_char("LeftLeg", rx=24); pose_char("LeftFoot", rx=-6)
    pose_char("RightUpLeg", rx=-10, ry=10, rz=8); pose_char("RightLeg", rx=14); pose_char("RightFoot", rx=-4)


# Self-contained studio world + 3-point lighting + camera
if scene.world is None:
    scene.world = bpy.data.worlds.new("StudioWorld")
scene.world.use_nodes = True

for obj in list(bpy.data.objects):
    if obj.type in ('CAMERA', 'LIGHT'):
        bpy.data.objects.remove(obj, do_unlink=True)

def add_light(name, ltype, loc, rot_deg, energy, size=2.0, color=(1,1,1)):
    ld = bpy.data.lights.new(name, type=ltype)
    ld.energy = energy; ld.color = color
    if ltype == 'AREA': ld.size = size
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = Euler([math.radians(a) for a in rot_deg], 'XYZ')
    return lo

# Crisp studio 3-point lighting for smooth 3D mannequin light/shadow split + soft rim
add_light("KeySun", 'SUN', (3.0, -3.0, 4.5), (46, 0, 52), energy=2.1, color=(1.0, 0.99, 0.96))
add_light("FillArea", 'AREA', (-3.4, -2.2, 1.6), (72, 0, -58), energy=14.0, size=3.5, color=(0.76, 0.84, 1.0))
add_light("RimArea", 'AREA', (-2.0, 3.0, 2.4), (115, 0, -148), energy=55.0, size=2.0, color=(0.95, 0.98, 1.0))

cd = bpy.data.cameras.new("MainCam")
cam = bpy.data.objects.new("MainCam", cd)
scene.collection.objects.link(cam)
scene.camera = cam

# Ensure rich smooth 3D stylized light/shadow split + subtle gradient on Mannequin_OffWhite_3D
m_body = bpy.data.materials.get("Mannequin_OffWhite_3D")
if m_body and m_body.use_nodes:
    for node in m_body.node_tree.nodes:
        if node.type == 'VALTORGB':
            cr = node.color_ramp
            cr.interpolation = 'EASE'
            while len(cr.elements) > 2:
                cr.elements.remove(cr.elements[-1])
            cr.elements[0].position = 0.08; cr.elements[0].color = (0.56, 0.60, 0.68, 1.0)
            cr.elements[1].position = 0.62; cr.elements[1].color = (0.97, 0.96, 0.94, 1.0)
            e_mid = cr.elements.new(0.28); e_mid.color = (0.76, 0.79, 0.85, 1.0)
            e_hi  = cr.elements.new(0.88); e_hi.color  = (1.00, 0.99, 0.98, 1.0)


def set_cam(loc, target, lens=65.0):
    cam.location = Vector(loc); cam.data.lens = lens
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

def render_to(path, w=768, h=768):
    scene.render.resolution_x = w; scene.render.resolution_y = h
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

# 1. HERO RENDERS (1024x1024, plain light studio background)
set_bg(False); apply_hero_pose()
set_cam((0.92, -3.55, 1.02), (0.0, 0.0, 0.89), lens=65.0)
set_face("v1"); render_to(RENDERS + "/hero_v1_line.png", 1024, 1024)
set_face("v2"); set_expr("Neutral"); render_to(RENDERS + "/hero_v2_almonds.png", 1024, 1024)

# 2. 4-VIEW TURNAROUND FRAMES (Front, 3/4, Side, Back) in clean neutral A-Pose
reset_pose()
for mode in ["v1", "v2"]:
    set_face(mode); set_expr("Neutral")
    for tag, loc in [
        ("front", (0.0, -3.85, 0.92)),
        ("34",    (2.35, -3.05, 0.96)),
        ("side",  (3.85, 0.0, 0.92)),
        ("back",  (0.0, 3.85, 0.92)),
    ]:
        set_cam(loc, (0.0, 0.0, 0.89), lens=65.0)
        render_to(f"{WIP}/view_{mode}_{tag}.png", 640, 800)

# 3. FACE COMPARISON CLOSE-UPS (V1 Line vs V2 Horizontal Almonds)
reset_pose()
for mode, tag in [("v1", "v1_f"), ("v2", "v2_f")]:
    set_face(mode); set_expr("Neutral")
    set_cam((0.0, -0.82, 1.66), (0.0, -0.02, 1.64), lens=88.0)
    render_to(f"{WIP}/face_{tag}.png", 640, 640)
for mode, tag in [("v1", "v1_34"), ("v2", "v2_34")]:
    set_face(mode); set_expr("Neutral")
    set_cam((0.46, -0.68, 1.67), (0.0, -0.02, 1.64), lens=88.0)
    render_to(f"{WIP}/face_{tag}.png", 640, 640)

# 4. V2 EXPRESSION SHEET (8 Minimalist Horizontal Almond Expressions)
set_face("v2")
for expr in ["Neutral", "Blink", "Happy", "Focused", "Angry", "Sad", "Surprised", "Cool"]:
    set_expr(expr)
    set_cam((0.14, -0.78, 1.66), (0.0, -0.02, 1.64), lens=88.0)
    render_to(f"{WIP}/expr_{expr}.png", 512, 512)
set_expr("Neutral")

# 5. RIG TEST SHEET (6 Extreme Athletic/Breaking Poses)
set_face("v2"); set_expr("Focused")
# 5a: Baby Freeze
arm.animation_data.action = bpy.data.actions["Freeze_Baby"]; scene.frame_set(13)
set_cam((0.65, -2.65, 0.72), (0.0, 0.0, 0.58), lens=55.0)
render_to(f"{WIP}/rig_01_freeze.png", 640, 640)
# 5b: Headspin (Inverted)
arm.animation_data.action = bpy.data.actions["Headspin"]; scene.frame_set(1)
set_cam((0.75, -3.25, 0.92), (0.0, 0.0, 0.92), lens=58.0)
render_to(f"{WIP}/rig_02_headspin.png", 640, 640)
# 5c: Windmill Sweep
arm.animation_data.action = bpy.data.actions["Windmill"]; scene.frame_set(13)
set_cam((0.55, -2.85, 0.98), (0.0, 0.0, 0.65), lens=55.0)
render_to(f"{WIP}/rig_03_windmill.png", 640, 640)
# 5d: Deep Squat (Footwork)
arm.animation_data.action = bpy.data.actions["Sixstep"]; scene.frame_set(1)
set_cam((1.05, -2.65, 0.85), (0.0, 0.0, 0.62), lens=58.0)
render_to(f"{WIP}/rig_04_squat.png", 640, 640)
# 5e: Arms Overhead Reach
reset_pose()
pose_char("Hips", rx=-4, loc=(0, 0, -0.02))
pose_char("Spine", rx=-6); pose_char("Head", rx=-10)
pose_char("LeftShoulder", ry=-6); pose_char("LeftArm", ry=-110, rx=-8); pose_char("LeftForeArm", rx=-10)
pose_char("RightShoulder", ry=6); pose_char("RightArm", ry=110, rx=-8); pose_char("RightForeArm", rx=-10)
pose_char("LeftUpLeg", rx=-10, ry=-8); pose_char("LeftLeg", rx=14)
pose_char("RightUpLeg", rx=-10, ry=8); pose_char("RightLeg", rx=14)
set_cam((0.65, -4.15, 1.15), (0.0, 0.0, 1.05), lens=62.0)
render_to(f"{WIP}/rig_05_overhead.png", 640, 640)
# 5f: Toprock Stance
arm.animation_data.action = bpy.data.actions["Toprock"]; scene.frame_set(13)
set_cam((0.85, -3.55, 0.96), (0.0, 0.0, 0.88), lens=62.0)
render_to(f"{WIP}/rig_06_toprock.png", 640, 640)

# 6. 360 TURNTABLE (36 frames @ 10 deg in hero pose -> MP4, GIF, and 8-angle sheet)
apply_hero_pose(); set_face("v2"); set_expr("Neutral")
for i in range(36):
    ang = math.radians(i * 10.0)
    r = 3.65
    set_cam((r * math.sin(ang), -r * math.cos(ang), 0.98), (0.0, 0.0, 0.89), lens=64.0)
    render_to(f"{TT_DIR}/frame_{i:03d}.png", 640, 640)

# 7. TRANSPARENT GAME SPRITES
set_bg(True)
apply_hero_pose()
set_cam((0.92, -3.55, 1.02), (0.0, 0.0, 0.89), lens=65.0)
set_face("v1"); render_to(SPRITES + "/hero_v1_line.png", 768, 768)
set_face("v2"); set_expr("Neutral"); render_to(SPRITES + "/hero_v2_almonds.png", 768, 768)

arm.animation_data.action = bpy.data.actions["Freeze_Baby"]; scene.frame_set(13)
set_cam((0.65, -2.65, 0.72), (0.0, 0.0, 0.58), lens=55.0)
render_to(SPRITES + "/freeze_baby.png", 768, 768)

arm.animation_data.action = bpy.data.actions["Headspin"]; scene.frame_set(1)
set_cam((0.75, -3.25, 0.92), (0.0, 0.0, 0.92), lens=58.0)
render_to(SPRITES + "/headspin.png", 768, 768)

# Sprite animation frames (Idle 4-frame & Toprock 4-frame)
for act_name, tag in [("Idle", "idle"), ("Toprock", "toprock")]:
    arm.animation_data.action = bpy.data.actions[act_name]
    set_cam((0.85, -3.55, 0.98), (0.0, 0.0, 0.88), lens=62.0)
    for fi, fnum in enumerate([1, 13, 25, 37]):
        scene.frame_set(fnum)
        render_to(f"{WIP}/sp_{tag}_{fi}.png", 512, 512)

print("PHASE 4 BLENDER RENDERS COMPLETE")
