"""Round 2 assets (culture-neutral icons, venue, arch) -> current/img/.

Same cutout as process-assets.py, but numpy + Pillow only (no OpenCV needed).
Usage: python3 scripts/process-round2.py <folder with 14-…png … 22-…png>
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), "..", "current", "img")

ICONS = {  # source -> output name (420px wide, transparent)
    "14-ceremony-rings": "ceremony", "15-ceremony-arch": "ceremony-arch", "16-dinner": "dinner",
    "17-music": "music", "18-cake": "cake", "19-brunch": "brunch", "20-mehendi-neutral": "party",
}

def load(name):
    return Image.open(os.path.join(SRC, name + ".png")).convert("RGB")

def fit(im, w):
    return im if im.width == w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)

def label(mask):
    """4-connected components (what cv2.connectedComponents did): min-label propagation + pointer jumping."""
    H, W = mask.shape
    N = H * W
    L = np.where(mask, np.arange(N).reshape(H, W), N)
    while True:
        old = L
        L = L.copy()
        h, v = mask[:, 1:] & mask[:, :-1], mask[1:] & mask[:-1]
        L[:, 1:] = np.where(h, np.minimum(L[:, 1:], L[:, :-1]), L[:, 1:])
        L[:, :-1] = np.where(h, np.minimum(L[:, :-1], L[:, 1:]), L[:, :-1])
        L[1:] = np.where(v, np.minimum(L[1:], L[:-1]), L[1:])
        L[:-1] = np.where(v, np.minimum(L[:-1], L[1:]), L[:-1])
        flat = np.append(L.ravel(), N)
        for _ in range(4):
            L = flat[L]; flat = np.append(L.ravel(), N)
        if np.array_equal(L, old): return L

def background(near, holes=True):
    """Near-white pixels connected to the border, plus large enclosed white areas (ring holes, arch interiors)."""
    L = label(near)
    border = np.unique(np.concatenate([L[0], L[-1], L[:, 0], L[:, -1]]))
    ids, counts = np.unique(L[near], return_counts=True)
    big = ids[counts > 0.006 * near.size] if holes else []          # same threshold as round 1
    return np.isin(L, np.union1d(border, big)) & near

def cutout(im, holes=True):
    f = np.asarray(im).astype(np.float32)
    a_c2a = np.clip(((255 - f.min(axis=2)) / 255.0 - 0.02) / 0.98, 0, 1) ** 0.8
    bg = background(f.min(axis=2) > 236, holes)
    solid = Image.fromarray((~bg).astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2))
    a = np.maximum(a_c2a, np.asarray(solid).astype(np.float32) / 255.0)
    a = np.where(bg & (a_c2a < 0.06), 0, a)
    aa = np.maximum(a, 1e-3)[..., None]
    col = np.clip((f - 255 * (1 - aa)) / aa, 0, 255)               # un-premultiply against white
    out = np.dstack([col, a * 255]).astype(np.uint8)
    ys, xs = np.where(a > 0.03); p = 8
    return Image.fromarray(out[max(ys.min() - p, 0):ys.max() + p, max(xs.min() - p, 0):xs.max() + p], "RGBA")

def save(name, im, q):
    path = os.path.join(OUT, name + ".webp")
    im.save(path, quality=q, method=6)
    print(f"{name}.webp", im.size, os.path.getsize(path) // 1024, "KB")

NO_HOLES = {"18-cake"}  # ivory icing is enclosed near-white: keep it, don't clear it like a ring hole
for src, name in ICONS.items():
    save(name, fit(cutout(fit(load(src), 1400), src not in NO_HOLES), 420), 84)

# Venue: soft feathered edges into the page (same mask as round 1)
v = fit(load("21-venue-neutral"), 1400); W, H = v.size
m = Image.new("L", v.size, 0)
ImageDraw.Draw(m).rectangle((int(W * .06), int(H * .08), int(W * .94), int(H * .92)), 255)
v.putalpha(m.filter(ImageFilter.GaussianBlur(W * .035)))
save("venue-neutral", v, 82)

# Optional hero arch (inside must stay empty for the names)
save("arch-neutral", fit(cutout(fit(load("22-arch-neutral"), 1400)), 900), 84)

# Soft twin for the hero focus pull (see CLAUDE.md asset notes): 120px, premultiplied blur so edges don't go dark
def soft(name):
    im = Image.open(os.path.join(OUT, name + ".webp")).convert("RGBA")
    w = 120; h = round(im.height * w / im.width)
    a = np.pad(np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255, ((8, 8), (8, 8), (0, 0)))
    blur = lambda x: np.asarray(Image.fromarray((x * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(np.float32) / 255
    al = blur(a[..., 3]); rgb = np.stack([blur(a[..., i] * a[..., 3]) for i in range(3)], -1)
    rgb = np.where(al[..., None] > 0, rgb / np.maximum(al[..., None], 1e-6), 0).clip(0, 1)
    save(name + "-soft", Image.fromarray((np.dstack([rgb, al])[8:8 + h, 8:8 + w] * 255).round().astype(np.uint8), "RGBA"), 70)
soft("arch-neutral")
