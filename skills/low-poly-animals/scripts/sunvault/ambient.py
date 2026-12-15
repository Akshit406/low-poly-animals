import os
from pathlib import Path

import bpy
import numpy as np

w = Path(__file__).parent
s = bpy.context.scene
ob = s.objects["Sunvault Scorpion · Atlas asset"]
for o in bpy.context.selected_objects:
    o.select_set(False)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
s.cycles.samples = 5
s.render.bake.margin = 3
s.render.bake.margin_type = "EXTEND"
s.render.bake.use_selected_to_active = False
s.render.bake.target = "IMAGE_TEXTURES"
s.render.bake.use_clear = True
s.objects["Floor shadow catcher"].hide_render = True


def cycles_device():
    """Allow a deterministic CPU fallback on machines without a CUDA device."""
    s.cycles.device = "CPU"
    if os.environ.get("SUNVAULT_CPU") == "1":
        return
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "CUDA"
        prefs.get_devices()
        for device in prefs.devices:
            device.use = device.type == "CUDA"
        if any(device.use for device in prefs.devices):
            s.cycles.device = "GPU"
    except (TypeError, KeyError, RuntimeError) as error:
        print("Using CPU for Cycles", error)


cycles_device()


im = bpy.data.images.new("recesses", 2048, 2048, alpha=False, float_buffer=True)
im.colorspace_settings.name = "Non-Color"
m = bpy.data.materials.new("contact light")
m.use_nodes = True
nodes = m.node_tree.nodes
connect = m.node_tree.links.new
ambient = nodes.new("ShaderNodeAmbientOcclusion")
ambient.samples = 12
ambient.inputs["Distance"].default_value = 0.238
em = nodes.new("ShaderNodeEmission")
connect(ambient.outputs[0], em.inputs[0])
connect(em.outputs[0], nodes.get("Material Output").inputs["Surface"])
tex = nodes.new("ShaderNodeTexImage")
tex.image = im
tex.select = True
nodes.active = tex
ob.data.materials.clear()
ob.data.materials.append(m)
ob.data.uv_layers.active_index = 0
ob.data.uv_layers[0].active_render = True
bpy.ops.object.bake(type="EMIT", margin=7)
d = np.empty(2048 * 2048 * 4, dtype=np.float32)
im.pixels.foreach_get(d)
d = d.reshape(2048, 2048, 4)[::-1, :, 0]
np.save(w / "gbx-ao.npy", d)
print("contact AO", np.percentile(d, [0, 25, 50, 70, 99]), flush=True)
