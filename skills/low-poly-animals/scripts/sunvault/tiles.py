from pathlib import Path

import numpy as np
from PIL import Image

out = Path(__file__).parent
n = 192
u, v = np.meshgrid((np.arange(n) + 0.5) / n - 0.5, (np.arange(n) + 0.5) / n - 0.5)
# Rounded-rectangle distance, with a visible flat square face and a shallow bevel.
radius = 0.035
corner = np.stack((np.abs(u) - (0.265 - radius), np.abs(v) - (0.265 - radius)), axis=-1)
sdf = (
    np.linalg.norm(np.maximum(corner, 0), axis=-1)
    + np.minimum(np.maximum(corner[..., 0], corner[..., 1]), 0)
    - radius
)
s = np.clip((0.012 - sdf) / 0.073, 0, 1)
height = 0.052 * s * s * (3 - 2 * s)
du, dv = np.gradient(height, 1 / n, 1 / n)
normal = np.stack((-dv, du, np.ones_like(du)), axis=-1)
normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
Image.fromarray(np.rint((normal * 0.5 + 0.5) * 255).astype("uint8")).save(out / "sun-normal.png")

palette = {
    "Tide": (9, 93, 104, 0.4),
    "Deep": (8, 70, 80, 0.47),
    "Ridge": (13, 158, 165, 0.35),
    "Sun": (235, 145, 15, 0.39),
    "Crown": (250, 170, 22, 0.38),
    "Ochre": (174, 91, 9, 0.47),
    "Joint": (32, 30, 31, 0.55),
    "Claw": (49, 49, 53, 0.5),
    "Socket": (16, 14, 16, 0.47),
}
outline = np.exp(-(((sdf - 0.011) / 0.029) ** 2))
shelf = np.exp(-(((sdf + 0.024) / 0.035) ** 2))
# The albedo mark stays subtle; the normal map does most of the lighting work.
shade = 1.0 + 0.058 * s - 0.11 * outline + 0.021 * shelf
for m, (r, g, b, rough) in palette.items():
    rgb = np.asarray([r, g, b])[None, None, :] * shade[:, :, None]
    Image.fromarray(np.rint(rgb.clip(0, 255)).astype("uint8")).save(
        out / f"sun-{m.replace(' ', '-')}-color.png"
    )
    props = rough + 0.038 * outline - 0.018 * s
    Image.fromarray(np.rint(props * 255).astype("uint8")).save(
        out / f"sun-{m.replace(' ', '-')}-roughness.png"
    )
print("Original shallow square tile written", flush=True)
