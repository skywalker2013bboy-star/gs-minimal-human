# GS Minimal Human — Low-Poly Segmented Articulated Base Character

Human-proportioned (~1.78 m / ~7.1 heads tall) minimalist articulated base character built for the **GS** bboy / street-dance game pipeline. Combines **Blue Scarf Stickman's** crisp graphic shape language, cel-banded shading, and bold black outline with balanced human proportions and a clean, low-poly segmented boxy body.

## Hero Renders

| V1 — Sketched Horizontal Line | V2 — Minimalist Horizontal Almonds |
| :---: | :---: |
| ![GS Minimal Human V1 Line](renders/hero_v1_line.png) | ![GS Minimal Human V2 Almonds](renders/hero_v2_almonds.png) |

## Design & Shape Language
- **Balanced Human Proportions (~7.1 heads tall):** Slim, long, tapered limbs in the Blue Scarf Stickman spirit with shoulders slightly wider than hips and a readable sphere head (~0.25 m diameter) on a short segmented neck.
- **Clean Low-Poly Segmented Body:** Built from distinct, chamfered/beveled boxy segments — tapered chest block, separate compact waist/abdomen block, tapered pelvis block, 8-sided tapered upper arms, forearms, thighs, and shins, simplified segmented boxy hands (thumb + 4 fingers for rigging), and boxy shoe-block feet with no toes. Zero anatomy (no muscles, pecs, knees, or collarbones).
- **Articulated Ball Joints:** Dark charcoal-slate sphere joints sit cleanly in the seams between segments so the figure reads as an articulated designer action figure and never opens ugly gaps in extreme poses.
- **Crisp Cel Shading & Bold Silhouette:** Clean off-white cel bands that make every beveled plane read sharply, wrapped in a bold, uniform black inverted-hull silhouette outline (baked into all exports, 0 emissive materials).

## Two Face Variants (Toggleable + Standalone Exports)
![Face Comparison](renders/face_comparison.png)

- **V1 Line (`Face_V1_Line`):** Crisp rounded-cap horizontal black line flush on the sphere head at eye level (Blue Scarf Stickman style). No expressions.
- **V2 Almonds (`Face_V2_Almonds`):** Two minimalist flat 2D black horizontal almond eyes (~1 eye-width apart) flush on the head surface, with **8 minimalist expressions** (`Neutral` / `Basis`, `Blink`, `Happy`, `Focused`, `Angry`, `Sad`, `Surprised`, `Cool`).

![V2 Expression Sheet](renders/v2_expression_sheet.png)

## 4-View Turnarounds & 360° Turntable

| V1 Line Turnaround | V2 Almonds Turnaround |
| :---: | :---: |
| ![V1 4-View](renders/views_v1_line.png) | ![V2 4-View](renders/views_v2_almonds.png) |

![360 Turntable](renders/turntable_360.gif)
![8-Angle Turntable Sheet](renders/turntable_sheet.png)

## 56-Bone Mixamo / Unity-Humanoid Rig & 7 Breaking Actions
![Rig Stress Test](renders/rig_test_sheet.png)

- **Skeleton:** `GS_Minimal_Human_Rig` — **56 bones** (Mixamo / Unity-Humanoid standard naming, including `Left/RightArmTwist`, `Left/RightForeArmTwist`, and 30 finger bones). Rigid per-segment weighting (0 unweighted vertices, Preserve Volume enabled) keeps every segment crisp and every joint closed during extreme breaking poses.
- **7 In-Place Actions:** `APose_Rest`, `Idle`, `Toprock`, `Sixstep`, `Freeze_Baby`, `Windmill`, `Headspin`.

## File Inventory & Asset Specs

| Export | Variant | Triangles (incl. baked outline) | Bones | Morph Targets | Actions | Emissive |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `models/gs_minimal_human.glb` | Combined (V1 + V2) | 14,496 | 56 | 7 (+ Basis) | 7 | 0 |
| `models/gs_minimal_human_v1_line.glb` | V1 Line Standalone | 14,440 | 56 | 0 | 7 | 0 |
| `models/gs_minimal_human_v2_almonds.glb` | V2 Almonds Standalone | 14,416 | 56 | 7 (+ Basis) | 7 | 0 |

All three variants are provided in `.blend`, `.glb`, `.gltf` + `.bin`, `.fbx`, and `.obj` + `.mtl`.

- `models/` — Combined, V1, and V2 models in `.blend`, `.glb`, `.gltf`+`.bin`, `.fbx`, `.obj`+`.mtl`
- `renders/` — Hero renders, 4-view turnarounds, face comparison, V2 expression sheet, rig test sheet, 8-angle turntable sheet, `turntable_360.mp4`, `turntable_360.gif`
- `sprites/` — Transparent RGBA game sprites (`hero_v1_line.png`, `hero_v2_almonds.png`, `freeze_baby.png`, `headspin.png`, `idle_sheet.png`, `toprock_sheet.png`)
- `scripts/` — Full reproducible Blender 5.3.1 Python build, rig, animation, render, stitch, and export pipeline
