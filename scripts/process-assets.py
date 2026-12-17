import os, cv2, numpy as np
from PIL import Image

SRC = "/mnt/user-data/uploads/wedding assets/Gemini_Generated_Image_"
OUT = "/home/claude/wedding/site/img"
os.makedirs(OUT, exist_ok=True)
F = {
    "seal": "13ecc4508e6724f1 (1)", "arch": "13ecc4508e6724f1 (2)", "corner": "13ecc4508e6724f1 (3)",
    "venue": "13ecc4508e6724f1 (4)", "couple": "13ecc4508e6724f1 (5)", "haldi": "13ecc4508e6724f1 (6)",
    "mehendi": "13ecc4508e6724f1 (7)", "sangeet": "13ecc4508e6724f1 (8)", "wedding": "13ecc4508e6724f1 (9)",
    "door": "13ecc4508e6724f1", "petals": "ea8c9b5520da87d3 (1)", "paper": "ea8c9b5520da87d3 (2)",
    "reception": "ea8c9b5520da87d3",
}
def load(k):
    return cv2.imread(SRC + F[k] + ".jpeg", cv2.IMREAD_COLOR)  # BGR uint8

def fit(im, w=None, h=None):
    H, W = im.shape[:2]
    s = (w / W) if w else (h / H)
    return cv2.resize(im, (round(W * s), round(H * s)), interpolation=cv2.INTER_AREA)

def save(name, im, q=82):
    if im.shape[2] == 4:
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)).save(f"{OUT}/{name}.webp", quality=q, method=6)
    else:
        Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).save(f"{OUT}/{name}.webp", quality=q, method=6)

def cutout(im):
    """White background -> alpha. Color-to-alpha against white for soft watercolor edges,
    plus solid alpha for everything not connected to the border background."""
    f = im.astype(np.float32)
    a_c2a = (255 - f.min(axis=2)) / 255.0
    a_c2a = np.clip((a_c2a - 0.02) / 0.98, 0, 1) ** 0.8
    # background = near-white pixels connected to border
    near = (im.min(axis=2) > 236).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    big = {i for i in range(1, n) if st[i, 4] > 0.006 * near.size}  # large enclosed white (arch/mandap interiors)
    bg = np.isin(lab, list(border | big)) & (near > 0)
    solid = (~bg).astype(np.uint8) * 255
    solid = cv2.erode(solid, np.ones((5, 5), np.uint8))
    solid = cv2.GaussianBlur(solid, (0, 0), 2).astype(np.float32) / 255.0
    a = np.maximum(a_c2a, solid)
    a = np.where(bg & (a_c2a < 0.06), 0, a)
    # un-premultiply against white
    aa = np.maximum(a, 1e-3)[..., None]
    col = np.clip((f - 255 * (1 - aa)) / aa, 0, 255)
    out = np.dstack([col, a * 255]).astype(np.uint8)
    # trim to content
    ys, xs = np.where(a > 0.03)
    p = 8
    y0, y1 = max(ys.min() - p, 0), min(ys.max() + p, im.shape[0])
    x0, x1 = max(xs.min() - p, 0), min(xs.max() + p, im.shape[1])
    return out[y0:y1, x0:x1]

# Doors: left as generated, right mirrored
door = fit(load("door"), w=1000)
save("door-l", door, 80)
save("door-r", cv2.flip(door, 1), 80)

# Transparent cutouts
for k, w in [("seal", 420), ("arch", 900), ("corner", 900), ("couple", 820),
             ("haldi", 420), ("mehendi", 420), ("sangeet", 420), ("wedding", 420), ("reception", 420)]:
    im = fit(load(k), w=min(1400, load(k).shape[1]))
    c = cutout(im)
    c = fit(c, w=w)
    save(k, c, 84)

# Venue: soft feathered edges into the page
v = fit(load("venue"), w=1400)
H, W = v.shape[:2]
m = np.zeros((H, W), np.uint8)
cv2.rectangle(m, (int(W * .06), int(H * .08)), (int(W * .94), int(H * .92)), 255, -1)
m = cv2.GaussianBlur(m, (0, 0), W * .035)
save("venue", np.dstack([v, m]), 82)

# Petals: split into individual sprites
pet = fit(load("petals"), w=1400)
c = cutout(pet)
n, lab, stats, _ = cv2.connectedComponentsWithStats((c[..., 3] > 40).astype(np.uint8))
k = 0
for i in range(1, n):
    x, y, w, h, area = stats[i]
    if area < 2000: continue
    k += 1
    sp = c[max(y - 4, 0):y + h + 4, max(x - 4, 0):x + w + 4]
    save(f"petal-{k}", fit(sp, w=110) if w >= h else fit(sp, h=110), 82)
print("petals", k)

# Paper: seamless 2x2 mirror tile
p = fit(load("paper"), w=1024)[:512, :512]
tile = np.vstack([np.hstack([p, cv2.flip(p, 1)]), np.hstack([cv2.flip(p, 0), cv2.flip(p, -1)])])
tile = fit(tile, w=640)
save("paper", tile, 72)

for f in sorted(os.listdir(OUT)):
    print(f, os.path.getsize(f"{OUT}/{f}") // 1024, "KB", Image.open(f"{OUT}/{f}").size)
