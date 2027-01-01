"""Phase 5: Export GS Minimal Human (Combined, V1 Line, V2 Almonds) to GLB, glTF+bin, FBX, OBJ+MTL."""
import bpy, os

ROOT = "/workspace/characters/gs-minimal-human"
MODELS = ROOT + "/models"

def make_pbr_export_materials():
    """Replace EEVEE ShaderToRGB nodes with clean game-engine PBR Principled BSDF (0 emissive)."""
    m_body = bpy.data.materials.get("Mannequin_OffWhite_3D")
    if m_body:
        m_body.use_nodes = True
        nt = m_body.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.93, 0.92, 0.90, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.42
        bsdf.inputs["Specular IOR Level"].default_value = 0.45
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    m_out = bpy.data.materials.get("Outline_Black")
    if m_out:
        m_out.use_nodes = True
        nt = m_out.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.015, 0.016, 0.022, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.95
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        m_out.use_backface_culling = True

    m_face = bpy.data.materials.get("Ink_Black") or bpy.data.materials.get("Face_Ink_Black")
    if m_face:
        m_face.use_nodes = True
        nt = m_face.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.012, 0.014, 0.020, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.35
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

def export_variant(blend_name, base_out):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(MODELS, blend_name))
    # Remove studio cameras/lights so exported assets contain ONLY character rig + meshes
    for obj in list(bpy.data.objects):
        if obj.type in ('CAMERA', 'LIGHT'):
            bpy.data.objects.remove(obj, do_unlink=True)

    # Unhide all character meshes for export
    for obj in bpy.data.objects:
        obj.hide_viewport = False; obj.hide_render = False

    make_pbr_export_materials()

    # Bake Outline Solidify modifier onto Body & Head so bold black silhouette survives GLB/FBX/OBJ!
    # Keep Armature modifier and Face_V2_Almonds shape keys untouched.
    bpy.ops.object.select_all(action='DESELECT')
    for mname in ["GS_Minimal_Human_Body", "GS_Minimal_Human_Head"]:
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

    # Push all 7 actions to NLA tracks so glTF/FBX export every animation cleanly
    if arm.animation_data:
        for tr in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(tr)
        for act_name in ["APose_Rest", "Idle", "Toprock", "Sixstep", "Freeze_Baby", "Windmill", "Headspin"]:
            act = bpy.data.actions.get(act_name)
            if act:
                tr = arm.animation_data.nla_tracks.new()
                tr.name = act_name
                tr.strips.new(act_name, 1, act)

    # 1. GLB
    bpy.ops.export_scene.gltf(
        filepath=base_out + ".glb",
        export_format='GLB',
        export_yup=True,
        export_apply=False,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_skins=True,
        export_morph=True,
        export_animations=True,
        export_animation_mode='ACTIONS',
    )
    # 2. glTF Separate (.gltf + .bin)
    bpy.ops.export_scene.gltf(
        filepath=base_out + ".gltf",
        export_format='GLTF_SEPARATE',
        export_yup=True,
        export_apply=False,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_skins=True,
        export_morph=True,
        export_animations=True,
        export_animation_mode='ACTIONS',
    )
    # 3. FBX
    bpy.ops.export_scene.fbx(
        filepath=base_out + ".fbx",
        use_selection=False,
        apply_scale_options='FBX_SCALE_ALL',
        object_types={'ARMATURE', 'MESH'},
        use_mesh_modifiers=False,
        add_leaf_bones=False,
        bake_anim=True,
        bake_anim_use_all_actions=True,
        bake_anim_use_nla_strips=False,
        path_mode='AUTO',
    )
    # 4. OBJ + MTL
    bpy.ops.wm.obj_export(
        filepath=base_out + ".obj",
        export_selected_objects=False,
        export_materials=True,
        export_uv=True,
        export_normals=True,
    )
    print(f"EXPORTED ALL FORMATS: {base_out}")

export_variant("gs_minimal_human.blend", os.path.join(MODELS, "gs_minimal_human"))
export_variant("gs_minimal_human_v1_line.blend", os.path.join(MODELS, "gs_minimal_human_v1_line"))
export_variant("gs_minimal_human_v2_almonds.blend", os.path.join(MODELS, "gs_minimal_human_v2_almonds"))
print("PHASE 5 EXPORTS COMPLETE")
