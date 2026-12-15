from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

w = Path(__file__).parent
col = np.asarray(Image.open(w / "gbx-atlas-color.png")).astype(float)
ao = np.load(w / "gbx-ao.npy")
em = np.asarray(Image.open(w / "gbx-atlas-emissive.png"))
active = np.where(em > 0, 1.0, 0.55 + 0.46 * gaussian_filter(ao, 0.5))
Image.fromarray(np.uint8(np.clip(np.rint(col * active[:, :, None]), 0, 255))).save(
    w / "gbx-atlas-shaded.png"
)

# Retain the hue in the emissive texture so glTF and FBX can sample it directly.
Image.fromarray(np.uint8(col * (em > 0)[:, :, None])).save(w / "gbx-atlas-amber.png")
