"""Phase 5: Export GS Minimal Human (Combined, V1 Line, V2 Almonds) to GLB, glTF+bin, FBX, OBJ+MTL."""
import bpy, os

ROOT = "/workspace/characters/gs-minimal-human"
MODELS = ROOT + "/models"

def set_pbr(mat, color, roughness=0.55, spec=0.25, backface_cull=False):
    if not mat: return
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Specular IOR Level"].default_value = spec
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.use_backface_culling = backface_cull

def make_pbr_export_materials():
    set_pbr(bpy.data.materials.get("Figure_White_Cel"), (0.95, 0.95, 0.96, 1.0), roughness=0.50, spec=0.30)
    set_pbr(bpy.data.materials.get("Joint_Dark_Cel"),   (0.16, 0.19, 0.24, 1.0), roughness=0.55, spec=0.25)
    set_pbr(bpy.data.materials.get("Outline_Black"),    (0.012, 0.014, 0.020, 1.0), roughness=0.95, spec=0.0, backface_cull=True)
    set_pbr(bpy.data.materials.get("Ink_Black"),        (0.012, 0.014, 0.020, 1.0), roughness=0.35, spec=0.20)

def export_variant(blend_name, base_out):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODELS, blend_name))
    for obj in list(bpy.data.objects):
        if obj.type in ('CAMERA', 'LIGHT'):
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in bpy.data.objects:
        obj.hide_viewport = False; obj.hide_render = False

    make_pbr_export_materials()

    # Bake Outline Solidify on Body, Joints, and Head so bold black silhouette survives GLB/FBX/OBJ!
    bpy.ops.object.select_all(action='DESELECT')
    for mname in ["GS_Minimal_Human_Body", "GS_Minimal_Human_Joints", "GS_Minimal_Human_Head"]:
        obj = bpy.data.objects.get(mname)
        if obj and "Outline" in obj.modifiers:
            bpy.context.view_layer.objects.active = obj
            obj.select_set(True)
            bpy.ops.object.modifier_apply(modifier="Outline")
            obj.select_set(False)

    arm = bpy.data.objects["GS_Minimal_Human_Rig"]
    if arm.animation_data:
        arm.animation_data.action = bpy.data.actions.get("APose_Rest")
    bpy.context.scene.frame_set(1)

    if arm.animation_data:
        for tr in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(tr)
        for act_name in ["APose_Rest", "Idle", "Toprock", "Sixstep", "Freeze_Baby", "Windmill", "Headspin"]:
            act = bpy.data.actions.get(act_name)
            if act:
                tr = arm.animation_data.nla_tracks.new()
                tr.name = act_name
                tr.strips.new(act_name, 1, act)

    bpy.ops.export_scene.gltf(
        filepath=base_out + ".glb", export_format='GLB', export_yup=True, export_apply=False,
        export_texcoords=True, export_normals=True, export_materials='EXPORT',
        export_skins=True, export_morph=True, export_animations=True, export_animation_mode='ACTIONS',
    )
    bpy.ops.export_scene.gltf(
        filepath=base_out + ".gltf", export_format='GLTF_SEPARATE', export_yup=True, export_apply=False,
        export_texcoords=True, export_normals=True, export_materials='EXPORT',
        export_skins=True, export_morph=True, export_animations=True, export_animation_mode='ACTIONS',
    )
    bpy.ops.export_scene.fbx(
        filepath=base_out + ".fbx", use_selection=False, apply_scale_options='FBX_SCALE_ALL',
        object_types={'ARMATURE', 'MESH'}, use_mesh_modifiers=False, add_leaf_bones=False,
        bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, path_mode='AUTO',
    )
    bpy.ops.wm.obj_export(
        filepath=base_out + ".obj", export_selected_objects=False,
        export_materials=True, export_uv=True, export_normals=True,
    )
    print(f"EXPORTED ALL FORMATS: {base_out}")

export_variant("gs_minimal_human.blend", os.path.join(MODELS, "gs_minimal_human"))
export_variant("gs_minimal_human_v1_line.blend", os.path.join(MODELS, "gs_minimal_human_v1_line"))
export_variant("gs_minimal_human_v2_almonds.blend", os.path.join(MODELS, "gs_minimal_human_v2_almonds"))
print("PHASE 5 EXPORTS COMPLETE")
