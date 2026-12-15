import os
import sys
from pathlib import Path

import bpy

w = Path(__file__).parent
s = bpy.context.scene
game = s.view_layers["Game mesh"]
edit = s.view_layers["Editable components"]


def use(layer):
    bpy.context.window.view_layer = layer
    game.use = layer == game
    edit.use = layer == edit
    bpy.context.view_layer.update()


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


def render(file, cam, width, height, samples=5):
    s.camera = s.objects[cam]
    s.render.resolution_x = width
    s.render.resolution_y = height
    s.cycles.samples = samples
    s.render.filepath = str(w / (file + ".png"))
    bpy.ops.render.render(write_still=True, layer=bpy.context.view_layer.name)


if "--video" in sys.argv:
    use(game)
    s.render.use_persistent_data = True
    s.render.image_settings.media_type = "VIDEO"
    s.render.image_settings.file_format = "FFMPEG"
    s.render.ffmpeg.format = "MPEG4"
    s.render.ffmpeg.codec = "H264"
    s.render.ffmpeg.constant_rate_factor = "HIGH"
    s.render.ffmpeg.ffmpeg_preset = "GOOD"
    s.render.resolution_x = 792
    s.render.resolution_y = 528
    s.render.resolution_percentage = 100
    s.cycles.samples = 4
    s.cycles.max_bounces = 2
    s.cycles.use_denoising = True
    s.render.use_file_extension = False
    s.render.filepath = str(w / "sunvault-scorpion-idle.mp4")
    s.objects["Floor shadow catcher"].hide_render = True
    bpy.ops.render.render(animation=True, layer=game.name)
else:
    s.render.use_persistent_data = True
    use(edit)
    render("sunvault-scorpion-render", "Hero", 2016, 1344, 24)
    use(game)
    render("sunvault-scorpion-game", "Hero", 1440, 960, 14)
    s.objects["Floor shadow catcher"].hide_render = True
    use(edit)
    for name in ["Left", "Front", "Right", "Back", "Top", "Under"]:
        render("view-" + name, name, 960, 960 if name in ["Top", "Under"] else 640, 10)
