"""Phase 3: Build 7 In-Place Breaking Actions for GS Minimal Human and Save Final .blend Models."""
import bpy, math
from mathutils import Vector, Euler

ROOT = "/workspace/characters/gs-minimal-human"
WIP = ROOT + "/wip"
MODELS = ROOT + "/models"

bpy.ops.wm.open_mainfile(filepath=WIP + "/02_rigged.blend")
scene = bpy.context.scene
scene.render.fps = 24

arm = bpy.data.objects["GS_Minimal_Human_Rig"]
face_v1 = bpy.data.objects["Face_V1_Line"]
face_v2 = bpy.data.objects["Face_V2_Almonds"]
pb = arm.pose.bones
REST_M = {b.name: b.bone.matrix_local.to_3x3() for b in pb}

def reset_pose():
    for b in pb:
        b.location = (0, 0, 0)
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1, 0, 0, 0)
        b.scale = (1, 1, 1)

def pose_char(name, rx=0.0, ry=0.0, rz=0.0, loc=None):
    b = pb[name]; b.rotation_mode = 'QUATERNION'
    R_char = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()
    M = REST_M[name]
    b.rotation_quaternion = (M.transposed() @ R_char @ M).to_quaternion()
    if loc is not None: b.location = M.transposed() @ Vector(loc)

def key_all(frame):
    for b in pb:
        b.keyframe_insert(data_path="rotation_quaternion", frame=frame)
        if b.name == "Hips":
            b.keyframe_insert(data_path="location", frame=frame)

def make_action(name, frame_end, build_fn):
    act = bpy.data.actions.new(name=name)
    act.use_fake_user = True
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = act
    reset_pose()
    build_fn()
    if hasattr(act, "layers"):
        for layer in act.layers:
            for strip in layer.strips:
                if hasattr(strip, "channelbags"):
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points:
                                kp.interpolation = 'BEZIER'
                                kp.handle_left_type = 'AUTO_CLAMPED'
                                kp.handle_right_type = 'AUTO_CLAMPED'
    print(f"Built action: {name} (1..{frame_end})")
    return act

def curl_fingers(side, amount=0.5):
    sg = 1.0 if side == "Left" else -1.0
    for f in ["Index", "Middle", "Ring", "Pinky"]:
        pose_char(f"{side}Hand{f}1", ry=-sg * 16 * amount)
        pose_char(f"{side}Hand{f}2", ry=-sg * 24 * amount)
        pose_char(f"{side}Hand{f}3", ry=-sg * 18 * amount)
    pose_char(f"{side}HandThumb1", rx=-10 * amount, ry=-sg * 12 * amount)
    pose_char(f"{side}HandThumb2", rx=-12 * amount)

def build_apose():
    reset_pose(); key_all(1); key_all(2)

def build_idle():
    for frame in [1, 13, 25, 37, 49]:
        t = (frame - 1) / 48.0 * 2.0 * math.pi
        bounce = -0.055 - 0.03 * (0.5 - 0.5 * math.cos(2 * t))
        sway = math.sin(t)
        reset_pose()
        pose_char("Hips", rx=-4, ry=2.5 * sway, rz=-10 + 4 * sway, loc=(0.018 * sway, 0, bounce))
        pose_char("Spine", rx=5 + 2 * math.sin(2 * t), rz=4)
        pose_char("Spine1", rx=4, rz=4)
        pose_char("Head", rx=-4 + 3 * math.sin(2 * t), rz=5 - 3 * sway)
        pose_char("LeftArm", rx=-14, ry=-16 + 4 * sway, rz=8)
        pose_char("LeftForeArm", rx=-32 - 6 * math.sin(2 * t))
        pose_char("RightArm", rx=-12, ry=18 + 4 * sway, rz=-8)
        pose_char("RightForeArm", rx=-28 - 6 * math.sin(2 * t))
        curl_fingers("Left", 0.55); curl_fingers("Right", 0.55)
        knee = 16 + 10 * (0.5 - 0.5 * math.cos(2 * t))
        pose_char("LeftUpLeg", rx=-knee, ry=-5); pose_char("LeftLeg", rx=knee * 1.45); pose_char("LeftFoot", rx=-knee * 0.45)
        pose_char("RightUpLeg", rx=-knee * 0.9, ry=6); pose_char("RightLeg", rx=knee * 1.35); pose_char("RightFoot", rx=-knee * 0.45)
        key_all(frame)

def build_toprock():
    for frame in [1, 13, 25, 37, 49]:
        t = (frame - 1) / 48.0 * 2.0 * math.pi
        s, c = math.sin(t), math.cos(t)
        reset_pose()
        pose_char("Hips", rx=-8, ry=6 * s, rz=24 * s, loc=(0.06 * s, 0, -0.09 - 0.04 * abs(s)))
        pose_char("Spine", rx=8, rz=-10 * s); pose_char("Spine1", rx=6, rz=-8 * s)
        pose_char("Head", rx=-10, ry=-5 * s, rz=-12 * s)
        pose_char("LeftArm", rx=-28 + 20 * c, ry=-38 + 24 * s, rz=18 * s)
        pose_char("LeftForeArm", rx=-58 - 18 * s)
        pose_char("RightArm", rx=-28 - 20 * c, ry=38 + 24 * s, rz=18 * s)
        pose_char("RightForeArm", rx=-58 + 18 * s)
        curl_fingers("Left", 0.35); curl_fingers("Right", 0.35)
        pose_char("LeftUpLeg", rx=-32 - 22 * max(0.0, s), ry=-12 * c, rz=-14 * s); pose_char("LeftLeg", rx=44 + 26 * max(0.0, -s)); pose_char("LeftFoot", rx=-12)
        pose_char("RightUpLeg", rx=-32 - 22 * max(0.0, -s), ry=12 * c, rz=-14 * s); pose_char("RightLeg", rx=44 + 26 * max(0.0, s)); pose_char("RightFoot", rx=-12)
        key_all(frame)

def build_sixstep():
    for frame in [1, 9, 17, 25, 33, 41, 49]:
        t = (frame - 1) / 48.0 * 2.0 * math.pi
        s, c = math.sin(t), math.cos(t)
        reset_pose()
        pose_char("Hips", rx=24, ry=10 * s, rz=28 * s, loc=(0.07 * s, 0.05 * c, -0.40))
        pose_char("Spine", rx=20, rz=-10 * s); pose_char("Head", rx=-32, rz=-12 * s)
        pose_char("LeftArm", rx=-52 + 18 * s, ry=-26 - 14 * c); pose_char("LeftForeArm", rx=-22 + 12 * s)
        pose_char("RightArm", rx=-52 - 18 * s, ry=26 + 14 * c); pose_char("RightForeArm", rx=-22 - 12 * s)
        curl_fingers("Left", 0.15); curl_fingers("Right", 0.15)
        pose_char("LeftUpLeg", rx=-92 - 18 * s, ry=-18 - 14 * c); pose_char("LeftLeg", rx=104 + 14 * s); pose_char("LeftFoot", rx=-14)
        pose_char("RightUpLeg", rx=-92 + 18 * s, ry=18 + 14 * c); pose_char("RightLeg", rx=104 - 14 * s); pose_char("RightFoot", rx=-14)
        key_all(frame)

def build_freeze_baby():
    for frame in [1, 13, 25]:
        b = 1.0 if frame == 13 else 0.0
        reset_pose()
        pose_char("Hips", rx=-38, ry=112 + 2.5 * b, rz=18, loc=(0.0, 0.0, -0.32 + 0.01 * b))
        pose_char("Spine", rx=12, ry=-12, rz=10); pose_char("Spine1", rx=12, ry=-10, rz=10)
        pose_char("Head", rx=-20, ry=-18, rz=15)
        pose_char("RightArm", rx=-56, ry=38, rz=18); pose_char("RightForeArm", rx=-76); pose_char("RightHand", rx=42)
        pose_char("LeftArm", rx=-46, ry=-32, rz=-15); pose_char("LeftForeArm", rx=-52); pose_char("LeftHand", rx=45)
        curl_fingers("Left", 0.15); curl_fingers("Right", 0.15)
        pose_char("LeftUpLeg", rx=-95, ry=-25, rz=15); pose_char("LeftLeg", rx=98)
        pose_char("RightUpLeg", rx=-55, ry=35, rz=-20); pose_char("RightLeg", rx=68)
        key_all(frame)

def build_windmill():
    for step in range(9):
        frame = 1 + step * 6; ang = step * 45.0; rad = math.radians(ang)
        reset_pose()
        pose_char("Hips", rx=-126 + 8 * math.sin(rad), ry=18 * math.cos(rad), rz=ang, loc=(0.0, 0.0, -0.28 + 0.04 * math.sin(2 * rad)))
        pose_char("Spine", rx=-8, ry=-6 * math.cos(rad)); pose_char("Spine1", rx=-6); pose_char("Head", rx=14)
        pose_char("LeftArm", rx=-25, ry=-32); pose_char("LeftForeArm", rx=-48, ry=-12)
        pose_char("RightArm", rx=-25, ry=32); pose_char("RightForeArm", rx=-48, ry=12)
        curl_fingers("Left", 0.20); curl_fingers("Right", 0.20)
        pose_char("LeftUpLeg", rx=-18 + 14 * math.sin(rad), ry=-48); pose_char("LeftLeg", rx=8)
        pose_char("RightUpLeg", rx=-18 - 14 * math.sin(rad), ry=48); pose_char("RightLeg", rx=8)
        key_all(frame)

def build_headspin():
    for step in range(9):
        frame = 1 + step * 4; ang = step * 45.0
        reset_pose()
        pose_char("Hips", rx=180, ry=0, rz=ang, loc=(0.0, 0.0, 0.16))
        pose_char("Spine", rx=-5); pose_char("Head", rx=5)
        pose_char("LeftArm", rx=-15, ry=-62); pose_char("LeftForeArm", rx=-20, ry=-12)
        pose_char("RightArm", rx=-15, ry=62); pose_char("RightForeArm", rx=-20, ry=12)
        curl_fingers("Left", 0.30); curl_fingers("Right", 0.30)
        pose_char("LeftUpLeg", rx=-18, ry=-42); pose_char("LeftLeg", rx=24)
        pose_char("RightUpLeg", rx=-18, ry=42); pose_char("RightLeg", rx=24)
        key_all(frame)

make_action("APose_Rest", 2, build_apose)
make_action("Idle", 49, build_idle)
make_action("Toprock", 49, build_toprock)
make_action("Sixstep", 49, build_sixstep)
make_action("Freeze_Baby", 25, build_freeze_baby)
make_action("Windmill", 49, build_windmill)
make_action("Headspin", 37, build_headspin)

arm.animation_data.action = bpy.data.actions["APose_Rest"]
scene.frame_set(1); reset_pose()

face_v1.hide_viewport = True; face_v1.hide_render = True
face_v2.hide_viewport = False; face_v2.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=MODELS + "/gs_minimal_human.blend")

bpy.data.objects.remove(face_v1, do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=MODELS + "/gs_minimal_human_v2_almonds.blend")

bpy.ops.wm.open_mainfile(filepath=MODELS + "/gs_minimal_human.blend")
bpy.data.objects["Face_V1_Line"].hide_viewport = False
bpy.data.objects["Face_V1_Line"].hide_render = False
bpy.data.objects.remove(bpy.data.objects["Face_V2_Almonds"], do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=MODELS + "/gs_minimal_human_v1_line.blend")
print("PHASE 3 COMPLETE")
