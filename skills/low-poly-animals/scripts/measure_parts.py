"""Measure a neutral pose or a posed frame. Run with Blender in background mode.

Print one JSON document after PET_MEASUREMENTS. Never save changes to the file.
World axes are X across, Y along the body, Z up. Dimensions are box extents.
"""
import argparse
import json
import math
import sys

import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree


def geometry(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        world = evaluated.matrix_world
        xyz = [world @ vertex.co for vertex in mesh.vertices]
        if not xyz or any(not math.isfinite(k) for p in xyz for k in p):
            raise ValueError(f"Empty or invalid geometry in {obj.name}")
        mesh.calc_loop_triangles()
        return xyz, len(mesh.loop_triangles)
    finally:
        evaluated.to_mesh_clear()


def bounds(points):
    lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    return lo, hi


def max_distance(points, target):
    tree = KDTree(len(target))
    for i, co in enumerate(target):
        tree.insert(co, i)
    tree.balance()
    return max(tree.find(co)[2] for co in points)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collection", required=True, help="Only the editable pet meshes")
    parser.add_argument("--layer", help="View layer containing all listed components")
    parser.add_argument("--frame", type=int, help="Optional current-action frame")
    parser.add_argument("--joined-layer")
    parser.add_argument("--joined-object")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if bool(args.joined_layer) != bool(args.joined_object):
        parser.error("Supply both joined options together")
    scene = bpy.context.scene
    if args.frame is not None:
        scene.frame_set(args.frame)

    def select_layer(name):
        if name:
            bpy.context.window.view_layer = scene.view_layers[name]
        bpy.context.view_layer.update()
        return bpy.context.evaluated_depsgraph_get()

    graph = select_layer(args.layer)
    objects = sorted((o for o in bpy.data.collections[args.collection].all_objects
                      if o.type == "MESH"), key=lambda o: o.name)
    if not objects:
        raise ValueError("Choose a collection containing at least one mesh")
    parts = {}
    all_points = []
    for obj in objects:
        if obj.name not in bpy.context.view_layer.objects:
            raise ValueError(f"{obj.name} is excluded. Select its editable layer")
        points, triangles = geometry(obj, graph)
        parts[obj.name] = (bounds(points), triangles)
        all_points.extend(points)
    low, high = bounds(all_points)
    extent = high - low
    height = extent.z
    if height <= 0:
        raise ValueError("No height along world Z")
    origin = (high + low) * 0.5
    origin.z = low.z

    def units(vec):
        return [round(v * 100 / height, 3) for v in vec]

    records = {}
    for name, ((lo, hi), tris) in parts.items():
        records[name] = {
            "size_xyz": units(hi - lo),
            "center_xyz": units((hi + lo) * 0.5 - origin),
            "bottom_z": units(lo - origin)[2],
            "triangles": tris,
        }
    report = {
        "frame": scene.frame_current,
        "units": "percent of overall height, origin at bounding box floor center",
        "floor_world_z": low.z,
        "height_world": height,
        "size_xyz": units(extent),
        "part_count": len(parts),
        "vertex_count": len(all_points),
        "triangle_count": sum(item["triangles"] for item in records.values()),
        "parts": records,
    }
    if args.joined_object:
        graph = select_layer(args.joined_layer)
        obj = bpy.context.view_layer.objects[args.joined_object]
        if obj.type != "MESH":
            raise ValueError("Select a joined mesh")
        joined, count = geometry(obj, graph)
        error = max(max_distance(all_points, joined), max_distance(joined, all_points))
        report["joined"] = {
            "vertex_count": len(joined),
            "triangle_count": count,
            "max_nearest_vertex_distance_world": error,
            "max_nearest_vertex_distance_over_height": error / height,
        }
    print("PET_MEASUREMENTS " + json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
