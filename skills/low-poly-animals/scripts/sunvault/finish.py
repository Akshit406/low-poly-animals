from pathlib import Path

import bmesh
import bpy

work = Path(__file__).parent
s = bpy.context.scene
game = s.view_layers["Game mesh"]
editable = s.view_layers["Editable components"]
bpy.context.window.view_layer = game
bpy.context.view_layer.update()
rig = s.objects["Sunvault · Pose Rig"]
ob = s.objects["Sunvault Scorpion · Atlas asset"]
mesh = ob.data
m = bpy.data.materials.new("Sunvault · Square-stud atlas")
m.use_nodes = True
nodes = m.node_tree.nodes
links = m.node_tree.links
bs = next(x for x in nodes if x.type == "BSDF_PRINCIPLED")
bs.inputs["Specular IOR Level"].default_value = 0.16
bs.inputs["Emission Strength"].default_value = 6.9
uv = nodes.new("ShaderNodeUVMap")
uv.uv_map = "Game atlas"
uv.location = (-885, 30)
m.diffuse_color = (0.051, 0.044, 0.061, 1.0)


def image(name, space, i):
    t = nodes.new("ShaderNodeTexImage")
    t.label = "Square-stud atlas " + name
    t.image = bpy.data.images.load(str(work / f"gbx-atlas-{name}.png"))
    t.image.colorspace_settings.name = space
    t.image.pack()
    t.extension = "EXTEND"
    t.location = (-650, 320 - 270 * i)
    links.new(uv.outputs["UV"], t.inputs["Vector"])
    return t


color = image("shaded", "sRGB", 0)
normal = image("normal", "Non-Color", 1)
roughness = image("roughness", "Non-Color", 2)
glow = image("amber", "sRGB", 3)
nm = nodes.new("ShaderNodeNormalMap")
nm.uv_map = "Game atlas"
nm.inputs["Strength"].default_value = 1.08
nm.location = (-270, -85)
links.new(color.outputs["Color"], bs.inputs["Base Color"])
links.new(normal.outputs["Color"], nm.inputs["Color"])
links.new(nm.outputs["Normal"], bs.inputs["Normal"])
links.new(roughness.outputs["Color"], bs.inputs["Roughness"])
links.new(glow.outputs["Color"], bs.inputs["Emission Color"])
mesh.materials.clear()
mesh.materials.append(m)
for face in mesh.polygons:
    face.material_index = 0
mesh.uv_layers.remove(mesh.uv_layers["Square study coordinates"])
assert len(mesh.uv_layers) == 1
mesh.uv_layers.active_index = 0
mesh.uv_layers[0].active_render = True
mesh.calc_loop_triangles()
mesh_triangles = len(mesh.loop_triangles)
assert mesh_triangles == 9292, mesh_triangles
topology = bmesh.new()
topology.from_mesh(mesh)
assert all(e.is_manifold for e in topology.edges)
topology.free()
assert all(
    0 < len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < 0.0001
    for v in mesh.vertices
)
assert all(
    node.image.packed_file and tuple(node.image.size) == (2048, 2048)
    for node in nodes
    if node.type == "TEX_IMAGE"
)

nodes.active = color
for tex in (color, normal, roughness, glow):
    tex.image.name = (
        "Sunvault · "
        + {
            "shaded": "Base color",
            "roughness": "Roughness",
            "normal": "Normal",
            "amber": "Eye light",
        }[tex.label.split()[-1]]
    )
for label in bpy.data.materials:
    if not label.use_nodes:
        continue
    for n in label.node_tree.nodes:
        if n.type == "TEX_IMAGE" and "stud color" in n.label:
            label.node_tree.nodes.active = n
stage = bpy.data.collections["03 · Render studio"]
for obj in stage.objects:
    obj.hide_select = True
    for layer in (editable, game):
        obj.hide_set(True, view_layer=layer)
s.frame_set(1)
s.camera = s.objects["Hero"]
s.objects["Floor shadow catcher"].hide_render = False
s.render.resolution_x = 1920
s.render.resolution_y = 1280
s.render.resolution_percentage = 100
s.cycles.samples = 32
s.render.filepath = "//sunvault-render.png"
s.render.use_persistent_data = True
s.cycles.device = "CPU"
bpy.context.window.view_layer = editable
bpy.context.view_layer.update()
game.use = False
editable.use = True
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
rig.show_in_front = True
rig.display_type = "WIRE"
for bone in rig.data.bones:
    bone.hide = False
rig["Toe controls"] = "CTRL.Step.01 to 04 on each side. Move to lift and rotate to point the toes."
rig["Idle"] = "24 fps. The loop plays frames 1–96 and closes at 97."
rig["Control count"] = 8
rig["Articulated segments"] = len(rig.data.bones)
rig["Triangle count"] = mesh_triangles
rig["Editable meshes"] = len(bpy.data.collections["01 · Editable mesh components"].all_objects)
rig["Surface"] = "All plates use shallow square studs. The eye lenses are smooth."
for sc in bpy.data.screens:
    for area in sc.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_rotation = s.camera.matrix_world.to_quaternion()
            space.region_3d.view_perspective = "ORTHO"
            space.region_3d.view_distance = 10.45
            space.region_3d.view_location = (0, -0.27, 2.14)
            space.shading.type = "SOLID"
            space.shading.color_type = "TEXTURE"
            space.shading.show_cavity = True
            space.shading.cavity_type = "WORLD"
            space.overlay.show_overlays = False
            space.shading.light = "STUDIO"
            space.shading.show_specular_highlight = True
bpy.data.texts.new("START HERE · Sunvault Scorpion").write("""SUNVAULT SCORPION

The file opens on the modular assembly. Press Space to play the watchful idle.
Frame 1 is neutral. The motion loops after frame 96 at 24 fps.
Press F12 for the white studio render. Solid mode shows base colors.
Material Preview and rendered views show the shallow square relief.

Choose a view layer at the top right.
    Editable components    Separate shells, joints, claws and face plates.
    Game mesh              One skinned mesh and a packed 2048 px material.
Both use the same armature. For F12 use the desired layer's render checkbox.

Turn on Show Overlays in the viewport and select Pose Mode on the active rig.
ROOT moves the entire boss. Body adjusts stance over the planted toes.
Each CTRL.Step bone moves one foot. The first pair is closest to the head.
Rotate the arm, wrist and pincer bones to aim the claws. Thumb curls the short digit.
Head, Mandible, Rump, Tail.01–04 and Telson move the other parts.
For manual posing on frame 1, detach the idle action or duplicate it before editing.
""")
rig.animation_data.action.use_fake_user = True
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(work / "sunvault-scorpion.blend"), compress=True)
print("Saved final asset", len(rig.data.bones), mesh_triangles, flush=True)
