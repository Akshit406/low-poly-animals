from pathlib import Path

import bpy
import numpy as np

w = Path(__file__).parent
s = bpy.context.scene
game = s.view_layers["Game mesh"]
edit = s.view_layers["Editable components"]
bpy.context.window.view_layer = game
rig = s.objects["Sunvault · Pose Rig"]
ob = s.objects["Sunvault Scorpion · Atlas asset"]
camera = s.objects["Hero"]
camera.data.ortho_scale = 10.26
m = np.asarray(camera.matrix_world.inverted(), dtype=float)
max_x = 0
max_y = 0
err = 0
allco = []
for f in range(1, 98):
    s.frame_set(f)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    pts = np.empty(len(ev.data.vertices) * 3, dtype=np.float32)
    ev.data.vertices.foreach_get("co", pts)
    pts = pts.reshape(-1, 3)
    allco.append(pts.copy())
    img = pts @ m[:3, :3].T + m[:3, 3]
    max_x = max(max_x, np.abs(img[:, 0]).max() * 2 / camera.data.ortho_scale)
    max_y = max(max_y, np.abs(img[:, 1]).max() * 3 / camera.data.ortho_scale)
    for i in range(1, 5):
        for side in "LR":
            nm = f"0{i}.{side}"
            foot = rig.pose.bones["Tip." + nm]
            ctrl = rig.pose.bones["CTRL.Step." + nm]
            err = max(err, (foot.tail - ctrl.tail).length, abs(foot.tail.z))
assert err < 0.0001
assert abs(np.array(allco)[0] - np.array(allco)[-1]).max() < 1.0e-5
print(
    "Max camera coverage",
    max_x,
    max_y,
    "foot drift",
    err,
    "ground min",
    np.array(allco)[:, :, 2].min(),
    flush=True,
)
assert max(max_x, max_y) < 0.995
np.save(w / "motion.npy", np.asarray(allco))
s.frame_set(1)
bpy.context.window.view_layer = edit
s.render.use_persistent_data = False
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version = 0


def portable_paths():
    for image in bpy.data.images:
        if image.source != "FILE" or image.type != "IMAGE":
            continue
        assert image.packed_file, image.name
        path = "//" + bpy.path.basename(image.filepath)
        image.filepath_raw = path
        for packed in image.packed_files:
            packed.filepath = path
    bpy.context.scene.render.use_stamp_filename = False
    bpy.context.scene.render.filepath = "//renders/"


portable_paths()
bpy.ops.wm.save_as_mainfile(
    filepath=str(w / "sunvault-scorpion.blend"), compress=True, relative_remap=False
)
bpy.context.window.view_layer = game
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
ob.select_set(True)
bpy.context.view_layer.objects.active = rig
s.frame_end = 97
bpy.ops.export_scene.gltf(
    filepath=str(w / "sunvault-scorpion.glb"),
    export_format="GLB",
    use_selection=True,
    export_def_bones=True,
    export_animations=True,
    export_animation_mode="ACTIVE_ACTIONS",
    export_frame_range=True,
    export_force_sampling=True,
    export_optimize_animation_size=False,
    export_image_format="AUTO",
    export_materials="EXPORT",
    export_yup=True,
)
print("GLB written", flush=True)
bpy.ops.export_scene.fbx(
    filepath=str(w / "sunvault-scorpion.fbx"),
    use_selection=True,
    object_types={"MESH", "ARMATURE"},
    global_scale=1,
    apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_UNITS",
    axis_forward="-Z",
    axis_up="Y",
    use_mesh_modifiers=False,
    use_triangles=True,
    mesh_smooth_type="OFF",
    use_armature_deform_only=True,
    add_leaf_bones=False,
    armature_nodetype="NULL",
    bake_anim=True,
    bake_anim_use_all_bones=True,
    bake_anim_use_nla_strips=False,
    bake_anim_use_all_actions=False,
    bake_anim_force_startend_keying=True,
    bake_anim_step=1,
    bake_anim_simplify_factor=0,
    path_mode="COPY",
    embed_textures=True,
)
print("FBX export")
