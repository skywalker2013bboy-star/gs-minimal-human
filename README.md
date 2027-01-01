# GS Minimal Human — Base Character Model

Anatomical minimalist adult male base character (~1.77 m / ~7.5 heads tall) built for the **GS** bboy / street-dance game pipeline. Designed with smooth, simplified designer-mannequin anatomical planes, stylized 3D shading with a clean light/shadow split and soft rim, and a **bold, sharp black silhouette outline** from every angle.

## Hero Renders

| V1 — Sketched Horizontal Line | V2 — Minimalist Horizontal Almonds |
| :---: | :---: |
| ![GS Minimal Human V1 Line](renders/hero_v1_line.png) | ![GS Minimal Human V2 Almonds](renders/hero_v2_almonds.png) |

## Design & Minimalist Removals
- **Anatomical Base:** Adult male athletic proportions (~1.774 m, ~7.5 heads tall) derived from Blender Studio's CC0 Human Base Meshes (`GEO-body_male_stylized`), smoothed into clean sculptural designer-mannequin planes rather than a hyper-detailed muscle map.
- **Minimalist Removals:** Smooth human cranium, jaw, and neck with **no ears, no mouth, no nose detail, and no hair**; smooth sock/shoe-like feet with **no toes**; simplified anatomical hands (thumb + 4 fingers for rigging, no nails or knuckle wrinkles).
- **Look:** Smooth 3D stylized off-white mannequin shading (clean light/shadow split with subtle gradient + soft rim & specular) paired with a uniform, bold black inverted-hull silhouette outline (baked into all game-engine exports, 0 emissive materials).

## Two Face Variants (Toggleable + Standalone Exports)
![Face Comparison](renders/face_comparison.png)

- **V1 Line (`Face_V1_Line`):** Single crisp, sketch-style horizontal black line wrapping the face curvature at eye level. No expressions.
- **V2 Almonds (`Face_V2_Almonds`):** Two minimalist flat 2D black horizontal almond-shaped eyes (~1 eye-width apart) sitting flush on the face surface, with **8 minimalist expressions** (`Neutral` / `Basis`, `Blink`, `Happy`, `Focused`, `Angry`, `Sad`, `Surprised`, `Cool`).

![V2 Expression Sheet](renders/v2_expression_sheet.png)

## 4-View Turnarounds & 360° Turntable

| V1 Line Turnaround | V2 Almonds Turnaround |
| :---: | :---: |
| ![V1 4-View](renders/views_v1_line.png) | ![V2 4-View](renders/views_v2_almonds.png) |

![360 Turntable](renders/turntable_360.gif)
![8-Angle Turntable Sheet](renders/turntable_sheet.png)

## 56-Bone Mixamo / Unity-Humanoid Rig & 7 Breaking Actions
![Rig Stress Test](renders/rig_test_sheet.png)

- **Skeleton:** `GS_Minimal_Human_Rig` — **56 bones** (Mixamo / Unity-Humanoid standard naming, including `Left/RightArmTwist`, `Left/RightForeArmTwist`, and 30 finger bones). Max 4 bone influences/vertex, 0 unweighted vertices, `use_deform_preserve_volume = True`, rigid `Head` weighting on head and face meshes.
- **7 In-Place Actions:** `APose_Rest`, `Idle`, `Toprock`, `Sixstep`, `Freeze_Baby`, `Windmill`, `Headspin`.

## File Inventory & Asset Specs

| Export | Variant | Triangles | Bones | Morph Targets | Actions | Emissive |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `models/gs_minimal_human.glb` | Combined (V1 + V2) | 43,676 | 56 | 7 (+ Basis) | 7 | 0 |
| `models/gs_minimal_human_v1_line.glb` | V1 Line Standalone | 42,252 | 56 | 0 | 7 | 0 |
| `models/gs_minimal_human_v2_almonds.glb` | V2 Almonds Standalone | 42,628 | 56 | 7 (+ Basis) | 7 | 0 |

All three variants are provided in `.blend`, `.glb`, `.gltf` + `.bin`, `.fbx`, and `.obj` + `.mtl`.

- `models/` — Combined, V1, and V2 models in `.blend`, `.glb`, `.gltf`+`.bin`, `.fbx`, `.obj`+`.mtl`
- `renders/` — Hero renders, 4-view turnarounds, face comparison, V2 expression sheet, rig test sheet, 8-angle turntable sheet, `turntable_360.mp4`, `turntable_360.gif`
- `sprites/` — Transparent RGBA game sprites (`hero_v1_line.png`, `hero_v2_almonds.png`, `freeze_baby.png`, `headspin.png`, `idle_sheet.png`, `toprock_sheet.png`)
- `scripts/` — Full reproducible Blender 5.3.1 Python build, rig, animation, render, stitch, and export pipeline

## License & Attribution
Base anatomical body proportions derived from [Blender Studio's Human Base Meshes Bundle](https://www.blender.org/download/demo-files/) (CC0). All sculpting, minimalist head/feet/face modeling, rigging, animations, shaders, renders, and scripts created for **GS**.
