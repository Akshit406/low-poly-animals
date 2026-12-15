import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

work = Path(__file__).parent
packed = np.load(work / "gbx-uv-bake.npz")
slots = [
    label.split(" · ", 1)[1]
    for label in json.loads((work / "gbx-uv-slots.json").read_text(encoding="utf-8"))
]
size = 2048
albedo = np.zeros((size, size, 3), dtype=np.uint8)
normals = np.zeros_like(albedo)
normals[:] = [128, 128, 255]
rough = np.full((size, size), 146, dtype=np.uint8)
emit = np.zeros((size, size), dtype=np.uint8)
covered = np.zeros((size, size), dtype=bool)
solid = {"Lumen": ([255, 141, 8], 255)}


def image(name):
    return np.asarray(Image.open(work / name), dtype=np.float64)


maps = {
    m: (
        image(f"sun-{m.replace(' ', '-')}-color.png"),
        image(f"sun-{m.replace(' ', '-')}-roughness.png"),
    )
    for m in slots
    if m not in solid
}
tile_normal = image("sun-normal.png") / 127.5 - 1


def sample(texture, uv):
    h, w = texture.shape[:2]
    p = (uv - np.floor(uv)) * [w, -h] + [-0.5, h - 0.5]
    a = np.floor(p).astype(int)
    t = p - a
    factors = t[:, 0], t[:, 1]
    u, v = [f[:, None] for f in factors] if texture.ndim == 3 else factors
    x, y = a[:, 0] % w, a[:, 1] % h
    xv, yv = (x + 1) % w, (y + 1) % h
    return (
        (1 - u) * (1 - v) * texture[y, x]
        + u * (1 - v) * texture[y, xv]
        + (1 - u) * v * texture[yv, x]
        + u * v * texture[yv, xv]
    )


for key, (a, r) in maps.items():
    mean = a.mean(axis=(0, 1))
    maps[key] = ((a - mean) * 1.35 + mean, r)


def basis(p, uv):
    uv1, uv2 = uv[1] - uv[0], uv[2] - uv[0]
    det = uv1[0] * uv2[1] - uv1[1] * uv2[0]
    b, c = p[1] - p[0], p[2] - p[0]
    n = np.cross(b, c)
    n /= max(1.0e-9, np.linalg.norm(n))
    if abs(det) < 1.0e-9:
        return np.eye(3)
    direction = (b * uv2[1] - c * uv1[1]) / det
    t = direction / max(1.0e-9, np.linalg.norm(direction))
    v = np.cross(n, t) * np.sign(det)
    return np.column_stack([t, v, n])


all_atlas = packed["atlas"]
all_tiles = packed["tiles"]
all_ids = packed["mids"]
all_positions = packed["vertices"][packed["triangles"]]
for i, us in enumerate(all_atlas):
    pts = us * [size, -size] + [0, size]
    low = np.maximum(np.floor(pts.min(0)).astype(int), [0, 0])
    high = np.minimum(np.ceil(pts.max(0)).astype(int), [size - 1, size - 1])
    if np.any(high < low):
        continue
    xx, yy = np.meshgrid(np.arange(low[0], high[0] + 1), np.arange(low[1], high[1] + 1))
    px, py = xx.ravel() + 0.5 - pts[0, 0], yy.ravel() + 0.5 - pts[0, 1]
    u, v = pts[1] - pts[0], pts[2] - pts[0]
    det = u[0] * v[1] - u[1] * v[0]
    if abs(det) < 0.00001:
        continue
    a = (px * v[1] - py * v[0]) / det
    b = (u[0] * py - u[1] * px) / det
    c = 1 - a - b
    keep = (a >= -0.0001) & (b >= -0.0001) & (c >= -0.0001)
    x, y = xx.ravel()[keep], yy.ravel()[keep]
    if not len(x):
        continue
    m = slots[all_ids[i]]
    covered[y, x] = True
    if m in solid:
        color, glow = solid[m]
        albedo[y, x] = color
        emit[y, x] = glow
        rough[y, x] = 103
        continue
    pat = all_tiles[i]
    points = all_positions[i]
    dist = np.column_stack([c[keep], a[keep], b[keep]]) @ pat
    color, roughness = maps[m]
    # Pre-filter the height and edge footprint so squares survive minification.
    # A subtle albedo imprint remains legible when render quality skips normals.

    der = np.column_stack((u, v))
    param = np.column_stack((pat[1] - pat[0], pat[2] - pat[0]))
    dp = param @ np.linalg.inv(der)
    offsets = [dp @ np.array((wx, wy)) for wx in (-0.26, 0.26) for wy in (-0.26, 0.26)]

    def aa(tex):
        return sum(sample(tex, dist + shift) for shift in offsets) * 0.25

    albedo[y, x] = np.clip(np.rint(aa(color)), 0, 255).astype(np.uint8)
    rough[y, x] = np.clip(np.rint(aa(roughness)), 0, 255).astype(np.uint8)
    t = basis(points, us).T @ basis(points, pat)
    normal = aa(tile_normal) @ t.T
    normal /= np.maximum(np.linalg.norm(normal, axis=1)[:, None], 1.0e-8)
    normals[y, x] = np.clip(np.rint((normal * 0.5 + 0.5) * 255), 0, 255).astype(np.uint8)
distance, near = distance_transform_edt(~covered, return_indices=True)
padding = (~covered) & (distance < 15)
for name, data in (
    ("color", albedo),
    ("normal", normals),
    ("roughness", rough),
    ("emissive", emit),
):
    data[padding] = data[near[0][padding], near[1][padding]]
    Image.fromarray(np.asarray(data, dtype=np.uint8)).save(
        work / f"gbx-atlas-{name}.png", optimize=True
    )
print("Square-stud atlas baked", int(covered.sum()), "texels, four 2048 px maps", flush=True)
