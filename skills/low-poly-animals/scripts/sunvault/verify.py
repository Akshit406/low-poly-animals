"""Load each export in a clean scene and compare six poses with the source mesh."""

from pathlib import Path

import bpy
import numpy as np
from mathutils.kdtree import KDTree

work = Path(__file__).parent
motion = np.load(work / "motion.npy", allow_pickle=False)


def distance(points, query):
    tree = KDTree(len(points))
    for i, p in enumerate(points):
        tree.insert(p, i)
    tree.balance()
    return max(tree.find(p)[2] for p in query)


def verify(kind):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 24
    path = str(work / ("sunvault-scorpion." + kind))
    if kind == "fbx":
        bpy.ops.wm.fbx_import(filepath=path)
    else:
        bpy.ops.import_scene.gltf(filepath=path)
    # The glTF importer can add a mesh for custom bone display.
    (obj,) = [o for o in scene.objects if o.type == "MESH" and o.find_armature()]
    obj.data.calc_loop_triangles()
    assert len(obj.data.loop_triangles) == 9292
    assert len(obj.data.materials) == 1 and len(obj.data.uv_layers) == 1
    textures = {t.image for t in obj.data.materials[0].node_tree.nodes if t.type == "TEX_IMAGE"}
    assert len(textures) >= 4 and all(im and im.packed_file for im in textures)
    action = obj.find_armature().animation_data.action
    first, last = map(round, action.frame_range)
    assert last - first == 96, (first, last)
    for i in (0, 18, 39, 50, 78, 96):
        scene.frame_set(first + i)
        bpy.context.view_layer.update()
        ev = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pos = [ev.matrix_world @ v.co for v in ev.data.vertices]
        error = max(distance(pos, motion[i]), distance(motion[i], pos))
        print(kind, "pose", i + 1, "maximum distance", error)
        assert error < 1.0e-4, (kind, i, error)


for kind in ("glb", "fbx"):
    verify(kind)
