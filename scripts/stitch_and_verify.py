"""Stitch all multi-panel render sheets, sprite sheets, and verify exported GLBs."""
import os, json, struct
from PIL import Image, ImageDraw, ImageFont

ROOT = "/workspace/characters/gs-minimal-human"
WIP = ROOT + "/wip"
RENDERS = ROOT + "/renders"
SPRITES = ROOT + "/sprites"
MODELS = ROOT + "/models"

def get_font(size):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def make_grid(items, cols, cell_w, cell_h, title, out_path, bg=(236, 239, 244)):
    rows = (len(items) + cols - 1) // cols
    hdr, lbl_h, pad = 64, 38, 18
    W = cols * cell_w + (cols + 1) * pad
    H = hdr + rows * (cell_h + lbl_h) + (rows + 1) * pad
    canvas = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 18), title, fill=(22, 26, 34), font=get_font(28))
    f_lbl = get_font(20)
    for idx, (label, path) in enumerate(items):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = hdr + pad + r * (cell_h + lbl_h + pad)
        im = Image.open(path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y))
        draw.rectangle([x, y, x + cell_w - 1, y + cell_h - 1], outline=(185, 192, 204), width=2)
        draw.text((x + 8, y + cell_h + 7), label, fill=(32, 38, 48), font=f_lbl)
    canvas.save(out_path, quality=95)
    print("Saved:", out_path)

# 1. 4-View Sheets (V1 Line & V2 Almonds)
for mode, name, out in [
    ("v1", "GS MINIMAL HUMAN — V1 HORIZONTAL LINE (4-VIEW TURNAROUND)", RENDERS + "/views_v1_line.png"),
    ("v2", "GS MINIMAL HUMAN — V2 HORIZONTAL ALMONDS (4-VIEW TURNAROUND)", RENDERS + "/views_v2_almonds.png"),
]:
    make_grid([
        ("Front", f"{WIP}/view_{mode}_front.png"),
        ("3/4 View", f"{WIP}/view_{mode}_34.png"),
        ("Side Profile", f"{WIP}/view_{mode}_side.png"),
        ("Back View", f"{WIP}/view_{mode}_back.png"),
    ], 4, 520, 650, name, out)

# 2. Face Comparison Sheet
make_grid([
    ("V1: Sketched Horizontal Line (Front)", f"{WIP}/face_v1_f.png"),
    ("V1: Sketched Horizontal Line (3/4)", f"{WIP}/face_v1_34.png"),
    ("V2: Minimalist Horizontal Almonds (Front)", f"{WIP}/face_v2_f.png"),
    ("V2: Minimalist Horizontal Almonds (3/4)", f"{WIP}/face_v2_34.png"),
], 4, 520, 520, "GS MINIMAL HUMAN — FACE COMPARISON (V1 LINE vs V2 HORIZONTAL ALMONDS)", RENDERS + "/face_comparison.png")

# 3. V2 Expression Sheet (4x2)
exprs = ["Neutral", "Blink", "Happy", "Focused", "Angry", "Sad", "Surprised", "Cool"]
make_grid([(e, f"{WIP}/expr_{e}.png") for e in exprs], 4, 460, 460,
          "GS MINIMAL HUMAN — V2 HORIZONTAL ALMOND EXPRESSIONS (8 MORPH TARGETS)", RENDERS + "/v2_expression_sheet.png")

# 4. Rig Test Sheet (3x2)
make_grid([
    ("Baby Freeze", f"{WIP}/rig_01_freeze.png"),
    ("Headspin (Inverted)", f"{WIP}/rig_02_headspin.png"),
    ("Windmill Sweep", f"{WIP}/rig_03_windmill.png"),
    ("Deep Squat (Footwork)", f"{WIP}/rig_04_squat.png"),
    ("Arms Overhead Reach", f"{WIP}/rig_05_overhead.png"),
    ("Toprock Stance", f"{WIP}/rig_06_toprock.png"),
], 3, 560, 560, "GS MINIMAL HUMAN — 56-BONE RIG STRESS TEST (EXTREME POSES)", RENDERS + "/rig_test_sheet.png")

# 5. 8-Angle Turntable Sheet (every 45 deg: frames 0, 4, 9, 13, 18, 22, 27, 31)
tt_angles = [(0, 0), (45, 4), (90, 9), (135, 13), (180, 18), (225, 22), (270, 27), (315, 31)]
make_grid([(f"{deg}°", f"{WIP}/turntable_frames/frame_{fi:03d}.png") for deg, fi in tt_angles],
          4, 480, 480, "GS MINIMAL HUMAN — 360° TURNTABLE (8 ANGLES)", RENDERS + "/turntable_sheet.png")

# 6. Transparent Sprite Sheets (Idle & Toprock, 4 frames horizontal)
for tag in ["idle", "toprock"]:
    sheet = Image.new("RGBA", (512 * 4, 512), (0, 0, 0, 0))
    for i in range(4):
        im = Image.open(f"{WIP}/sp_{tag}_{i}.png").convert("RGBA")
        sheet.paste(im, (i * 512, 0))
    sheet.save(f"{SPRITES}/{tag}_sheet.png")
    print("Saved sprite sheet:", f"{SPRITES}/{tag}_sheet.png")

# 7. Verify all 3 GLBs (JSON inspection)
for fn in ["gs_minimal_human.glb", "gs_minimal_human_v1_line.glb", "gs_minimal_human_v2_almonds.glb"]:
    p = os.path.join(MODELS, fn)
    with open(p, "rb") as f:
        data = f.read()
    jlen = struct.unpack("<I", data[12:16])[0]
    g = json.loads(data[20:20+jlen].decode("utf-8"))
    tris = 0
    morphs = 0
    for m in g.get("meshes", []):
        for prim in m.get("primitives", []):
            if "indices" in prim:
                tris += g["accessors"][prim["indices"]]["count"] // 3
            morphs += len(prim.get("targets", []))
    joints = len(g["skins"][0]["joints"]) if g.get("skins") else 0
    anims = [a.get("name") for a in g.get("animations", [])]
    emissive = [m.get("name") for m in g.get("materials", []) if any(v > 0 for v in m.get("emissiveFactor", [0,0,0]))]
    print(f"GLB {fn}: size={len(data)//1024}KB tris={tris} joints={joints} morph_targets={morphs} anims={len(anims)} {anims} emissive={emissive}")
